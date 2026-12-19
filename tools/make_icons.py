"""Logos and app icons for Auf Deutsch, bitte.

Two logos, each with and without the dark tile, as SVG + PNG in logos/:
  - pose:    pose-estimation pretzel (keypoints + orange links)
  - pretzel: plain pretzel rope in the three article/case colours
App icons (repo root), drawn from the logo chosen in APP_ICON:
  - icon-192.png / icon-512.png   "any" icons (desktop app, browser tab): transparent, no tile
  - icon-maskable-512.png         Android: full-bleed tile, art inside the safe zone
  - apple-touch-icon.png          iOS: full-bleed tile
Usage: python tools/make_icons.py [repo_root]      (needs cairocffi + Pillow)"""
import os, sys
import cairocffi as cairo
from PIL import Image

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
APP_ICON = "pretzel"                            # which logo is the app icon: "pretzel" or "pose"
S = 1024
BG = "#17123a"                                  # very dark blue-violet tile
ORANGE, RING = "#e8892b", "#17123a"
COLS = ["#f0a64a", "#c58bd8", "#64b5f6"]        # der/Nom amber · die/Akk plum · das/Dat blue

# ---- pose logo (measured from Asset-1.png): joints (x, y, r) and links (a, b, width) in a 100x100 box
K = {"X": (46.7, 45.9, 4.75), "tr": (69.9, 31.0, 3.94), "rs": (87.6, 52.3, 3.35), "br": (70.9, 73.9, 2.95),
     "b": (52.9, 79.5, 2.54), "bl": (24.0, 70.0, 3.85), "lo": (10.9, 50.9, 2.64), "tl": (25.6, 28.9, 4.27)}
LINKS = [("bl", "X", 6.26), ("X", "tr", 9.39), ("tr", "rs", 9.39), ("rs", "br", 8.45), ("br", "b", 8.45),
         ("b", "bl", 8.45), ("bl", "lo", 8.89), ("lo", "tl", 8.51), ("tl", "X", 10.0), ("X", "br", 4.7)]

# ---- pretzel logo: rope in three sections (amber, plum, blue)
SECTIONS = [
    [(34, 75), ((40, 60), (58, 46), (61, 32)), ((64, 18), (88, 20), (86, 44))],
    [(86, 44), ((85, 63), (70, 79), (50, 80)), ((30, 79), (15, 63), (14, 44))],
    [(14, 44), ((12, 20), (36, 18), (39, 32)), ((42, 46), (60, 60), (66, 75))],
]
ROPE_W = 14.5

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def tile_path(cr, size, rounded):
    if rounded:
        r = size * 0.225; cr.new_sub_path()
        cr.arc(size - r, r, r, -1.5708, 0); cr.arc(size - r, size - r, r, 0, 1.5708)
        cr.arc(r, size - r, r, 1.5708, 3.1416); cr.arc(r, r, r, 3.1416, 4.7124); cr.close_path()
    else:
        cr.rectangle(0, 0, size, size)

def place(size, art, dy):
    sc = size * art / 100
    return sc, (size - 100 * sc) / 2, (size - 100 * sc) / 2 + dy * sc

def draw_pose(cr, size, art, tile, dy=-1.0):
    if tile: tile_path(cr, size, tile == "rounded"); cr.set_source_rgb(*rgb(BG)); cr.fill()
    sc, ox, oy = place(size, art, dy)
    P = lambda k: (ox + K[k][0] * sc, oy + K[k][1] * sc)
    cr.set_line_cap(cairo.LINE_CAP_BUTT); cr.set_source_rgb(*rgb(ORANGE))
    for a, b, w in LINKS:
        cr.set_line_width(w * sc); cr.move_to(*P(a)); cr.line_to(*P(b)); cr.stroke()
    for k, (x, y, r) in K.items():
        cr.arc(*P(k), (r + 3.0) * sc, 0, 6.2832); cr.set_source_rgb(*rgb(RING)); cr.fill()
        cr.arc(*P(k), (r + 2.0) * sc, 0, 6.2832); cr.set_source_rgb(1, 1, 1); cr.fill()

