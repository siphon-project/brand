<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="wordmark/siphon-lockup-reversed.svg">
    <img src="wordmark/siphon-lockup.svg" alt="SIPhon" width="420">
  </picture>
</p>

Logos, lockups, colours and type for the SIPhon projects.

Everything is vector first. Text in every SVG is converted to outlines, so nothing needs the fonts installed.

## What is in here

| Path | What it is |
| --- | --- |
| `mark/` | The arc mark alone. `siphon-mark.svg` (ink and orange) for light grounds, `-reversed` (white and orange) for dark, `-on-accent` for the orange ground. |
| `mark/small/` | Simplified marks for small sizes, light and `-reversed`. See minimum sizes below. |
| `wordmark/` | Mark plus "SIPhon", horizontal. Light, reversed, on-accent. Transparent background. |
| `repo/` | "SIPhon" plus the mono suffix, one per repo, light and `-reversed`. Transparent background. |
| `header/` | 1280x320 README banners, PNG and SVG, one per repo, white and `-reversed` (ink ground). |
| `avatar/` | Org avatar, 512 and 280 PNG (dark ground), plus the `-alt` on orange. Full-bleed squares, GitHub rounds them itself. |
| `favicon/` | `favicon.svg`, `favicon.ico` (16, 32, 48), `apple-touch-icon.png` (180), `icon-192.png`, `icon-512.png`. The touch and app icons are full-bleed, the OS masks them. |
| `tokens/` | `siphon.css` and `siphon.json`: colours and font stacks. |
| `fonts/` | The two typefaces with their licences. |
| `scripts/build.py` | Regenerates all of the above. |

## Which lockup for which repo

| Repo | Suffix | Lockup | Header |
| --- | --- | --- | --- |
| siphon-sip | /sip | `repo/siphon-sip.svg` | `header/siphon-sip.svg` |
| siphon-rtp | /rtp | `repo/siphon-rtp.svg` | `header/siphon-rtp.svg` |
| siphon-pbx | /pbx | `repo/siphon-pbx.svg` | `header/siphon-pbx.svg` |
| siphon-sbc | /sbc | `repo/siphon-sbc.svg` | `header/siphon-sbc.svg` |
| siphon-sigtran | /sigtran | `repo/siphon-sigtran.svg` | `header/siphon-sigtran.svg` |
| siphon-http | /http | `repo/siphon-http.svg` | `header/siphon-http.svg` |
| siphon-smpp | /smpp | `repo/siphon-smpp.svg` | `header/siphon-smpp.svg` |
| pipecat-siphon | /pipecat | `repo/pipecat-siphon.svg` | `header/pipecat-siphon.svg` |
| siphon-diameter (future) | /diameter | `repo/siphon-diameter.svg` | `header/siphon-diameter.svg` |
| caddy-siphon | /caddy | `repo/caddy-siphon.svg` | `header/caddy-siphon.svg` |

The project itself, the org page and anything that is not one repo use the plain `wordmark/` lockup.

To put a header at the top of a README that follows the reader's theme:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/siphon-project/brand/main/header/siphon-sip-reversed.png">
  <img src="https://raw.githubusercontent.com/siphon-project/brand/main/header/siphon-sip.png" alt="SIPhon /sip">
</picture>
```

## Colours

| Token | Value | Use |
| --- | --- | --- |
| `--siphon-ink` | `#11161C` | the arc, wordmark, dark grounds |
| `--siphon-accent` | `#E8541E` | the intake line and the drop. The family accent. |
| `--siphon-white` | `#FFFFFF` | the arc on dark grounds |
| `--siphon-ground` | `#F3F4F6` | light grey page ground |
| `--siphon-muted` | `#4B5563` | repo suffix, secondary text |
| `--siphon-muted-on-dark` | `#9CA3AF` | the repo suffix on an ink ground (not in the original design, added for contrast) |

## Using the mark

Clear space: keep the diameter of the drop free on every side. The drop is 11/120 of the mark's box, so at 96 px that is about 9 px.

Minimum sizes, by the height of the mark box:

- 96 px and up: the full mark, `mark/siphon-mark*.svg`.
- 52 to 95 px: the heavier-stroke variant, `mark/small/siphon-mark-96*.svg`. The repo lockups use it.
- 40 px and below: the intake line drops out. Use `siphon-mark-48`, `-32` or `-16` from `mark/small/`, matched to the size you render at.

Don't:

- recolour the arc, or swap the orange for another colour
- put gradients, shadows or outlines on any part of it
- rotate, skew, stretch or mirror it
- redraw the text in another typeface, or change the SIP / hon weights
- place the ink version on a dark ground (use `-reversed`)
- crowd it, see clear space

## Type

The wordmark is "SIPhon" in Space Grotesk, "SIP" at 700 and "hon" at 400, letter-spacing -0.04em. Repo suffixes are JetBrains Mono Medium (500) in the muted colour.

Both fonts are SIL Open Font License 1.1. The files we use and their licences are in `fonts/`:

- `fonts/space-grotesk/`: Space Grotesk, from https://github.com/floriankarsten/space-grotesk
- `fonts/jetbrains-mono/`: JetBrains Mono, from https://github.com/JetBrains/JetBrainsMono

Each folder has its own `OFL.txt`. The lockups contain outlines only, not the fonts.

## Rebuilding

`python3 scripts/build.py` rewrites every generated file. It needs python3 with pycairo and PyGObject (Pango), `rsvg-convert` and ImageMagick. It only reads the fonts in `fonts/`.

## Licence

The code-ish files here (`scripts/`, `tokens/`, the SVG sources) are MIT, see `LICENSE`. The fonts keep their own OFL licences.

The SIPhon name, marks and lockups are the project's trademarks. Use them to refer to SIPhon projects. Don't use them to suggest your own project is one, or that it is endorsed by the project.
