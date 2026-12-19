"""Minimal flat app icon: a pretzel in the app's three article/case colours on the app background.
Drawn antialiased with cairo at 1024 px, then scaled to the sizes the manifest declares.
Usage: python tools/make_icon.py [output_dir]   (needs cairocffi + Pillow)"""
import sys
import cairocffi as cairo
from PIL import Image

S = 1024
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BG = "#17123a"                                   # very dark blue-violet
COLS = ["#f0a64a", "#c58bd8", "#64b5f6"]         # der/Nom amber · die/Akk plum · das/Dat blue
ROPE_W = 14.5                                       # rope thickness in units of the 100x100 art box

# The rope as three sections (one per colour), in a 100x100 box; ends rest on the bottom loop.
SECTIONS = [
    [((34, 75),), ((40, 60), (58, 46), (61, 32)), ((64, 18), (88, 20), (86, 44))],   # left foot → crossing → top-right lobe
    [((86, 44),), ((85, 63), (70, 79), (50, 80)), ((30, 79), (15, 63), (14, 44))],   # right side → bottom → left side
    [((14, 44),), ((12, 20), (36, 18), (39, 32)), ((42, 46), (60, 60), (66, 75))],   # top-left lobe → crossing → right foot
]

CONVEX_VIOLET = [(14, 44)]                        # add (86, 44) to do the same at the amber/violet joint

def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def render(art_scale=0.80, rounded=True, background=True):
    scale = S * art_scale / 100
    ox, oy = (S - 100 * scale) / 2, (S - 100 * scale) / 2 + (2 if background else -2.5) * scale   # no tile: centre the pretzel exactly
    P = lambda p: (ox + p[0] * scale, oy + p[1] * scale)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); cr = cairo.Context(surf)
    cr.set_antialias(cairo.ANTIALIAS_BEST)
    if rounded:   # rounded square for "any" icons; full bleed where the OS applies its own mask
        r = S * 0.225; cr.new_sub_path()
        cr.arc(S - r, r, r, -1.5708, 0); cr.arc(S - r, S - r, r, 0, 1.5708)
        cr.arc(r, S - r, r, 1.5708, 3.1416); cr.arc(r, r, r, 3.1416, 4.7124); cr.close_path()
    else:
        cr.rectangle(0, 0, S, S)
    if background: cr.set_source_rgb(*hexc(BG)); cr.fill()
    else: cr.new_path()                          # PC/desktop + browser tab: just the pretzel
    cr.set_line_width(ROPE_W * scale); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    # draw the bottom loop first so both ends rest on it; then amber, then blue (blue crosses over amber)
    for i in (1, 0, 2):
        col, sec = COLS[i], SECTIONS[i]
        cr.move_to(*P(sec[0][0]))
        for c in sec[1:]: cr.curve_to(*P(c[0]), *P(c[1]), *P(c[2]))
        cr.set_source_rgb(*hexc(col)); cr.stroke()
    # blue/violet joint: let the violet loop end bulge (convex) into the blue section
    for joint in CONVEX_VIOLET:
        x, y = P(joint); cr.arc(x, y, ROPE_W * scale / 2, 0, 6.2832); cr.set_source_rgb(*hexc(COLS[1])); cr.fill()
    return Image.frombuffer("RGBA", (S, S), bytes(surf.get_data()), "raw", "BGRA", 0, 1).copy()

def save(img, size, path):
    img.resize((size, size), Image.LANCZOS).save(path)

if __name__ == "__main__":
    plain, full, mask = render(0.92, background=False), render(0.80, False), render(0.64, False)
    save(plain, 512, f"{OUT}/icon-512.png")            # "any" icons (desktop app, browser tab): transparent
    save(plain, 192, f"{OUT}/icon-192.png")
    save(mask, 512, f"{OUT}/icon-maskable-512.png")   # art inside the central safe zone
    save(full, 180, f"{OUT}/apple-touch-icon.png")
    print("done")
