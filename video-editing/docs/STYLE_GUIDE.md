# Style guide

The look of a LearnToCode lecture edit, and how to change any part of it
without breaking the rest.  Everything visual is read from `edit/style.json`
by `scripts/render.py` and `scripts/make_plate.py`; colours are `0xRRGGBB`,
geometry is pixels on a 1920x1080 canvas.

`style.json` is the single source of truth.  If a number is hard to find
here, it is not a house-style decision and should not be tuned casually.

---

## Identity

Dark instrument panel floating over the lecture.  Cold blue accent for
"current", green for "done", neutral grey-blue for everything waiting.  The
panel never fights the lecturer for attention: it sits in the grey margin of
the Paint canvas, and it disappears entirely the moment the lecturer needs
that space.

```
accent        0x39c6ff   current topic, progress rail, plate border
accent_done   0x7ee787   finished: tick and finished bar segment
track         0x23272f   empty bar trough, progress rail track
bare_text     0x102a43   every topic label (bare layout)
bare_bar_*    see "Layout" below -- the bar is the state model
card_bg       0x0b0f16   intro/outro cards (opaque)
text_primary  white      current topic only, and only bold
text_done     0xe8eef5   finished topics
text_upcoming 0xc4cfd9   topics that have not started
text_card_body 0xcfd8e3  intro/outro body copy
text_card_meta 0x9fb0c3  intro/outro metadata (counts, durations, footer)
```

Typography is **Manrope** (`fonts/Manrope-Semibold.ttf` for emphasis,
`fonts/Manrope-Medium.ttf` for body) — a geometric grotesque with complete
Cyrillic and fixed-width numerals, under the SIL Open Font License 1.1, so it
ships in `fonts/` with `fonts/OFL.txt` rather than being installed system-wide.

DejaVu Sans is kept for exactly one glyph: the ✓ tick.  Manrope has no U+2713,
and drawing the tick from a font that has it (`fonts.tick` in `style.json`) is
cheaper than mixing two typefaces anywhere else.  Do not "unify" this by
drawing the tick in Manrope — it renders as a blank box.

The hierarchy inside the dashboard is carried by three things at once, never
by brightness alone:

| state    | weight | colour               | extra                        |
|----------|--------|----------------------|------------------------------|
| current  | bold   | white `text_primary`        | accent dot + accent row bar + 2 px outline |
| done     | regular| 0xf7faff `text_done` (lightest) | accent ✓ + 2 px outline, no row bar |
| upcoming | regular| 0x919dab `text_upcoming` (dimmest) | 1 px subtle outline (`@0.32`), no row bar |

Brightness order is upcoming < done < current.  Per-row progress bars are drawn
**only under the active row**: drawing 25 horizontal track bars at once created
a heavy venetian-blind grid across the panel, and using a 2 px dark outline on
dim upcoming text made the glyphs look hollow ("inverted outline") over a bright
canvas.  Giving upcoming rows a gentle 1 px `@0.32` outline and omitting inactive
row bars makes the panel airy and calm while keeping the active topic unmistakable.

---

## Layout: timecode, label, thin bar (no card)

The topic column is drawn **straight on the video**.  There is no plate, no
backdrop rectangle and no per-row colour coding:

```
dashboard.plate           false          true = the old rounded card (kept)
dashboard.timecode        true           the topic's start time, left of every label
dashboard.timecode_fontsize 14          one px smaller than the label
dashboard.timecode_gap   18             px between the timecode column and the label
dashboard.timecode_pad_hours true       "0:04:16" -> "00:04:16", constant width
dashboard.show_total      false          the header is a timer only, no episode length
fonts.mono                fonts/DejaVuSansMono.ttf   the timecode face
dashboard.row_bar_h      2              the bar under every row
palette.bare_text         0x102a43      ONE colour for every label
palette.bare_halo         0xffffff@0.42 1 px halo, so thin stems survive dark video
palette.bare_bar_track    0x8fa0b2@0.22 empty bar: visible, but quieter than the text
palette.bare_bar_fill     0x0b63c4      the playing topic's bar
palette.bare_bar_done     0x2f4f75      a finished topic's bar, painted fully
```

