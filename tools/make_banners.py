"""Build the README banners: assets/readme/banner-light.png and banner-dark.png.

Run from anywhere:  python tools/make_banners.py
Needs Pillow. The weight grid uses a fixed seed, so every run gives identical files.
Type: Schibsted Grotesk if installed, otherwise Inter.
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "readme"

W, H = 1280, 320
S = 2  # draw at twice the size, then scale down for smooth edges
SEED = 20261210

# Brand colours
PAPER = "#f2f4f6"
INK = "#18233a"
SLATE = "#4c5a70"
NEG = "#2d63b8"  # weight-negative blue
POS = "#e0782a"  # weight-positive orange
PASS = "#2f7d57"  # gate passed
DARK_TEXT = "#e6ebf2"
DARK_SLATE = "#a9b4c4"
CELL_NEUTRAL = "#e3e7ec"  # zero weight; same in both banners

TAGLINE = ["Change what a neural network does.", "Prove nothing else broke."]

ROWS, COLS = 10, 24
BLOCK_ROW, BLOCK_COL, BLOCK_ROWS, BLOCK_COLS = 4, 8, 3, 8

FONT_DIRS = [
    Path("/usr/share/fonts"),
    Path("/usr/local/share/fonts"),
    Path.home() / ".fonts",
    Path.home() / ".local/share/fonts",
    Path("C:/Windows/Fonts"),
    Path.home() / "AppData/Local/Microsoft/Windows/Fonts",
    Path("/Library/Fonts"),
    Path.home() / "Library/Fonts",
]


def find_font(weight):
    """Return a font path: Schibsted Grotesk first, then Inter."""
    candidates = {
        "bold": ["SchibstedGrotesk-Bold", "SchibstedGrotesk[wght]", "Inter-Bold"],
        "semibold": ["SchibstedGrotesk-SemiBold", "SchibstedGrotesk[wght]", "Inter-SemiBold"],
        "medium": ["SchibstedGrotesk-Medium", "SchibstedGrotesk[wght]", "Inter-Medium"],
    }[weight]
    for stem in candidates:
        for d in FONT_DIRS:
            if not d.exists():
                continue
            for ext in (".ttf", ".otf"):
                hits = sorted(d.rglob(stem + ext))
                if hits:
                    return str(hits[0])
    raise SystemExit("Install Schibsted Grotesk or Inter to build the banners.")


def font(weight, size):
    path = find_font(weight)
    f = ImageFont.truetype(path, size * S)
    if "[wght]" in path:  # variable font: pick the weight axis value
        f.set_variation_by_axes([{"bold": 700, "semibold": 600, "medium": 500}[weight]])
    return f


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    a, b = hex_rgb(a), hex_rgb(b)
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def cell_colour(v):
    """v in [-1, 1]: blue for negative, orange for positive."""
    return mix(CELL_NEUTRAL, NEG if v < 0 else POS, min(abs(v), 1.0) ** 0.8)


def weight_grid():
    rng = random.Random(SEED)
    grid = [[max(-1.0, min(1.0, rng.gauss(0, 0.45))) for _ in range(COLS)] for _ in range(ROWS)]
    # The edited block: pushed clearly positive, strongest in the middle row
    for r in range(BLOCK_ROW, BLOCK_ROW + BLOCK_ROWS):
        for c in range(BLOCK_COL, BLOCK_COL + BLOCK_COLS):
            boost = 0.85 if r == BLOCK_ROW + 1 else 0.6
            grid[r][c] = min(1.0, boost + rng.uniform(-0.1, 0.12))
    return grid


def draw_logo(d, x, y, size, ink, faded):
    """The 3 by 3 logo from favicon.svg (32-unit viewBox)."""
    u = size / 32
    fills = [
        [ink, faded, ink],
        [faded, POS, faded],
        [NEG, ink, faded],
    ]
    for r in range(3):
        for c in range(3):
            x0, y0 = x + (2 + 10 * c) * u, y + (2 + 10 * r) * u
            d.rounded_rectangle([x0, y0, x0 + 8 * u, y0 + 8 * u], radius=1.5 * u, fill=fills[r][c])


def banner(dark):
    bg = INK if dark else PAPER
    text = DARK_TEXT if dark else INK
    sub = DARK_SLATE if dark else SLATE
    faded = mix(bg, text, 0.35)  # the logo's 35% opacity squares

    img = Image.new("RGB", (W * S, H * S), bg)
    d = ImageDraw.Draw(img)

    # Left: logo, name, tagline
    lx, ly, lsize = 64, 72, 64
    draw_logo(d, lx * S, ly * S, lsize * S, text, faded)
    name_font = font("bold", 40)
    d.text(((lx + lsize + 22) * S, (ly + lsize / 2) * S), "WSP Studio", font=name_font, fill=text, anchor="lm")

    tag_font = font("semibold", 27)
    ty = ly + lsize + 44
    for i, line in enumerate(TAGLINE):
        d.text(((lx + 2) * S, (ty + i * 38) * S), line, font=tag_font, fill=text if i == 0 else sub, anchor="la")

    # Right: the weight grid
    pitch, gap = 21, 2
    gw, gh = COLS * pitch - gap, ROWS * pitch - gap
    gx, gy = W - 64 - gw, 40
    grid = weight_grid()
    for r in range(ROWS):
        for c in range(COLS):
            x0, y0 = (gx + c * pitch) * S, (gy + r * pitch) * S
            d.rounded_rectangle(
                [x0, y0, x0 + (pitch - gap) * S, y0 + (pitch - gap) * S],
                radius=2 * S,
                fill=cell_colour(grid[r][c]),
            )

    # Outline around the edited block
    pad = 4
    bx0 = gx + BLOCK_COL * pitch - pad
    by0 = gy + BLOCK_ROW * pitch - pad
    bx1 = gx + (BLOCK_COL + BLOCK_COLS) * pitch - gap + pad
    by1 = gy + (BLOCK_ROW + BLOCK_ROWS) * pitch - gap + pad
    d.rounded_rectangle([bx0 * S, by0 * S, bx1 * S, by1 * S], radius=3 * S, outline=text, width=3 * S)

    # "Gate passed" label under the grid
    label_font = font("semibold", 17)
    label = "Gate passed"
    tw = d.textlength(label, font=label_font) / S
    px, py, ph = gx, gy + gh + 18, 34
    pw = tw + 32
    d.rounded_rectangle(
        [px * S, py * S, (px + pw) * S, (py + ph) * S],
        radius=7 * S,
        fill=mix(bg, PASS, 0.12 if not dark else 0.25),
        outline=PASS if not dark else mix(PASS, DARK_TEXT, 0.25),
        width=2 * S,
    )
    d.text(
        ((px + pw / 2) * S, (py + ph / 2) * S),
        label,
        font=label_font,
        fill=PASS if not dark else mix(PASS, DARK_TEXT, 0.45),
        anchor="mm",
    )

    return img.resize((W, H), Image.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, dark in (("banner-light.png", False), ("banner-dark.png", True)):
        path = OUT / name
        banner(dark).save(path)
        kb = path.stat().st_size / 1024
        print(f"{path.relative_to(ROOT)}: {W}x{H}, {kb:.0f} KB")
        if kb >= 250:
            raise SystemExit(f"{name} is {kb:.0f} KB; it must stay under 250 KB.")


if __name__ == "__main__":
    main()
