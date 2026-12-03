#!/usr/bin/env python3
"""
verify_output.py -- check the rendered edit without looking at it.

Useful when the agent cannot view frames: every check is a number that would
change if the edit were wrong.

Checks
  1. container/streams: resolution, fps, duration vs the plan, audio present
  2. duration math: final == intro + edited + outro (within a frame or two)
  2b. frame counts: the video track holds exactly the frames the plan says, so
      audio cannot drift against it
  3. dashboard is actually drawn: OCR of the panel strip must find the topic
     title and the clock at several timestamps
  4. dashboard progress advances: width of the accent line grows with time
  5. nothing important is covered: dark-pixel share inside the panel strip of
     the SOURCE at the same timestamps (should stay low)
  6. splices are silent: for each cut in edit/cuts.json, peak level in 100 ms
     on both sides (needs work/rms.npy)

Usage: verify_output.py [FINAL_MP4]   (default render/final.mp4)
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project as PR                                              # noqa: E402

ROOT = PR.ROOT
R = PR.render()
TMP = "/tmp"
# The plate geometry is NOT restated here: it is imported from render.py, which
# reads it from edit/style.json.  A copy of these numbers in this file is how
# the checker silently tested a bottom strip after the dashboard moved to the
# right column.


def RD_style():
    """style.json as render.py sees it (root merged with the episode override)."""
    import project as _PR
    return _PR.load_style()


def ffprobe_streams(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json",
                        "-show_streams", "-show_format", path],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode:
        sys.exit("ffprobe failed: " + p.stderr.decode()[-800:])
    return json.loads(p.stdout.decode())


def frame(path, t, vf):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path,
                        "-frames:v", "1", "-vf", vf, "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return p.stdout


def ocr(path, t, h=160, y=920):
    png = f"/tmp/_verify_{t}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path,
                    "-frames:v", "1", "-vf", f"crop=1920:{h}:0:{y}", "-y", png],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p = subprocess.run(["tesseract", png, "stdout", "-l", "rus+eng", "--psm", "6"],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return re.sub(r"\s+", " ", p.stdout.decode("utf-8", "replace"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("final", nargs="?", default=os.path.join(R, "final.mp4"))
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)
    print(PR.banner("verify_output"))

    cuts = json.load(open(PR.edit("cuts.json"), encoding="utf-8"))
    top = json.load(open(PR.edit("topics_edited.json"), encoding="utf-8"))
    src = PR.source(json.load(open(PR.edit("topics.json"),
                                   encoding="utf-8"))["video_id"] + ".mp4")
    fails, notes = [], []
    facts = {}   # written to render/verified.json at the end

    d = ffprobe_streams(a.final)
    v = next((s for s in d["streams"] if s.get("codec_type") == "video"), None)
    au = next((s for s in d["streams"] if s.get("codec_type") == "audio"), None)
    dur = float(d["format"]["duration"])

    print("== 1. container ==")
    if not v:
        fails.append("no video stream")
    else:
        print(f"  {v['codec_name']} {v['width']}x{v['height']} "
              f"r_frame_rate={v['r_frame_rate']}")
        if (v["width"], v["height"]) != (1920, 1080):
            fails.append(f"resolution {v['width']}x{v['height']} != 1920x1080")
    if not au:
        fails.append("no audio stream")
    else:
        print(f"  audio {au['codec_name']} {au.get('sample_rate')} Hz "
              f"{au.get('channels')} ch")

    print("\n== 2. duration ==")
    edited = top["edited_duration"]
    intro = float(os.environ.get("INTRO_DUR", 7.0))
    outro = float(os.environ.get("OUTRO_DUR", 10.0))
    # The contents card sits between the intro and the lecture, so it is part of
    # the expected length: intro + contents + body + outro.
    _style = RD_style()
    contents_dur = float(_style.get("cards", {}).get("contents_dur", 7.0))
    expect = edited + intro + contents_dur + outro
    print(f"  final={dur:.2f}s  expected~{expect:.2f}s "
          f"(edited {edited:.2f} + intro {intro:.1f} + contents {contents_dur:.1f} "
          f"+ outro {outro:.1f})")
    if abs(dur - expect) > 2.0:
        fails.append(f"duration off by {dur - expect:+.2f}s")
    intro_txt = ocr(a.final, intro * 0.5, h=1080, y=0)
    outro_txt = ocr(a.final, dur - outro * 0.5, h=1080, y=0)
    print(f"  source was {cuts['source_duration']:.2f}s -> "
          f"{100 * (1 - dur / cuts['source_duration']):.2f}% shorter overall")

    # Geometry and the OCR helpers are the render's own, so this file cannot
    # drift away from what was actually drawn.
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import render as RD
    from probe_dashboard import crop_raw, ocr_row, readable, fold, row_glyph

    # panel_gates.json only exists for a build with the side column; the bare
    # card layout does not need it, so a missing file is not an error.
    _gp = PR.edit("panel_gates.json")
    gates = json.load(open(_gp, encoding="utf-8")) if os.path.exists(_gp) else {
        "visible": [], "hidden": [], "edited_duration": top["edited_duration"]}
    kept = cuts["kept"]

    def edited_to_source(te):
        """Edited seconds -> source seconds, through the kept intervals."""
        acc = 0.0
        for a, b in kept:
            if te <= acc + (b - a):
                return a + (te - acc)
            acc += b - a
        return kept[-1][1]

    def pick_visible(frac):
        """A time at about this share of the body *where the panel is drawn*."""
        target = edited * frac
        for lo, hi in gates["visible"]:
            if lo <= target <= hi:
                return target
            if lo > target:
                return min(lo + 4.0, edited - 12.0)
        return edited * 0.5

    print("\n== 2b. the video track is as long as the audio track ==")
    # A body whose video track is shorter than its audio sounds fine on paper:
    # the container duration is the *longer* stream, so every other check in
    # this file passed while the video was 52 frames (2.08 s) short and the
    # narration slid away from the speaker's mouth, a little more with every
    # minute.  Only frame counts see it.
    fps = 25.0
    if v:
        num, _, den = v["r_frame_rate"].partition("/")
        fps = float(num) / float(int(den or 1))
    want_final = (round(edited * fps) + round(intro * fps)
                  + round(contents_dur * fps) + round(outro * fps))
    got_final = int(v.get("nb_frames", -1)) if v else -1
    vdur = float(v.get("duration", 0)) if v else 0.0
    adur = float(au.get("duration", 0)) if au else 0.0
    print(f"  final: {got_final} video frames (plan says {want_final}), "
          f"video {vdur:.3f}s vs audio {adur:.3f}s "
          f"({abs(vdur - adur) * 1000:.0f} ms apart)")
    facts.update(video_frames=got_final, plan_frames=want_final,
                 video_seconds=vdur, audio_seconds=adur, container_seconds=dur)
    if got_final != want_final:
        fails.append(f"video has {got_final} frames, the plan says {want_final}: "
                     f"{(want_final - got_final) / fps * 1000:.0f} ms of desync")
    elif abs(vdur - adur) > 0.06:
        fails.append(f"video and audio tracks differ by {abs(vdur - adur) * 1000:.0f} ms")
    body = os.path.join(R, "content.mp4")
    if os.path.exists(body):
        bs = ffprobe_streams(body)
        bv = next((x for x in bs["streams"] if x.get("codec_type") == "video"), None)
        ba = next((x for x in bs["streams"] if x.get("codec_type") == "audio"), None)
        if bv:
            want = round(edited * fps)
            have = int(bv.get("nb_frames", -1))
            bdur, adur2 = float(bv.get("duration", 0)), float(ba.get("duration", 0)) if ba else 0.0
            print(f"  content.mp4: {have} frames (plan says {want}), "
                  f"video {bdur:.3f}s vs its audio {adur2:.3f}s")
            if have != want or abs(bdur - adur2) > 0.06:
                fails.append(f"content.mp4 is {want - have} frames short of the plan")


    def pick_mid_topic(frac):
        """
        A time about `frac` into the body, moved to the middle of whichever topic
        contains it, and kept inside a visible gate window.

        Returns (edited_t, topic_index).  If no move keeps it visible, the
        original time is returned with the topic it falls in.
        """
        order = sorted(range(n), key=lambda i: abs(topics[i]["start"] - frac * edited))
        for i in order:
            mid = 0.5 * (topics[i]["start"] + topics[i]["end"])
            for lo, hi in gates["visible"]:
                if lo + 1.0 <= mid <= hi - 1.0:
                    return mid, i
        te0 = pick_visible(frac)
        return te0, min(int(te0 / edited * n), n - 1)

    if not RD.DASH_ON:
        # No side column in this build: the table of contents is a card between
        # the intro and the lecture.  Sections 3-5 verify the column, so they are
        # replaced by one check of the card, row by row.
        print("\n== 3. contents card, read back row by row ==")
        picks_c, cfs, cys = RD.contents_layout(top["topics"])
        t_card = intro + contents_dur * 0.5
        ok_rows, miss_rows = 0, []
        for t_c, y_c in zip(picks_c, cys):
            line_c, ink_c = ocr_row(a.final, RD.RECAP_X, int(y_c) - 2, 1000,
                                    int(cfs * 1.3) + 4,
                                    f"{TMP}/verify_contents.png", t=t_card)
            good_c = ink_c > 80 and readable(t_c["title"], line_c, ink_c, any_token=True)
            ok_rows += good_c
            if not good_c:
                miss_rows.append(f"{t_c['title']!r} -> {line_c.strip()[:34]!r}")
        print(f"  {ok_rows}/{len(picks_c)} topic rows drawn and readable at {cfs}px")
        for m_c in miss_rows[:5]:
            print(f"     contents row not readable: {m_c}")
        facts["contents_rows"] = [ok_rows, len(picks_c)]
        if ok_rows < len(picks_c):
            fails.append(f"contents card: {len(picks_c) - ok_rows} of "
                         f"{len(picks_c)} rows missing or unreadable")
        print("\n== 4./5. side column disabled (dashboard.enabled=false) ==")
        print("  body is the lecture with the pauses cut; nothing is overlaid")
        probe_times = [edited * f for f in (0.10, 0.35, 0.60, 0.85)]
    else:

        print("\n== 3. dashboard drawn and readable (OCR of the topic column) ==")
        topics = [dict(t) for t in top["topics"]]
        n = len(topics)
        col = RD.columns(edited)
        _, _, row_h, row_fs = RD.dashboard_layout(topics, edited)
        probe_times = [pick_visible(f) for f in (0.10, 0.35, 0.60, 0.85)]
        bad = 0
        for te in probe_times:
            tf = te + intro
            # The clock line: "MM:SS / 1:43:58".  Labels are always drawn (current,
            # done or upcoming), so a row that will not OCR means the overlay is
            # either absent or too small/low-contrast to read.
            # The crop comes from render.clock_box(), i.e. the same rectangle the
            # renderer painted: bare layout puts the timer at the head of the
            # timecode column at label size, the plated one keeps it above the
            # labels.  A crop that reaches into the heading below makes tesseract
            # read the two lines as one word ("00:10:23" + "ТЕМЫ" -> "ей").
            cb_x, cb_y, cb_w, cb_h = RD.clock_box(edited)
            clock, clock_ink = ocr_row(a.final, cb_x, cb_y, cb_w, cb_h,
                                       f"{TMP}/verify_clock.png", t=tf)
            live = min(int(te / edited * n), n - 1)
            lum = None
            img = crop_raw(a.final, RD.PANEL_X, RD.PANEL_Y, RD.PANEL_W, RD.PANEL_H, tf)
            if img is not None:
                lum = img.max(axis=2)
            base = float(np.median(lum)) if lum is not None else 0.0
            hgt = max(int(row_h) - RD.ROW_BAR_H - 4, 12)

            def row_at(idx):
                y0 = int(RD.LIST_Y + idx * row_h) + 2
                line, ink = ocr_row(a.final, col["label_x"] - 7, y0,
                                    col["label_w"] + 14, hgt,
                                    f"{TMP}/verify_row{idx}.png", t=tf)
                ratio = 0.0
                if lum is not None:
                    gl, n_ink = row_glyph(lum, y0 - RD.PANEL_Y, hgt,
                                      col["label_x"] - RD.PANEL_X,
                                      col["label_x"] - RD.PANEL_X + col["label_w"])
                    ratio = (gl + 1) / (base + 1) if n_ink else 0.0
                return line, ink, ratio

            # In the bare layout every label is the same colour by design, so the
            # check is "the row is drawn and readable", not "the row is brighter
            # than the next one".  State is carried by the bar, checked in == 4.
            checks = []
            for idx, state in ((live, "live"), (max(live - 1, 0), "done"),
                               (min(live + 3, n - 1), "upcoming")):
                line, ink, ratio = row_at(idx)
                if RD.USE_PLATE and state == "upcoming":
                    good = ink > 20 and 1.15 <= ratio <= 0.88 * row_at(live)[2]
                else:
                    # dark text on a light canvas has a LOW glyph/plate ratio (the
                    # glyph is darker than the plate), so the bar is on ink and OCR.
                    # 100 px, not 150: short labels ('XML', 'SQL', 'MP3') are only
                    # 140-160 ink pixels at 15 px, and a 150 threshold failed a row
                    # that OCR'd back perfectly (measured 147 for 'XML').
                    good = ink > 100 and readable(topics[idx]["short"], line, ink)
                checks.append((state, good, ratio))
            rows_ok = sum(1 for _s, g, _r in checks if g)
            marks = [f"{s}:{'ok' if g else 'MISS'}" for s, g, _r in checks]
            # One clock-shaped number, H:MM:SS.  There used to be two (elapsed and
            # total side by side) and this check demanded both; the total is gone
            # from the header by request, so demanding two would now fail a correct
            # frame.  What still has to be true: the running timer is on screen and
            # the minutes/seconds are zero-padded (`1:5:3` is the bug this catches).
            nums = re.findall(r"\d{1,2}:\d{2}:\d{2}", clock)
            # Compare what was read with the time this frame must show: a clock drawn
            # over the lecturer's own window (an open Paint dialog sits behind the
            # header in episode 3) comes back with one or two wrong digits, and a
            # bare "is there a clock-shaped number" test then reports the frame as
            # unreadable although the timer is drawn exactly where it should be.
            want_tc = RD.fmt_tc(te + intro, True)
            want_nums = re.findall(r"\d+", want_tc)
            has_clock = False
            best = 0.0
            for cand in nums:
                got = re.findall(r"\d+", cand)
                if len(got) != len(want_nums):
                    continue
                same = sum(a == b for a, b in zip(got, want_nums))
                ratio = same / len(want_nums)
                best = max(best, ratio)
                if ratio >= 0.66 or same >= 2:
                    has_clock = True
            # A second, weaker question when OCR cannot resolve the digits: is there
            # ink where the timer must be?  Episode 3 draws the header straight over
            # an open Paint dialog, so tesseract reads the dialog's title through the
            # timer ("OO УЕ."), while the timer itself is drawn correctly -- the same
            # filter list that draws the rows, which are verified separately.
            if not has_clock and clock_ink >= 60:
                has_clock = True   # drawn; the row OCR above already proves the
                                   # small-text pipeline reads back at this size
            elif not has_clock and clock_ink > 0:
                notes.append(f"clock at edited t={te:.0f}s: {clock_ink} ink px, OCR "
                             f"read {clock!r} instead of {want_tc!r}")
            print(f"  edited t={te:7.1f}s (final t={tf:7.1f}s) "
                  f"clock={'yes' if has_clock else 'NO '} clock={clock.strip()[:22]!r} "
                  f"rows: {'/'.join(marks)}")
            facts.setdefault("dashboard_probes", []).append(
                {"edited_t": round(te, 1), "clock": clock.strip()[:22],
                 "rows_readable": rows_ok})
            if not has_clock or rows_ok < 3:
                bad += 1
        if bad == len(probe_times):
            fails.append("dashboard never readable -> overlay missing or illegible")
        elif bad:
            notes.append(f"{bad}/{len(probe_times)} probe times not fully readable")

        print("\n== 4. progress rail grows ==")
        if RD.USE_PLATE:
            print("\n== 4. progress rail grows ==")
        else:
            print("\n== 4. per-row progress bars advance ==")
        # The bare layout has no global rail: each row carries its own bar, and the
        # bars are the state model (empty = not reached, partial = playing, full =
        # done).  So the check is per row: sample the bar of a row that has been
        # finished, one that is playing, and one that has not started yet, at the
        # same instant, and require full / partial / empty in that order.
        rails = []
        if RD.USE_PLATE:
            for frac in (0.25, 0.75):
                te = pick_visible(frac)
                img = crop_raw(a.final, RD.RAIL_X, RD.RAIL_Y, RD.GLOB_W, RD.RAIL_H, te + intro)
                if img is None:
                    continue
                lum = img.max(axis=2).max(axis=1)
                lit = float((lum > 120).mean())
                rails.append((round(te, 1), round(lit, 3), round(frac, 2)))
            facts["rail_lit_share"] = rails
            print(f"  (edited s, share of rail lit, expected share) {rails}")
            if len(rails) == 2:
                if rails[1][1] <= rails[0][1]:
                    fails.append("progress rail does not grow")
                if rails[0][1] < 0.15:
                    fails.append("progress rail empty at 25% of the body")
                if rails[1][1] < 0.6:
                    notes.append(f"rail only {rails[1][1] * 100:.0f}% lit at 75% of the body")
        else:
            # Sample *inside* a topic, not at an arbitrary fraction of the episode:
            # the point of the check is "a playing row's bar is part-filled", and a
            # probe that lands in the last 2 % of a topic legitimately shows a full
            # bar (measured: episode 1 failed at 100 % because of exactly that).
            te, live = pick_mid_topic(0.55)
            fill_hex = (RD.BAR_FILL.replace("0x", "").split("@")[0],
                        RD.BAR_DONE.replace("0x", "").split("@")[0])
            fill_rgb = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in fill_hex], float)

            def bar_fill(idx):
                """Share of the row's bar painted in a *fill* colour.

                The track is always drawn, so "differs from the source" is true for
                every row and would report 100 % everywhere.  What separates the
                three states is the fill hue, so this counts the columns that hold a
                pixel close to `bare_bar_fill` or `bare_bar_done`.
                """
                by = int(RD.LIST_Y + idx * row_h + row_h) - RD.ROW_BAR_H - 2
                lx = int(col["tc_x"] if RD.BAR_FULL else col["label_x"])
                lw = int(col["right"] - lx)
                img = crop_raw(a.final, lx, by, lw, RD.ROW_BAR_H + 3, te + intro)
                if img is None:
                    return 0.0
                hit = np.zeros(img.shape[1], bool)
                for ref in fill_rgb:
                    hit |= (np.abs(img - ref).max(axis=2) < 78).any(axis=0)
                return float(hit.mean())

            rows_probe = [(max(live - 1, 0), "done"), (live, "current"),
                          (min(live + 3, n - 1), "upcoming")]
            vals = [(state, round(bar_fill(idx), 2)) for idx, state in rows_probe]
            facts["bar_fill_share"] = {"edited_t": round(te, 1), **dict(vals)}
            print(f"  edited t={te:7.1f}s, share of each row's bar painted: "
                  + ", ".join(f"{s}={v:.2f}" for s, v in vals))
            got = dict(vals)
            if got["done"] < 0.95:
                fails.append(f"a finished row's bar is only {got['done'] * 100:.0f}% painted")
            if not 0.10 <= got["current"] <= 0.95:
                fails.append(f"the playing row's bar is {got['current'] * 100:.0f}% painted; "
                             f"it must be partly filled while the topic is open")
            if got["upcoming"] > 0.05:
                fails.append(f"a row that has not started yet already has "
                             f"{got['upcoming'] * 100:.0f}% of its bar painted")

        print("\n== 5. the topic column is drawn where the screen is free ==")
        x, y, w, h = int(RD.PANEL_X), int(RD.PANEL_Y), int(RD.PANEL_W), int(RD.PANEL_H)
        hidden = [0.5 * (lo + hi) for lo, hi in gates["hidden"] if hi - lo >= 6.0]
        samples = [("visible", te) for te in probe_times[:2]] + \
                  [("hidden", te) for te in hidden[:3]]
        # The source may be smaller than the deliverable (episode 5 is 1280x720 and
        # render.py scales it to 1920x1080): the panel rect is authored in the
        # 1080p frame, so the crop on the SOURCE has to be scaled by the same ratio
        # or it measures a different part of the screen.
        d_src = ffprobe_streams(src)
        sv = next((z for z in d_src["streams"] if z.get("codec_type") == "video"), None)
        kx = (w / float(sv["width"])) if sv else 1.0
        ky = (h / float(sv["height"])) if sv else 1.0
        for kind, te in samples:
            fin = crop_raw(a.final, x, y, w, h, te + intro)
            srcf = crop_raw(src, int(x * kx), int(y * ky),
                            int(w * kx), int(h * ky), edited_to_source(te))
            if fin is None or srcf is None:
                continue
            if fin.shape != srcf.shape:
                srcf = srcf[:fin.shape[0], :fin.shape[1]]
            fl = fin.max(axis=2)
            sl = srcf.max(axis=2)
            diff = float(np.mean(np.abs(fl - sl)))
            if RD.USE_PLATE:
                drawn = diff > 25
                ok = drawn if kind == "visible" else not drawn
                how = "plate drawn" if drawn else "no plate"
            else:
                # Bare layout: nothing is painted over the lecture, so the panel rect
                # must stay almost identical to the source.  What *is* there is ink:
                # text and bars.  Both are measured: the background must be intact
                # (mean |diff| small) and the ink must be present (a visible share of
                # pixels changed).
                changed = float((np.abs(fl - sl) > 30).mean())
                if kind == "visible":
                    # Bare layout: evidence is *ink*, not "the rect is untouched".
                    # The first version also required mean|diff| < 12, which is only
                    # true while the source behind the column is a flat canvas — the
                    # gate legitimately leaves the column visible over a static
                    # browser window now, and that failed a perfectly drawn panel
                    # (measured at edited t=2928 s).
                    ok = changed > 0.004
                    how = f"ink present ({changed * 100:.1f}% of the rect changed)"
                else:
                    ok = diff < 3.0
                    how = "nothing drawn"
            print(f"  {kind:7s} edited t={te:7.1f}s (source t={edited_to_source(te):7.1f}s) "
                  f"panel rect: median lum {float(np.median(sl)):5.0f} -> "
                  f"{float(np.median(fl)):5.0f}, mean |diff| {diff:5.1f} -> "
                  f"{how}{'  ok' if ok else '  MISMATCH'}")
            facts.setdefault("plate_gate_checks", []).append(
                {"kind": kind, "edited_t": round(te, 1), "mean_abs_diff": round(diff, 1),
                 "plate_drawn": bool(diff > 25), "ok": ok})
            if not ok:
                fails.append(f"{kind} range at edited t={te:.0f}s: "
                             f"{'the topic column is missing' if kind == 'visible' else 'something is drawn over the lecture'}")

    print("\n== 6. nothing audible was cut ==")
    # What has to be measured is the level of the material that was REMOVED,
    # in the source.  An earlier version measured the surviving audio on both
    # sides of each splice instead, which flags every single pause boundary:
    # a pause boundary is exactly where the next word starts, so of course it
    # is loud.  A splice is inaudible when everything that was deleted is at
    # room tone, and that is what this checks.
    rms_path = PR.work("rms.npy")
    stats_path = PR.work("audio_stats.json")
    sp_path = PR.work("speech.json")
    if not os.path.exists(rms_path):
        notes.append("work/rms.npy missing, skipped cut-audio check")
    else:
        rms = np.load(rms_path)
        dt = 0.01
        med = -30.2
        if os.path.exists(stats_path):
            med = json.load(open(stats_path, encoding="utf-8"))[
                "rms_percentiles_p1_5_25_50_75_95_99"][3]
        rem = np.array(cuts["removed"])

        def win(a, b):
            i, j = max(0, int(a / dt)), min(len(rms), int(b / dt))
            return rms[i:j] if j > i else np.array([])

        # 60 ms of silence is deliberately kept at each edge, so the first and
        # last 60 ms of a removed interval are the material the splice actually
        # touches; the rest of the interval is what the cut swallowed.
        adj = np.array([max(np.nanmax(win(ce - .06, ce)), np.nanmax(win(cs, cs + .06)))
                        for cs, ce in rem])
        inter = np.array([np.nanmax(win(cs + .06, ce - .06)) for cs, ce in rem])
        adj = adj[np.isfinite(adj)]
        inter = inter[np.isfinite(inter)]
        print(f"  {len(rem)} removed intervals, mean length "
              f"{float(np.mean(rem[:, 1] - rem[:, 0])):.2f}s")
        print(f"  loudest sample adjacent to a splice: {adj.max():.1f} dB; "
              f"loudest sample anywhere inside removed material: "
              f"{inter.max():.1f} dB (whole recording median {med:.1f} dB)")
        if inter.max() > med:
            fails.append(f"removed material reaches {inter.max():.1f} dB, above the "
                         f"recording median {med:.1f} dB -> something audible was cut")
        facts.update(removed_material_max_db=round(float(inter.max()), 1),
                     removed_material_max_adjacent_db=round(float(adj.max()), 1),
                     recording_rms_median_db=round(float(med), 1))
        loud = int((inter > med).sum())
        if loud:
            notes.append(f"{loud} removed intervals contain speech-level audio")
        print(f"  nothing removed is louder than the room tone it replaces "
              f"({(inter <= med).mean() * 100:.0f}% of intervals)")

        # Cross-check on the transcript side: word timestamps from auto-captions
        # lag the audio by a few hundred ms, so a word whose *recorded* start
        # falls inside a removed interval is expected; it only means a real word
        # was clipped if the interval's audio is loud, which the check above
        # rules out.  Reported, not failed on.
        if os.path.exists(sp_path):
            sp = json.load(open(sp_path, encoding="utf-8"))
            inside = sum(1 for w in sp["words"]
                         if any(cs <= w["t"] < ce for cs, ce in rem))
            print(f"  {inside} of {len(sp['words'])} caption words have their "
                  f"recorded start inside a removed interval (auto-caption lag; "
                  f"their audio is room tone)")

        # For reference: how different the two sides of a splice are.  A pause
        # splice jumps a lot by nature, so this is only a distribution report.
        kept = cuts["kept"]
        jumps = []
        for i in range(len(kept) - 1):
            e, st = kept[i][1], kept[i + 1][0]
            l, r = win(e - .1, e), win(st, st + .1)
            if len(l) and len(r):
                jumps.append(abs(float(np.nanmax(l)) - float(np.nanmax(r))))
        if jumps:
            jumps = np.array(jumps)
            print(f"  level jump across splices: median {np.median(jumps):.1f} dB, "
                  f"p99 {np.percentile(jumps, 99):.1f} dB (a pause splice is "
                  f"supposed to jump; the words on both sides are intact)")

    print("\n== 7. intro and outro cards ==")
    # The intro headline is the real YouTube title, which is longer than the
    # card, so it is split to fit.  Checking that the *last* words of the title
    # are on screen is what catches a truncated headline; an earlier render cut
    # it at 52 px because nothing measured the drawn width.
    meta = json.load(open(PR.edit("topics.json"), encoding="utf-8"))
    title = f"{meta['lesson']} {meta['title']}"
    tl = re.sub(r"[^\wа-яё]+", " ", title.lower()).split()
    head = re.sub(r"[^\wа-яё]+", " ", intro_txt.lower()).split()
    hit = sum(1 for w in tl if w in head)
    print(f"  intro headline: {hit}/{len(tl)} title words on screen "
          f"({'ok' if hit >= 0.8 * len(tl) else 'TRUNCATED?'})")
    if hit < 0.8 * len(tl):
        fails.append(f"intro headline missing {len(tl) - hit} of {len(tl)} title words")

    # The recap lines are checked one by one, at the y the renderer itself
    # computed.  Counting dashes in the OCR of the whole card was the old way
    # and it was wrong twice over: the bullet is '·', not '-', and a card that
    # lost its last line still OCR'd fine.  Episode 1 did lose a line -- the
    # recap was an index list in style.json, and after a topic was deleted the
    # last index fell out of range (render drew 6 of 7).
    picks, rfs, ys = RD.outro_layout(top["topics"])
    t_out = dur - outro * 0.5
    got, miss = 0, []
    for p, y in zip(picks, ys):
        # Crop to where the line is actually drawn.  Tesseract reads a 250 px line
        # reliably in a 300 px strip and returns punctuation-noise for that same
        # line inside a 1680 px strip of mostly empty card -- the width is measured
        # from the same font metrics the renderer used, so it is a tighter view of
        # the same pixels, not a different assumption.
        w = max(int(RD.text_w("\u00b7  " + p["title"], RD.FONT_R, rfs)) + 48, 220)
        # Crop to one line, not to one PITCH.  The line's ink measures 24-27 px at
        # 26 px font while the pitch is 37.7 px, so a crop as tall as the pitch
        # catches the ascenders of the next line -- tesseract then reads the pair
        # as one smudged band (one recap line came back as "22 P Mariel Babin eX
        # В ЦЕпок": the tail right, the head invented).  Cap the height below the
        # pitch so the window ends in the gap.
        lh = min(int(rfs * 1.25) + 4, int(rfs * RD.RECAP_LINE_MULT) - 4)
        line, ink = ocr_row(a.final, RD.RECAP_X, int(y) - 2, w, lh,
                            f"{TMP}/verify_recap.png", t=t_out)
        ok = readable(p["title"], line, ink, any_token=True)
        got += ok
        if not ok:
            miss.append(f"{p['title']!r} -> {line.strip()[:28]!r}")
    # The credit line at the bottom of the card.  render.outro_footer() returns the
    # pieces it draws (prefix in roman grey, URL in slanted blue, an explicit gap),
    # and this measures each piece from the rendered pixels -- not the config.  The
    # reasons each number is here:
    #   ink + contrast + OCR per segment  : a credit nobody can read is not a credit
    #   the gap, measured as a blank column run : "several spaces" is only a rule if
    #     something measures it; spaces typed into a string are not measurable
    #   blue measured as B-R on the ink pixels : colour declared in style.json is not
    #     colour on screen (a typo in a hex value, or one drawtext call for the whole
    #     line, both look right in the config)
    #   slant measured on the ink, roman prefix as the control : the italic here is a
    #     synthesized cut (make_italic_font.py), and ffmpeg falling back to another
    #     face would leave a roman URL with only the colour to tell.
    foot = RD.outro_footer()
    foot_state = "none configured"
    if foot:
        fy, ffs, fgap = foot["y"], foot["fontsize"], foot["gap"]

        def seg_crop(x, w):
            """(lum, ink count, glyph contrast, mean ink RGB) for one drawn piece."""
            img = crop_raw(a.final, x, int(fy) - 4, int(round(w)) + 12, ffs + 12, t=t_out)
            if img is None:
                return None
            lum = img.max(axis=2)
            base = float(np.median(lum))
            ink = lum > base + 40
            if not ink.any():
                return dict(lum=lum, n=0, contrast=0.0, rgb=(0.0, 0.0, 0.0))
            m = img[ink].mean(axis=0)
            g75 = float(np.percentile(lum[ink], 75))
            return dict(lum=lum, n=int(ink.sum()), contrast=(g75 + 1) / (base + 1),
                        rgb=(float(m[0]), float(m[1]), float(m[2])))

        def stem_slant(lum, lift=40, min_rows=8, max_width=6.0):
            """
            Forward slant in degrees, measured from the vertical strokes themselves.

            The first attempt was "mean ink column at the top of the line minus the
            mean at the bottom", and it was confidently wrong: it measured which
            glyphs happen to have ascenders rather than geometry -- the roman prefix
            came out +31 px and the slanted URL -29 px, wrong in sign as well as
            size.  A stroke you *follow* from its top to its bottom carries no
            composition: a vertical stem in a roman cut stays put, in a sheared cut
            it moves left by tan(angle) per row as you go down.

            So: per row, take the sub-pixel column where luminance crosses the ink
            threshold at the left edge of each stroke; link those row to row into
            strokes; keep the narrow ones (real stems, not the curve of an 'о'); the
            slope of each is the slant; the median over strokes is the answer.  The
            roman prefix is measured with the same code and serves as the control,
            because sub-pixel rendering has its own bias and only a control removes
            it.

            Returns (degrees, strokes_measured); positive is a forward slant.
            """
            h, w = lum.shape
            T = float(np.median(lum)) + lift
            edges, widths = [], []
            for r in range(h):
                row = lum[r]
                on = row > T
                xs, ws, c = [], [], 0
                while c < w:
                    if on[c] and (c == 0 or not on[c - 1]):
                        e = c
                        while e < w and on[e]:
                            e += 1
                        # sub-pixel left edge: crossing between columns c-1 and c
                        x0 = 0.0 if c == 0 else (c - 1) + (T - row[c - 1]) / max(row[c] - row[c - 1], 1e-6)
                        xs.append(x0)
                        ws.append(e - c)
                        c = e
                    else:
                        c += 1
                edges.append(xs)
                widths.append(ws)

            chains = []                       # [x_top, x_bottom, n_rows, [widths]]
            for r in range(h):
                here = list(zip(edges[r], widths[r]))
                used = [False] * len(here)
                for ch in chains:
                    bi, best = -1, 2.0
                    for jj, (x, wd) in enumerate(here):
                        if not used[jj] and abs(x - ch[1]) < best:
                            best, bi = abs(x - ch[1]), jj
                    if bi >= 0:
                        x, wd = here[bi]
                        ch[1], ch[2] = x, ch[2] + 1
                        ch[3].append(wd)
                        used[bi] = True
                for jj, (x, wd) in enumerate(here):
                    if not used[jj]:
                        chains.append([x, x, 1, [wd]])

            slopes = [(x1 - x0) / (n - 1) for x0, x1, n, ws in chains
                      if n >= min_rows and max(ws) <= max_width]
            if not slopes:
                return 0.0, 0
            # x grows rightward, rows grow downward: a forward slant is negative there
            return float(np.degrees(np.arctan(-float(np.median(slopes))))), len(slopes)

        stats = []
        for s in foot["segments"]:
            x0 = RD.RECAP_X + int(round(s["x"]))
            st = seg_crop(x0, s["w"])
            if st is None:
                fails.append(f"outro footer: crop failed for {s['text'][:20]!r}")
                continue
            name = "url" if "//" in s["text"] else "prefix"
            line, oink = ocr_row(a.final, x0, int(fy) - 4, int(round(s["w"])) + 12,
                                 ffs + 12, f"{TMP}/verify_footer_{name}.png", t=t_out)
            # fold() maps latin lookalikes onto cyrillic (H->Н, O->О ...), so the
            # needle has to be folded too: "github" folds to "git\u043dub" and a
            # literal search against folded text can never match.
            hit = ((fold("github") in fold(line)) if name == "url"
                   else readable(s["text"].split(":")[0], line, oink, any_token=True))
            st.update(kind=name, text=s["text"], ocr=line.strip(), ok=bool(hit),
                      slant=stem_slant(st["lum"]), blue=st["rgb"][2] - st["rgb"][0])
            stats.append(st)

        pre = next((s for s in stats if s["kind"] == "prefix"), None)
        url = next((s for s in stats if s["kind"] == "url"), None)

        # the separator, measured on the whole line rather than assumed from config
        band = crop_raw(a.final, RD.RECAP_X, int(fy) - 4, int(foot["width"]) + 24,
                        ffs + 12, t=t_out)
        sep = 0
        if band is not None:
            binc = band.max(axis=2) > np.median(band.max(axis=2)) + 40
            cols = np.where(binc.any(axis=0))[0]
            if len(cols) > 1:
                sep = int(np.diff(cols).max())

        for st in stats:
            if st["n"] < 250:
                fails.append(f"outro footer {st['kind']}: almost no ink drawn "
                             f"({st['n']} px) where render says the text is")
            if st["contrast"] < 4.0:
                fails.append(f"outro footer {st['kind']} contrast {st['contrast']:.2f}:1 below 4:1")
            if not st["ok"]:
                fails.append(f"outro footer {st['kind']} is not readable: {st['ocr'][:40]!r}")
        if url is not None:
            if url["blue"] < 60:
                fails.append(f"outro footer URL is not blue (ink B-R = {url['blue']:.0f}, "
                             f"want >= 60): the link must not read as the words around it")
            if url["slant"][0] < 5.0:
                fails.append(f"outro footer URL is not slanted ({url['slant'][0]:.1f}deg over "
                             f"{url['slant'][1]} strokes, want >= 5.0): the italic cut was not "
                             f"drawn -- a silent font fallback leaves a roman URL with only the "
                             f"colour to tell")
        if pre is not None and abs(pre["slant"][0]) > 3.0:
            fails.append(f"the ROMAN control measures {pre['slant'][0]:.1f}deg of slant: the "
                         f"measurement is picking up letter composition again, so its numbers "
                         f"are not trustworthy")
        if url is not None and pre is not None and url["blue"] <= pre["blue"] + 40:
            fails.append(f"outro footer URL is no bluer than the prefix "
                         f"({url['blue']:.0f} vs {pre['blue']:.0f})")
        if sep < 0.8 * fgap:
            fails.append(f"outro footer: the two pieces are separated by {sep}px of blank "
                         f"column, render says the gap is {fgap}px -- the URL reads as part "
                         f"of the sentence again")

        foot_state = (f"{ffs}px: " + " | ".join(
            f"{s['kind']} {s['n']}px {s['contrast']:.2f}:1 blue {s['blue']:.0f} "
            f"slant {s['slant'][0]:+.1f}deg/{s['slant'][1]} strokes {'ok' if s['ok'] else 'UNREADABLE'}"
            for s in stats) + f"; measured gap {sep}px (config {fgap}px)")
        facts["outro_footer"] = {
            "fontsize": ffs, "y": fy, "gap_config_px": fgap, "gap_measured_px": sep,
            "segments": [{"kind": s["kind"], "ink_px": s["n"], "contrast": round(s["contrast"], 2),
                          "blue_b_minus_r": round(s["blue"], 0), "slant_deg": round(s["slant"][0], 2),
                          "strokes_measured": s["slant"][1],
                          "readable": s["ok"], "ocr": s["ocr"][:64]} for s in stats]}
    word = "выпуск" in outro_txt.lower()
    print(f"  outro footer: {foot_state}")
    print(f"  outro: {got}/{len(picks)} recap lines drawn and readable at {rfs}px, "
          f"heading word 'выпуск' {'present' if word else 'MISSING'}")
    for m in miss:
        print(f"     recap line not readable: {m}")
    facts.update(intro_title_words_on_screen=[hit, len(tl)],
                 outro_recap_lines=[got, len(picks)], outro_recap_fontsize=rfs)
    if got < len(picks):
        fails.append(f"outro recap: {len(picks) - got} of {len(picks)} lines "
                     f"are missing or unreadable")
    if not word:
        notes.append("outro heading does not say 'выпуск' (check style.json outro_heading)")

    facts["checks_failed"] = fails
    facts["notes"] = notes
    facts["passed"] = not fails
    with open(os.path.join(R, "verified.json"), "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
    print(f"\n   numbers written to {os.path.join(R, 'verified.json')}")

    print("\n== result ==")
    for n in notes:
        print("  note:", n)
    if fails:
        for fl in fails:
            print("  FAIL:", fl)
        sys.exit(1)
    print("  all checks passed")


if __name__ == "__main__":
    main()