Why each number:

* **One dark slate for every label.**  A mid grey cannot work: it fails on the
  white Paint canvas (244) and on dark video at once.  `0x102a43` measures
  **13.3:1** on the canvas and **11.7:1** over a busy test pattern; white text
  measures 1.1:1 on the canvas and is not an option, whatever it does on dark
  frames.  The 1 px `bare_halo` is nearly the page colour, so it is invisible on
  a light background and buys contrast where the video goes dark.
* **State is the bar, not the colour.**  An empty track means "not reached", a
  partially filled bar means "playing now", a full bar means "finished".  The
  live row is also bold — weight is not colour, so the "all labels look the same"
  rule holds.
* **The bar spans the label column, not the label's own width.**  Measured
  per-label bars make "half filled" mean a different number of pixels on every
  line; a consistent ruler is what makes a fraction readable.
* **Track alpha 0.22.**  At 0.55 the 25 empty tracks read as ruled table lines
  and the panel looked like the grey card again, only striped (GOTCHAS 51).
* **The timecode column is a real column.**  Zero-padded to `00:MM:SS`, set in a
  monospace face (`fonts.mono`, DejaVu Sans Mono, Bitstream Vera licence, shipped
  in `fonts/`), right-aligned on a width measured from the widest value the
  episode can print.  All three are needed: with a proportional face a `1` is
  narrower than a `0` and the colons do not stack — `0:04:16` next to `0:10:08`
  is a ragged edge, which is exactly what it looked like before.
* **The timer is right-aligned on the timecode column.**  Bold and regular mono
  have the same advance width, so measuring the widest padded value of the
  episode and right-aligning on `tc_x + tc_w` puts the timer's digits exactly
  over the timecodes below it (both start at the same pixel, 1618.6 on episode 2);
  a left-aligned timer sat 3 px to the left.
* **The header is a timer.**  Only the elapsed clock is drawn
  (`dashboard.show_total: false`); the total duration used to sit beside it and
  the pair read as one confusing number.

The plated layout is still selectable (`dashboard.plate: true`) for a future
episode recorded over a bright slide deck, where text genuinely needs a
backdrop. `make_plate.py`, `plate_alpha`, `plate_radius`, `plate_bg` and the
three-colour row hierarchy (`text_upcoming` / `text_done` / `text_primary`) all
belong to that path and are still measured by the plated probe.

## No per-row pills

Labels are plain text on the plate.  They used to sit on their own dark chips
(`drawtext box=1`), which solved legibility but made the panel read as a stack
of buttons instead of a table of contents:

```
dashboard.text_box         false
dashboard.text_box_color   0x000000@0.42   still there, only used if text_box is true
dashboard.text_box_borderw 8
dashboard.text_border_w    2
dashboard.text_border_color 0x000000@0.60  outline that stops anti-aliased edges from glowing
```

Legibility then comes from the plate colour plus a 2 px outline, and both numbers
are measured, not assumed — **and they are two different numbers, which is easy to
get wrong**:

| what is measured | flat canvas | busy slide | bar |
|---|---|---|---|
| text against the plate (`row_glyph`, per row) | 2.30:1 finished / 2.50:1 live | 2.25:1 / 2.5:1 | hierarchy ≥ 2.0 and upcoming ≤ 0.8× finished |
| glyph against the 2 px outline around it (`local_contrast`) | **4.79:1** | **4.93:1** | ≥ 4:1 |
| can the row actually be read (tesseract, current + done) | 9/9 | 9/9 | every row read back |

