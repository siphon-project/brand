#!/usr/bin/env python3
"""Regenerate every file in the kit from the geometry below.

Needs python3 with pycairo and PyGObject (Pango), rsvg-convert and ImageMagick.
Text is turned into outlines with Pango/cairo using only the fonts in fonts/,
so the SVGs carry no <text> and render without the fonts installed.

    python3 scripts/build.py
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Point fontconfig at the bundled fonts only, before Pango is loaded.
_scratch = tempfile.mkdtemp(prefix="siphon-brand-")
_conf = Path(_scratch) / "fonts.conf"
_conf.write_text(
    '<?xml version="1.0"?><fontconfig>'
    f"<dir>{ROOT / 'fonts'}</dir><cachedir>{_scratch}/cache</cachedir>"
    "</fontconfig>"
)
os.environ["FONTCONFIG_FILE"] = str(_conf)

import cairo  # noqa: E402
import gi  # noqa: E402

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo  # noqa: E402

INK = "#11161C"
ACCENT = "#E8541E"
WHITE = "#FFFFFF"
GROUND = "#F3F4F6"
MUTED = "#4B5563"
MUTED_ON_DARK = "#9CA3AF"

REPOS = [
    ("siphon-sip", "/sip"),
    ("siphon-rtp", "/rtp"),
    ("siphon-pbx", "/pbx"),
    ("siphon-sbc", "/sbc"),
    ("siphon-sigtran", "/sigtran"),
    ("siphon-http", "/http"),
    ("siphon-smpp", "/smpp"),
    ("pipecat-siphon", "/pipecat"),
    ("siphon-diameter", "/diameter"),
    ("caddy-siphon", "/caddy"),
]

# Mark variants: (intake line stroke or None, arc stroke, drop cy, drop r)
VARIANTS = {
    "primary": (5, 14, 111, 5.5),
    "heavy": (6, 15, 111, 6.5),
    "s48": (None, 18, 112, 9),
    "s32": (None, 20, 112, 10),
    "s16": (None, 22, 112, 11),
}

THEMES = {
    # arc, line and drop, ground, wordmark, suffix
    "light": dict(arc=INK, accent=ACCENT, ground=WHITE, word=INK, suffix=MUTED),
    "reversed": dict(arc=WHITE, accent=ACCENT, ground=INK, word=WHITE, suffix=MUTED_ON_DARK),
    "on-accent": dict(arc=INK, accent=WHITE, ground=ACCENT, word=INK, suffix=INK),
}

fontmap = PangoCairo.FontMap.get_default()
fontmap.set_resolution(72)  # 1 pt == 1 user unit
_surface = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
_ctx = cairo.Context(_surface)


def n(value):
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def outline(text, family, weight, size, spacing_em, x, box_top, line_box, toy_family=None):
    """Return (path data, advance, ink right, baseline) for one run.

    Pango lays the run out (kerning and letter-spacing, unrounded positions);
    cairo turns each glyph into an outline at the position Pango gave it. The
    run sits in a CSS style line box of height `line_box` whose top is
    `box_top`, so the baseline lands where a browser would put it.
    """
    context = fontmap.create_context()
    context.set_round_glyph_positions(False)
    layout = Pango.Layout.new(context)
    description = Pango.FontDescription()
    description.set_family(family)
    description.set_weight(weight)
    description.set_size(int(round(size * Pango.SCALE)))
    layout.set_font_description(description)
    attributes = Pango.AttrList()
    attributes.insert(Pango.attr_letter_spacing_new(int(round(spacing_em * size * Pango.SCALE))))
    layout.set_attributes(attributes)
    layout.set_text(text, -1)
    used = context.load_font(description).describe().get_family()
    if used != family:
        sys.exit(f"font fallback: wanted {family}, got {used}")
    ink, logical = layout.get_extents()
    height = logical.height / Pango.SCALE
    ascent = layout.get_baseline() / Pango.SCALE
    baseline = box_top + (line_box - height) / 2 + ascent
    _ctx.set_font_face(
        cairo.ToyFontFace(
            toy_family or family,
            cairo.FONT_SLANT_NORMAL,
            cairo.FONT_WEIGHT_BOLD if weight >= Pango.Weight.BOLD else cairo.FONT_WEIGHT_NORMAL,
        )
    )
    options = cairo.FontOptions()
    options.set_hint_style(cairo.HINT_STYLE_NONE)
    options.set_hint_metrics(cairo.HINT_METRICS_OFF)
    options.set_antialias(cairo.ANTIALIAS_GRAY)
    _ctx.set_font_options(options)
    _ctx.set_font_size(size)
    _ctx.new_path()
    for index, character in enumerate(text):
        if ord(character) > 127:
            sys.exit("outline() handles ASCII only")
        glyph_x = x + layout.index_to_pos(index).x / Pango.SCALE
        _ctx.move_to(glyph_x, baseline)
        _ctx.text_path(character)
    _, _, extent_right, _ = _ctx.path_extents()
    parts = []
    segments = list(_ctx.copy_path())
    while segments and segments[-1][0] == cairo.PATH_MOVE_TO:
        segments.pop()  # text_path leaves a dangling move_to
    for kind, points in segments:
        if kind == cairo.PATH_MOVE_TO:
            parts.append("M" + " ".join(n(v) for v in points))
        elif kind == cairo.PATH_LINE_TO:
            parts.append("L" + " ".join(n(v) for v in points))
        elif kind == cairo.PATH_CURVE_TO:
            parts.append("C" + " ".join(n(v) for v in points))
        elif kind == cairo.PATH_CLOSE_PATH:
            parts.append("Z")
    _ctx.new_path()
    advance = logical.width / Pango.SCALE
    ink_right = extent_right
    return "".join(parts), advance, ink_right, baseline


def mark(x, y, size, variant, theme, with_line=True):
    line, arc, drop_cy, drop_r = VARIANTS[variant]
    colours = THEMES[theme]
    inner = ""
    if line is not None and with_line:
        inner += (
            f'<line x1="10" y1="70" x2="52" y2="70" stroke="{colours["accent"]}" '
            f'stroke-width="{line}" stroke-linecap="round"/>'
        )
    inner += (
        f'<path d="M32 84V46A24 24 0 0 1 80 46V94" fill="none" stroke="{colours["arc"]}" '
        f'stroke-width="{arc}" stroke-linecap="round"/>'
        f'<circle cx="80" cy="{drop_cy}" r="{drop_r}" fill="{colours["accent"]}"/>'
    )
    if x == 0 and y == 0 and size == 120:
        return inner
    return f'<g transform="translate({n(x)} {n(y)}) scale({n(size / 120)})">{inner}</g>'


def svg(width, height, body, title, view=None, ground=None):
    x, y, w, h = view or (0, 0, width, height)
    background = ""
    if ground:
        background = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{ground}"/>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{n(x)} {n(y)} {n(w)} {n(h)}" '
        f'width="{n(width)}" height="{n(height)}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{background}{body}</svg>\n"
    )


def write(path, content):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)


def render(source, target, width, height=None):
    command = ["rsvg-convert", "-w", str(width)]
    if height:
        command += ["-h", str(height)]
    command += ["-o", str(ROOT / target), str(ROOT / source)]
    subprocess.run(command, check=True)


def lockup(T, theme, suffix=None, variant="primary"):
    """Mark plus wordmark (plus optional mono suffix).

    Proportions come from the canvas: the wordmark lockup is a mark of 4/3 of
    the type size with a 36/132 gap; the repo lockup is 52/32 with a 12/32 gap,
    a suffix at 22/32 and a 2/32 gap, sitting on the wordmark baseline.
    Returns (body, bounds) with bounds = (left, top, right, bottom) of the mark
    box and the type ink.
    """
    colours = THEMES[theme]
    if suffix is None:
        box, gap, suffix_gap = T * 4 / 3, T * 36 / 132, 0
    else:
        box, gap, suffix_gap = T * 52 / 32, T * 12 / 32, T * 2 / 32
    body = mark(0, 0, box, variant, theme)
    x = box + gap
    top = box / 2 - T / 2
    bold, bold_advance, _, baseline = outline(
        "SIP", "Space Grotesk", Pango.Weight.BOLD, T, -0.04, x, top, T
    )
    light, light_advance, ink_right, _ = outline(
        "hon", "Space Grotesk", Pango.Weight.NORMAL, T, -0.04, x + bold_advance, top, T
    )
    body += f'<path d="{bold}{light}" fill="{colours["word"]}"/>'
    if suffix:
        size = T * 22 / 32
        sx = x + bold_advance + light_advance + suffix_gap
        # JetBrains Mono ships Medium (500) as its own static face.
        description_weight = Pango.Weight.MEDIUM
        path, _, ink_right, _ = outline_on_baseline(suffix, size, sx, baseline, description_weight)
        body += f'<path d="{path}" fill="{colours["suffix"]}"/>'
    # the mark box carries 7.5/120 of side margin; give the right edge the same
    return body, (0, 0, ink_right + box * 7.5 / 120, box)


def outline_on_baseline(text, size, x, baseline, weight):
    # Lay the run out once to learn its ascent, then place it on `baseline`.
    probe = outline(text, "JetBrains Mono", weight, size, 0, x, 0, size, "JetBrains Mono Medium")
    shift = baseline - probe[3]
    return outline(text, "JetBrains Mono", weight, size, 0, x, shift, size, "JetBrains Mono Medium")


def tile(size, radius, mark_size, variant, theme, with_line=True, ground=None):
    colours = THEMES[theme]
    offset = (size - mark_size) / 2
    body = mark(offset, offset, mark_size, variant, theme, with_line)
    rect = (
        f'<rect width="{n(size)}" height="{n(size)}" rx="{n(radius)}" fill="{ground or colours["ground"]}"/>'
    )
    return rect + body


def build():
    # ---- marks ----------------------------------------------------------
    names = {"light": "", "reversed": "-reversed", "on-accent": "-on-accent"}
    labels = {"light": "SIPhon mark", "reversed": "SIPhon mark, reversed", "on-accent": "SIPhon mark on accent"}
    for theme, suffix in names.items():
        write(f"mark/siphon-mark{suffix}.svg", svg(120, 120, mark(0, 0, 120, "primary", theme), labels[theme]))
    small = [("96", "heavy", True), ("48", "s48", False), ("32", "s32", False), ("16", "s16", False)]
    for size, variant, with_line in small:
        for theme in ("light", "reversed"):
            # the line-less drops reach below y=120, so those viewBoxes are taller
            height = 120 if with_line else 124
            write(
                f"mark/small/siphon-mark-{size}{names[theme]}.svg",
                svg(120, height, mark(0, 0, 120, variant, theme, with_line), f"SIPhon mark, {size} px variant"),
            )

    # ---- wordmark lockups ----------------------------------------------
    for theme, suffix in names.items():
        body, (left, top, right, bottom) = lockup(132, theme)
        write(
            f"wordmark/siphon-lockup{suffix}.svg",
            svg(right, bottom, body, labels[theme].replace("mark", "lockup")),
        )

    # ---- repo lockups ---------------------------------------------------
    for repo, suffix in REPOS:
        for theme in ("light", "reversed"):
            body, (left, top, right, bottom) = lockup(64, theme, suffix, "heavy")
            write(
                f"repo/{repo}{names[theme]}.svg",
                svg(right, bottom, body, f"SIPhon {suffix}"),
            )

    # ---- avatars --------------------------------------------------------
    # Full-bleed squares: GitHub applies its own rounding.
    for label, theme in (("", "reversed"), ("-alt", "on-accent")):
        colours = THEMES[theme]
        ground = INK if theme == "reversed" else ACCENT
        body = mark(48, 48, 184, "primary", theme)
        write(
            f"avatar/siphon-avatar{label}.svg",
            svg(280, 280, body, "SIPhon avatar", ground=ground),
        )
        for size in (512, 280):
            render(f"avatar/siphon-avatar{label}.svg", f"avatar/siphon-avatar{label}-{size}.png", size)

    # ---- favicons -------------------------------------------------------
    specs = {16: (3, 14, "s16"), 32: (6, 26, "s32"), 48: (8, 36, "s48")}
    write(
        "favicon/favicon.svg",
        svg(32, 32, tile(32, 6, 26, "s32", "reversed", False, INK), "SIPhon"),
    )
    work = Path(_scratch)
    for size, (radius, inner, variant) in specs.items():
        source = work / f"tile-{size}.svg"
        source.write_text(svg(size, size, tile(size, radius, inner, variant, "reversed", False, INK), "SIPhon"))
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", str(work / f"{size}.png"), str(source)], check=True)
    subprocess.run(
        ["convert", str(work / "16.png"), str(work / "32.png"), str(work / "48.png"), str(ROOT / "favicon/favicon.ico")],
        check=True,
    )
    # Touch and app icons are full-bleed (the OS applies the mask) and use the
    # avatar proportions: mark at 184/280 of the tile.
    write("favicon/icon.svg", svg(280, 280, mark(48, 48, 184, "primary", "reversed"), "SIPhon", ground=INK))
    for name, size in (("apple-touch-icon", 180), ("icon-192", 192), ("icon-512", 512)):
        render("favicon/icon.svg", f"favicon/{name}.png", size)

    # ---- README headers -------------------------------------------------
    for repo, suffix in REPOS:
        for theme in ("light", "reversed"):
            body, (left, top, right, bottom) = lockup(96, theme, suffix, "primary")
            scale = 96 / 96
            box = bottom
            # centre the mark's visible extent (x 7.5..., y 15..116.5 of 120)
            visible_left = 7.5 / 120 * box
            visible_centre_y = (15 + 116.5) / 2 / 120 * box
            width = right - box * 7.5 / 120 - visible_left
            ox = (1280 - width) / 2 - visible_left
            oy = 160 - visible_centre_y
            wrapped = f'<g transform="translate({n(ox)} {n(oy)})">{body}</g>'
            ground = THEMES[theme]["ground"]
            name = f"header/{repo}{names[theme]}"
            write(f"{name}.svg", svg(1280, 320, wrapped, f"SIPhon {suffix}", ground=ground))
            render(f"{name}.svg", f"{name}.png", 1280, 320)


if __name__ == "__main__":
    build()
