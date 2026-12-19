"""Minimal flat app icon: orange pretzel with an asymmetric pose-estimation layer on teal.
Drawn antialiased with cairo at 1024 px, then scaled to the sizes the manifest declares."""
import io, sys
import cairocffi as cairo
from PIL import Image

S = 1024
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# Pretzel rope in a 100x100 box (one continuous path, ends resting on the bottom loop)
ROPE = [
    ("M", (34, 75)),
    ("C", (40, 60), (58, 46), (61, 32)),
    ("C", (64, 18), (88, 20), (86, 44)),
    ("C", (85, 63), (70, 79), (50, 80)),
    ("C", (30, 79), (15, 63), (14, 44)),
    ("C", (12, 20), (36, 18), (39, 32)),
    ("C", (42, 46), (60, 60), (66, 75)),
]
# Asymmetric pose-estimation layer: uneven points (radius varies), not mirrored
KP = {"a": (21, 31, 4.6), "b": (63, 23.5, 3.6), "c": (52, 50, 3.9), "d": (85.5, 49, 3.0),
      "e": (15.5, 57, 3.1), "f": (37, 74, 4.4), "g": (64, 77, 3.4)}
EDGES = [("a", "b"), ("a", "c"), ("b", "d"), ("a", "e"), ("e", "f"), ("c", "f"), ("c", "g"), ("f", "g"), ("d", "g")]
TEAL, ORANGE, NAVY = "#12a596", "#f7941d", "#1d1a54"

def hexc(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def rope_path(cr, box, scale):
    ox, oy = box
    P = lambda p: (ox + p[0] * scale, oy + p[1] * scale)
    for cmd, *pts in ROPE:
        if cmd == "M": cr.move_to(*P(pts[0]))
        else: cr.curve_to(*P(pts[0]), *P(pts[1]), *P(pts[2]))

def to_pil(surf):
    return Image.frombuffer("RGBA", (S, S), bytes(surf.get_data()), "raw", "BGRA", 0, 1).copy()

def shape(cr, rounded):
    if rounded:   # rounded square for the "any" icons; full bleed where the OS applies its own mask
        r = S * 0.225; cr.new_sub_path()
        cr.arc(S - r, r, r, -1.5708, 0); cr.arc(S - r, S - r, r, 0, 1.5708)
        cr.arc(r, S - r, r, 1.5708, 3.1416); cr.arc(r, r, r, 3.1416, 4.7124); cr.close_path()
    else: cr.rectangle(0, 0, S, S)

def render(art_scale=0.80, rounded=True):
    """Flat: one teal, one orange, navy lines, white points. art_scale = share of canvas for the art."""
    scale = S * art_scale / 100
    box = ((S - 100 * scale) / 2, (S - 100 * scale) / 2 + 2 * scale)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); cr = cairo.Context(surf)
    cr.set_antialias(cairo.ANTIALIAS_BEST); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    shape(cr, rounded); cr.set_source_rgba(*hexc(TEAL)); cr.fill()
    rope_path(cr, box, scale); cr.set_source_rgba(*hexc(ORANGE)); cr.set_line_width(11.5 * scale); cr.stroke()
    P = lambda k: (box[0] + KP[k][0] * scale, box[1] + KP[k][1] * scale)
    cr.set_source_rgba(*hexc(NAVY)); cr.set_line_width(2.8 * scale)
    for a, b in EDGES:
        cr.move_to(*P(a)); cr.line_to(*P(b)); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 1)
    for k, (x, y, r) in KP.items():
        cr.arc(*P(k), r * scale, 0, 6.2832); cr.fill()
    return to_pil(surf)

def save(img, size, path):
    img.resize((size, size), Image.LANCZOS).save(path)

if __name__ == "__main__":
    rounded = render(0.80, rounded=True)
    full = render(0.80, rounded=False)
    mask = render(0.64, rounded=False)       # maskable: keep the art inside the central safe zone
    save(rounded, 512, f"{OUT}/icon-512.png")
    save(rounded, 192, f"{OUT}/icon-192.png")
    save(mask, 512, f"{OUT}/icon-maskable-512.png")
    save(full, 180, f"{OUT}/apple-touch-icon.png")
    rounded.save(f"{OUT}/preview-1024.png")
    print("done")