The 4.8:1 is *edge* contrast: a light glyph is resolved against the dark band
immediately around it, and that band is the outline.  It is the number the outline
is judged by — with a 1 px outline at the same plate settings it drops to 3.59:1 —
while the plate itself is only 2.3:1 behind the text.  Neither number alone says
"readable": the OCR is what proves it, and it is run on every current and finished
row.  (An earlier version of this document called the 4.8:1 "contrast against the
surface the text is drawn on"; that was the pill-era wording and it made the two
numbers look like a contradiction — GOTCHAS 41.)

## Row states: dim, bright, live

A row's colour carries its state, so the panel reads peripherally without being
read at all:

| state | colour | weight | marker | glyph/plate (measured) |
|---|---|---|---|---|
| not reached yet | `palette.text_upcoming` `0x8a95a2` | regular | — | **1.48:1** |
| finished | `palette.text_done` `0xe8eef5` | regular | `✓` | **2.31:1** |
| happening now | `palette.text_primary` white | bold | dot | **2.5:1** |

Upcoming rows are *supposed* to be barely visible: 22 rows at full brightness
make one wall of equal text, and the live row stops standing out (DECISIONS 17).
The dim colour is still checked — `palette.min_upcoming_contrast` (1.35:1) keeps
it findable, and the probe requires upcoming rows to measure at most 0.8× a
finished row, so the hierarchy is measured rather than declared.

Static panel furniture — the heading, the total duration next to the clock — uses
`text_done`, not the dim colour.  Dim means "has not happened yet"; putting
permanent text in that colour would make it read as something pending.

`text_box` is kept as a switch rather than deleted because a future episode may
be recorded over a bright slide deck instead of a grey Paint canvas.  If
`probe_dashboard.py` ever reports under 4:1 on the busy background, set it back
to `true`; the plate does not have to get more opaque to fix that.

---

## Geometry

```
dashboard.layout    right_column
dashboard.panel_x   1600     plate left edge
dashboard.panel_w   290      plate width (right edge x=1890, i.e. 30 px of margin
                             to the screen edge -- see "Margin to the frame edge")
dashboard.panel_y   118      top of the column (below the editor's tab strip: at 77 the
                             clock was drawn over the tabs and could not be read)
dashboard.panel_h   856      column height (bottom edge stays at y=974)
dashboard.list_y    210      first topic row; the hairline sits 10 px above it and the
                             heading + timer on the line above the hairline, so all three
                             move together
dashboard.row_h     34       row pitch; render.py grows or shrinks it to fill the plate
dashboard.row_h_max 44       never taller than this, even with two topics
dashboard.row_bottom_clear 16  rows stop this far above the plate's bottom edge
dashboard.row_fontsize 15
dashboard.row_bar_h 3        per-row progress bar under each label
dashboard.tick_fontsize 17   the ✓ (drawn in fonts.tick)
dashboard.marker_dot 7       the square dot that marks the current row, px
dashboard.clock_fontsize 26       elapsed clock
dashboard.clock_total_fontsize 18 total duration, next to it
dashboard.clock_gap 12       px between them (a 1 px divider sits between the two)
dashboard.header_fontsize 13
dashboard.list_header "ТЕМЫ ВЫПУСКА"
dashboard.progress_steps 8   per-row bar quantisation
dashboard.global_steps 40    overall rail quantisation
dashboard.global_bar_w  4
```

### Margin to the frame edge

The plate used to run to `x = 1920`, flush against the right edge of the frame.
It is now 290 px wide and stops at 1890.  Nothing in the panel needs the last
30 px: the widest label is 175 px of the 248 px text column, and the header band
(clock + divider + total duration) needs 195 px of the plate.  A panel that
touches the frame edge reads as part of the video player's own chrome; a 30 px
gap reads as an object floating over the picture.

Re-measured after the change: the widest label still fits at the wanted 15 px
(no font shrink), the header band fits with 95 px spare, and `panel_gates.py`
reports the same 340.4 s of hidden browser activity — narrowing the plate did not
expose anything the lecturer uses.

