#!/usr/bin/env python3
"""
make_italic_font.py -- synthesize the oblique cut Manrope does not ship.

Manrope has no italics: the upstream repo (googlefonts/manrope) ships roman
cuts only -- no italic files at all.  The outro credit line wants its URL
slanted (a link among plain text is read as a link when it is a different
shape *and* colour, not colour alone), so the italic has to be made here, from
the same family, by shearing the outlines.

What this does, and why each step matters:

  1. Shear the outlines: x' = x + shear*y  (y grows upward in font units, so a
     point at the cap line moves right and a point on the baseline does not --
     that is the slant).  Applied once, to every outline.
  2. Composites are DECOMPOSED first.  A glyph like 'Д' or 'Э' with an accent
     is a base outline plus a component placement matrix.  If you shear the
     whole table and also let the outer shear reach through the component
     matrix, the base gets sheared twice and every accent lands in the wrong
     place.  Flattening to simple outlines removes the whole class of bug.
  3. Advance widths are left alone.  Both neighbours slant the same way, so the
     space between glyph tops is the space between their bottoms.  A shear of
     ~11 degrees needs no metric compensation; anything wider and you must
     widen advances or '//'/ll start to collide.
  4. post.italicAngle and the OS/2 italic bit are set, so anything that asks
     the font whether it is italic gets an honest answer instead of a lie.

Reproducible: the italic is derived, never committed as a mystery binary -- if
fonts/Manrope-Medium-Italic.ttf is missing, build it with this script (the file
header in style.json points here).

Usage:
  make_italic_font.py                       # fonts/Manrope-Medium-Italic.ttf at 11 deg
  make_italic_font.py --angle 8 --out x.ttf
"""
import argparse
import math
import os

from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def make(src, dst, angle, tracking=0.025):
    if not os.path.exists(src):
        raise SystemExit(f"source font not found: {src}")
    shear = math.tan(math.radians(angle))
    shearing = Transform(1, 0, shear, 1, 0, 0)   # x' = x + shear*y

    f = TTFont(src)
    upm = f["head"].unitsPerEm
    glyf = f["glyf"]
    hmtx = f["hmtx"]
    glyph_set = f.getGlyphSet()   # TTFont-level: honours glyf + loca
    extra_adv = int(round(upm * tracking))

    n_simple = n_decomposed = 0
    for name in glyf.keys():
        rec = DecomposingRecordingPen(glyph_set)   # flattens components
        glyph_set[name].draw(rec)
        was_composite = glyf[name].isComposite()
        pen = TTGlyphPen(glyph_set if rec.value else None)
        if rec.value:                       # replay the flattened outline
            rec.replay(TransformPen(pen, shearing))
        g = pen.glyph()                     # outline-less: space, .notdef
        if g is None:
            g = _empty(rec)
        else:
            g.recalcBounds(glyf)
        glyf[name] = g
        if name in hmtx.metrics:
            adv, lsb = hmtx.metrics[name]
            new_lsb = g.xMin if (rec.value and hasattr(g, "xMin")) else lsb
            hmtx.metrics[name] = (adv + (extra_adv if rec.value else 0), new_lsb)
        n_decomposed += 1 if was_composite else 0
        n_simple += 1

    # Drop TrueType bytecode hinting (fpgm, prep, cvt ) and glyph instructions:
    # the hints were authored for vertical roman stems and snap sheared stems to
    # wrong pixel columns at 20 px in FreeType (e.g. 'tt', 'ti', '1/' in URLs).
    for tbl in ("fpgm", "prep", "cvt "):
        if tbl in f:
            del f[tbl]
    for name in glyf.keys():
        g = glyf[name]
        if hasattr(g, "program") and g.program:
            g.program.fromBytecode(b"")

    # post.italicAngle is measured counter-clockwise from vertical: a right
    # slant is NEGATIVE in this table.
    f["post"].italicAngle = -angle
    # Say it is italic in every table that asks, and stop claiming it is the
    # regular style: an italic cut that also sets the 'regular' bit is what the
    # fontTools validation complains about, and the complaint is correct.
    os2 = f["OS/2"]
    os2.fsSelection = (os2.fsSelection & ~(1 << 6)) | 1          # clear REGULAR, set ITALIC
    f["head"].macStyle = (f["head"].macStyle & ~0b01) | 0b10     # clear BOLD, set ITALIC

    _rename(f, src, dst, angle)

    if os.path.exists(dst):
        os.remove(dst)
    f.save(dst)
    return dict(shear=round(shear, 4), glyphs=n_simple, composites_flattened=n_decomposed,
                angle=angle, upm=upm)