def draw_pretzel(cr, size, art, tile, dy=2.0):
    if tile: tile_path(cr, size, tile == "rounded"); cr.set_source_rgb(*rgb(BG)); cr.fill()
    sc, ox, oy = place(size, art, dy)
    P = lambda p: (ox + p[0] * sc, oy + p[1] * sc)
    cr.set_line_width(ROPE_W * sc); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for i in (1, 0, 2):                          # loop first: both ends rest on it; blue crosses over amber
        sec = SECTIONS[i]; cr.move_to(*P(sec[0]))
        for c in sec[1:]: cr.curve_to(*P(c[0]), *P(c[1]), *P(c[2]))
        cr.set_source_rgb(*rgb(COLS[i])); cr.stroke()
    x, y = P((14, 44)); cr.arc(x, y, ROPE_W * sc / 2, 0, 6.2832); cr.set_source_rgb(*rgb(COLS[1])); cr.fill()  # violet convex into blue

def render(fn, size, **kw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size); c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_BEST); fn(c, size, **kw)
    return Image.frombuffer("RGBA", (size, size), bytes(s.get_data()), "raw", "BGRA", 0, 1).copy()

def svg(fn, path, **kw):
    s = cairo.SVGSurface(path, S, S); c = cairo.Context(s); fn(c, S, **kw); s.finish()

def pose_svg(path, tile):
    """Hand-written, easy-to-edit SVG of the pose logo."""
    art = 0.78 if tile else 0.92
    sc, ox, oy = place(S, art, -1.0 if tile else -2.0)
    P = lambda k: (round(ox + K[k][0] * sc, 1), round(oy + K[k][1] * sc, 1))
    r = S * 0.225
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">',
           '  <title>Auf Deutsch, bitte – pose-estimation pretzel</title>']
    if tile: out.append(f'  <rect id="tile" width="{S}" height="{S}" rx="{r:.1f}" fill="{BG}"/>')
    out.append(f'  <g id="links" stroke="{ORANGE}" fill="none">')
    out += [f'    <line x1="{P(a)[0]}" y1="{P(a)[1]}" x2="{P(b)[0]}" y2="{P(b)[1]}" stroke-width="{w * sc:.1f}"/>' for a, b, w in LINKS]
    out.append('  </g>')
    out.append(f'  <g id="rings" fill="{RING}">')
    out += [f'    <circle cx="{P(k)[0]}" cy="{P(k)[1]}" r="{(v[2] + 3.0) * sc:.1f}"/>' for k, v in K.items()]
    out.append('  </g>\n  <g id="dots" fill="#ffffff">')
    out += [f'    <circle cx="{P(k)[0]}" cy="{P(k)[1]}" r="{(v[2] + 2.0) * sc:.1f}"/>' for k, v in K.items()]
    out.append('  </g>\n</svg>\n')
    open(path, "w").write("\n".join(out))

if __name__ == "__main__":
    L = os.path.join(ROOT, "logos"); os.makedirs(L, exist_ok=True)
    # logos
    pose_svg(f"{L}/pose-pretzel.svg", tile=False)
    pose_svg(f"{L}/pose-pretzel-tile.svg", tile=True)
    render(draw_pose, S, art=0.92, tile=None, dy=-2.0).save(f"{L}/pose-pretzel.png")
    render(draw_pose, S, art=0.78, tile="rounded").save(f"{L}/pose-pretzel-tile.png")
    svg(draw_pretzel, f"{L}/color-pretzel.svg", art=0.92, tile=None, dy=-2.5)
    svg(draw_pretzel, f"{L}/color-pretzel-tile.svg", art=0.80, tile="rounded")
    render(draw_pretzel, S, art=0.92, tile=None, dy=-2.5).save(f"{L}/color-pretzel.png")
    render(draw_pretzel, S, art=0.80, tile="rounded").save(f"{L}/color-pretzel-tile.png")
    # app icons from the chosen logo
    if APP_ICON == "pose":
        any_icon = render(draw_pose, S, art=0.92, tile=None, dy=-2.0)
        mask = render(draw_pose, S, art=0.66, tile="full"); apple = render(draw_pose, S, art=0.78, tile="full")
    else:
        any_icon = render(draw_pretzel, S, art=0.92, tile=None, dy=-2.5)
        mask = render(draw_pretzel, S, art=0.64, tile="full"); apple = render(draw_pretzel, S, art=0.80, tile="full")
    any_icon.resize((512, 512), Image.LANCZOS).save(f"{ROOT}/icon-512.png")
    any_icon.resize((192, 192), Image.LANCZOS).save(f"{ROOT}/icon-192.png")
    mask.resize((512, 512), Image.LANCZOS).save(f"{ROOT}/icon-maskable-512.png")
    apple.resize((180, 180), Image.LANCZOS).save(f"{ROOT}/apple-touch-icon.png")
    print("done")