Why the right column: this is a screen recording of MS Paint, and Paint's
canvas stops short of the screen edge.  Below the ribbon (`y > 110`) and above
the taskbar (`y < 1010`), everything from `x = 1600` to the edge is empty grey
margin, so an overlay there covers nothing the lecturer does.  A bottom strip
would have covered the drawing area, and a mosaic along the bottom covered
about 12 % of the picture for no gain.

`row_h` is a *starting* pitch, not a fixed one.  `dashboard_layout()` computes
the room between `list_y` and the plate's bottom edge minus `row_bottom_clear`, divides by the topic count and clamps the result to `row_h`…`row_h_max`, then
shrinks the font if the row would not hold it.  A 30-topic episode keeps the
same plate and gets 27 px rows automatically; a 12-topic episode gets taller
rows instead of a plate that ends in an empty band.  Nothing is re-measured by
hand.

The clock and the heading above the list are positioned from `RULE_Y` — the
plate-local y of the hairline that is baked into the plate PNG.  `make_plate.py`
imports it from `render.py` instead of recomputing it, which is the only reason
the rule cannot drift away from the text above it.

Labels are fit to the space by measurement, not by hand-trimming:
`render.py` asks PIL how wide the string is in the chosen font and, if it does
not fit, shortens the font, then wraps.  That is how "Этапы S1…Sn" and
"Корпоративная БД" both fit in 278 px on any machine, with no dependency on
fonts being preinstalled.

---

## Visibility gates

The plate is not drawn when the lecturer is using that part of the screen:

```
dashboard.visible_ink_share      0.02   share of *structure* in the column rect that hides it
dashboard.gate_pad_source        1.0    s of slack around each detected occupancy stretch
dashboard.gate_merge_source      4.0    s: occupancies closer than this merge
dashboard.gate_min_visible_source 6.0   s: shorter clear stretches are swallowed (anti-flicker)
dashboard.gate_min_hidden_source   2.0   s: shorter occupancies are ignored
(episode 1's gates were produced by exactly these numbers; `panel_gates.py
--help` overrides any of them for an experiment)
```

`scripts/panel_gates.py` measures occupancy from the 2 fps thumbnails
(`work/thumbs2fps.npy`) and writes `edit/panel_gates.json` in **edited**
seconds.

Occupancy is **structure**, not darkness: the share of the column rectangle that
deviates from that rectangle's own median luminance by more than 25 levels.  The
old measure ("pixels darker than 110") missed light-coloured dialogs, so the
panel was drawn on top of an open Paint property sheet (measured at edited
t=7110 s).  A flat area of *any* colour scores ~0 and stays visible — which is
correct, the panel is readable on a flat pale-blue canvas.  `render.py` ANDs those windows into every dashboard filter's
`enable` expression, so plate, border, clock, labels, ticks and bars all
vanish and reappear together — no half-drawn panel.

The thresholds are deliberately loose in one direction only: it is acceptable
for the panel to hide a little too eagerly, and not acceptable for it to cover
the lecturer's content.  Episode 1 hides for 340 s (5.5 %), all of it where a
browser tab was opened in the right column.

---

## Cards (intro and outro)

```
cards.intro_dur  7.0
cards.outro_dur  10.0
cards.lesson_fontsize     42    channel / lesson line
cards.title_fontsize      52    episode title
cards.title_max_width   1680    wrap width, 20 px margin each side
cards.meta_fontsize       30    duration, topic count line
cards.outro_heading       "Что разобрали в этом выпуске"
cards.recap_fontsize      26    one line per recap topic
cards.recap_line_mult     1.45  line pitch as a multiple of the font size
cards.recap_bottom        940   the list must end above this y
cards.outro_next     "Продолжение следует"
```

Wording rules, both of them earned the hard way:

- **"урок" is wrong.**  These are episodes of a course, not lessons; the
  lecturer says "выпуск"/"лекция".  The heading above says "выпуск" and the
  dashboard header says "ТЕМЫ ВЫПУСКА".