def _empty(rec):
    """An outline-less glyph (space, .notdef) stays outline-less."""
    pen = TTGlyphPen(None)
    rec.replay(pen)
    return pen.glyph()


def _rename(f, src, dst, angle):
    """
    Give the derived cut its own family/full names.

    The outlines are a modification of an OFL font, which OFL allows; the
    reserved-name clause is why the derived file must not pretend to be the
    original font file.  It also keeps fontconfig/ffmpeg from having two
    identical names pointing at different cuts.
    """
    stem = os.path.splitext(os.path.basename(dst))[0]
    base = os.path.splitext(os.path.basename(src))[0]
    fam = "Manrope Italic" if "Italic" in stem else f"{base} Italic"
    full = f"{stem.replace('-', ' ')}"
    records = {
        (1, 0, 1, 0): fam, (1, 0, 3, 1): fam,
        (1, 0, 4, 0): full, (1, 0, 6, 0): full,
        (1, 0, 2, 0): f"{stem} : synthetic oblique",
        (1, 0, 5, 0): stem.replace(" ", ""),
        (1, 0, 16, 0): fam, (1, 0, 17, 0): full,
    }
    nmt = f.get("name")
    if nmt is None:
        return
    for (pid, eid, nid, lid), val in records.items():
        try:
            nmt.setName(val, nid, platID=pid, platEncID=eid, langID=lid)
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.join(ROOT, "fonts/Manrope-Medium.ttf"))
    ap.add_argument("--out", default=os.path.join(ROOT, "fonts/Manrope-Medium-Italic.ttf"))
    ap.add_argument("--angle", type=float, default=7.5,
                    help="degrees of forward slant; 7.5 is a clean UI oblique slant")
    ap.add_argument("--tracking", type=float, default=0.025,
                    help="extra advance width as fraction of UPM to prevent '/' or 'ti' collision")
    a = ap.parse_args()
    info = make(a.src, a.out, a.angle, a.tracking)
    print(f"{os.path.relpath(a.out, ROOT)}: {info['angle']}deg shear {info['shear']} "
          f"over {info['glyphs']} glyphs ({info['composites_flattened']} composites flattened), "
          f"upm {info['upm']}")

    # Self-check: the slant must actually be visible in the rendered shape, and
    # the file must still render the text the credit line uses.  A fontTools
    # edit that silently produced a broken table would otherwise be discovered
    # in the middle of a 20-minute encode.
    from PIL import Image, ImageFont
    probe = "github.com/timoti1/ai-driven-projects"
    fs = 20
    for path, tag in (a.src, "roman"), (a.out, "italic"):
        ft = ImageFont.truetype(path, fs)
        w, h = ft.getbbox(probe)[2], ft.getbbox(probe)[3]
        top_r = ft.getbbox("l")[2]
        print(f"  {tag:7s} {os.path.basename(path)}: '{probe[:18]}…' bbox {w}x{h}, "
              f"'l' width {top_r}")
    roman = ImageFont.truetype(a.src, fs).getbbox("l")[2]
    ital = ImageFont.truetype(a.out, fs).getbbox("l")[2]
    if ital <= roman:
        raise SystemExit(f"derived font is not slanted: 'l' measures {ital} px, "
                         f"roman {roman} px -- shear did not reach the outlines")
    print(f"  slant verified: 'l' {roman} -> {ital} px "
          f"(the shear shows up in the shape, not only in the flag)")

    # Reload and read the flags back: a file that renders but still reports
    # itself as roman italic, or as both regular and italic, is a lie that shows
    # up later in whatever asks (ffmpeg picks nothing from it, but editors and
    # fontconfig do, and this script's own claim is that the cut is honest).
    chk = TTFont(a.out)
    fsel, mac = chk["OS/2"].fsSelection, chk["head"].macStyle
    ang = chk["post"].italicAngle
    bad = []
    if not fsel & 1:
        bad.append("OS/2.fsSelection italic bit clear")
    if fsel & (1 << 6):
        bad.append("OS/2.fsSelection still claims REGULAR")
    if not mac & 0b10:
        bad.append("head.macStyle italic bit clear")
    if ang >= 0:
        bad.append(f"post.italicAngle is {ang}, expected negative for a forward slant")
    if bad:
        raise SystemExit("italic flags wrong after reload: " + "; ".join(bad))
    print(f"  flags verified after reload: italicAngle {ang}, fsSelection {fsel:#04x}, "
          f"macStyle {mac:#04x}")


if __name__ == "__main__":
    main()