- **The title must fit.**  The source title is reused verbatim, so
  `render.py` measures it and wraps at `title_max_width`, shrinking the font
  only if two lines still do not fit.  A 52 px title that needs 2356 px on a
  1680 px canvas is how the first render looked cut off on the right.

The outro lists a *sample* of topics, not all 22 — a wall of 22 lines at 26 px
does not fit and is not worth reading.  Which topics are chosen is **not** a
style setting: the topics carry `"recap": true` in `edit/topics.json`, next to
the line they name.  It used to be `cards.recap_pick = [1,5,8,11,13,19,22]` here,
and when a topic was deleted from this episode the list quietly fell out of range
and the card drew 6 of 7 lines (GOTCHAS #32).

`recap_line_mult` is a multiplier, not a pixel height: when the list does not fit
above `recap_bottom`, the font shrinks and the spacing shrinks with it.  (The old
key `recap_line_h: 46` was an absolute height that nothing read — a style key that
looks like a setting but is never used is worse than no key.)

### The credit line

At the bottom of the outro card, in smaller type than the recap list above it.
It is one line of text and **two pieces of ink**:

```
cards.footer_text      "Видео обработано с помощью ИИ:"      grey, roman
cards.footer_url       "https://github.com/…/video-editing"  blue, italic
cards.footer_gap       28      px of empty plate between the two segments
cards.footer_fontsize  20      vs 26 px for the recap list above it
cards.footer_color     0x9aa8b6
cards.footer_url_color 0x79c0ff
cards.footer_y         1008    bottom of the card, clear of the card text
```

Three properties, each with a number behind it:

| property | how | measured |
|---|---|---|
| smaller than the topic list | 20 px against the list's 26 px | ink 1794 + 4295 px vs ~9000 px for a recap line |
| readable over a moving background | grey `0x9aa8b6` with a 2 px outline `0x141c26` | 7.29:1 against the card, gate 2.0 against the busiest frame |
| unlike the list, and unlike its own prefix | italic + link colour + a physical gap | slant 11.1°, B−R = 77 vs 17 for the prefix, gap 32 px |

**Two pieces, not one string.** A URL printed in the same grey as the prefix is
one smear: nothing separates "what this is" from "where to go".  So the prefix
and the link get different shape (roman/italic) and different hue (grey/blue),
and they are separated by `footer_gap` pixels of plate rather than by spaces
typed into the text — a gap you can measure as a run of blank columns is a
setting, a run of spaces is a coincidence.  One `drawtext` carries one font and
one colour, which is why there are two of them.

**The italic had to be built — and stripped of vertical roman bytecode hints.**
Manrope ships no italics at all.  `scripts/make_italic_font.py` shears the
outlines by **7.5°** (a clean UI oblique rather than an aggressive 11° slant),
adds **+2.5 % UPM (+50 units) tracking** to `hmtx` advance widths, updates
each glyph's `lsb` to its sheared `xMin`, and **strips TrueType bytecode hinting
tables (`fpgm`, `prep`, `cvt `) plus per-glyph instructions**.  Why strip hints:
Manrope's TrueType instructions were authored for vertical stems; when FreeType
executed those vertical grid-fitting hints on sheared outlines at 20 px, it
snapped adjacent letters onto the same pixel column (`tt`, `ti`, `1/` collided
in `https://github.com/timoti1/...`).  With bytecode hints removed and FreeType
auto-hinting cleanly at 7.5°, the URL reads with uniform kerning (`+8.9°`
measured stroke slant, 9.42:1 contrast).

**Blue is a distinguishability number, not a taste.** The gate is B−R ≥ 40 and
the footer measures 77 against the prefix's 17.  The panel's own blue is B−R =
17, so a grey URL and the plate behind it are the same colour by that metric,
and a link has to beat the surface it sits on.

`render.outro_footer()` returns the two segments (text, font, colour, x, w) and
`verify_output.py` measures the same boxes: ink, contrast, OCR, gap, blueness
and slant.  `footer_y` is checked against both the frame height and the card
text above it.  The slant is measured on strokes, not on the line's ink
distribution — see GOTCHAS 42.

---

## Motion and sound

```
transitions.content_fade_in   0.5     fade from black into the lecture
transitions.content_fade_out  1.2     fade to black before the outro
transitions.intro_fade_in     0.8
transitions.intro_fade_out    0.9
transitions.outro_fade_in     0.6
transitions.outro_fade_out    1.6
audio.highpass 70             Hz, removes desk rumble
audio.denoise_nr 11 / denoise_nf -32   light broadband denoise, tuned not to eat consonants
audio.dynaudnorm_*            frame-normalising compressor (250 ms frames, gain 13, peak 0.45)
audio.limiter 0.95            final ceiling, 0.95 of full scale
audio.bitrate 160k / sample_rate 48000
```

The audio chain is applied once, to the whole edit, by `render/audio_cut.wav`
+ these filters in `render.py`'s audio chain.  Normalising audio *before*
cutting is a mistake: the normaliser looks at neighbours across a cut and
pumps.  160k AAC is transparent enough for speech at 1080p25.

`delivery` (codec/crf/preset/pix_fmt/audio) is the *size-limited copy*: CRF 28
`libx264` + 128k AAC + faststart, ~1.2 GB for a 1 h 44 min episode.  The master
is always rendered at `encode/`, never at `delivery/`, because a delivery copy
is re-encoded from a master, not from the analysis.: on this source
(talking head + text on white canvas) QP 20 keeps 15 px dashboard text crisp.
`encode.gop` 50 = 2 s keyframe interval so seeking is cheap; 25 would double
the file for no visible gain.  `--preset draft` (crf/qp 30, `veryfast`) is for
test renders only — dashboard text visibly smears at QP 30 in motion.

---

## Legibility, measured

The look is not a matter of taste here, because the dashboard has to survive a
2-hour lecture on a small laptop screen.  `scripts/probe_dashboard.py` encodes
the real dashboard over (a) a flat canvas colour and (b) a busy moving pattern,
and asserts different things depending on the layout.

**Bare layout (`dashboard.plate: false`, default)** — `bare_main()`:

- label contrast against the surface it is drawn on, measured from the frame
  with no dashboard: ≥ 4.5:1 on the canvas (13.31:1 measured);
- for the rows a viewer reads — the live row and the finished ones above it —
  tesseract reads the label back, on both backgrounds (10/10);
- **every timecode reads back** as `digit:digit digit` — a row without its time
  is a row you cannot jump to;
- the bar states, measured by fill hue per column: `done = 1.00`,
  `current = 0.10..0.95`, `upcoming = 0.00` (measured 1.00 / 0.50 / 0.00).

**Plated layout (`dashboard.plate: true`)** — the original probe:

- corners of the plate are actually transparent (rounded, not square);
- effective alpha measured from a clean patch within 0.05 of `plate_alpha`;
- edge contrast ≥ 4:1 — the glyph against the 2 px outline around it — on both
  backgrounds (this is what broke when the pills went away, and what the outline
  buys: 1 px instead of 2 px gives 3.59:1).  It is not the text/plate number, which
  is 2.3:1;
- tesseract reads the live and finished rows back on both backgrounds;
- upcoming rows carry ink above `palette.min_upcoming_contrast` and measure
  ≤ 0.8× a finished row.

`verify_output.py` repeats the parts that can only be checked on the encoded
file: OCR of the clock and three rows at four timestamps, the per-row bar fills
(1.00 / partial / 0.00), and — for the bare layout — that the panel rectangle is
*not* covered (mean |diff| < 12 against the source, with ≥ 0.4 % of pixels
changed by the ink).  For the plated layout it checks the opposite: the plate is
present where the screen is free and absent inside the gate windows.

Run the probe after every `style.json` change; it costs half a minute and it is
the only thing standing between a typo and a 21-minute render.
