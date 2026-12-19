"""Smooth app icon: orange pretzel with a light pose-estimation skeleton on a teal gradient.
Drawn antialiased with cairo at 1024 px, then scaled to the sizes the manifest declares."""
import io, sys
import cairocffi as cairo
from PIL import Image, ImageFilter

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
# Keypoints on the rope (feet, crossing, lobes, sides, bottom) and skeleton edges
KP = {"lf": (34, 75), "rf": (66, 75), "x": (50, 53.5), "tl": (26, 24.5), "tr": (74, 24.5),
      "l": (14.3, 47), "r": (85.7, 47)}
EDGES = [("lf", "x"), ("x", "tr"), ("x", "tl"), ("tl", "l"), ("tr", "r"), ("l", "lf"), ("r", "rf"), ("lf", "rf")]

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

def render_bg(rounded):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); cr = cairo.Context(surf)
    cr.set_antialias(cairo.ANTIALIAS_BEST)
    if rounded:   # rounded square for the "any" icons; full bleed where the OS applies its own mask
        r = S * 0.225; cr.new_sub_path()
        cr.arc(S - r, r, r, -1.5708, 0); cr.arc(S - r, S - r, r, 0, 1.5708)
        cr.arc(r, S - r, r, 1.5708, 3.1416); cr.arc(r, r, r, 3.1416, 4.7124); cr.close_path()
    else: cr.rectangle(0, 0, S, S)
    g = cairo.LinearGradient(0, 0, 0, S)
    g.add_color_stop_rgba(0, *hexc("#2fd1bd")); g.add_color_stop_rgba(1, *hexc("#0b8f84"))
    cr.set_source(g); cr.fill_preserve()
    hl = cairo.RadialGradient(S * 0.3, S * 0.15, 0, S * 0.3, S * 0.15, S * 0.75)
    hl.add_color_stop_rgba(0, 1, 1, 1, 0.16); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(hl); cr.fill()
    return to_pil(surf)

def render(art_scale=0.80, rounded=True):
    """art_scale: share of the canvas the 100-unit art box covers (smaller for maskable)."""
    scale = S * art_scale / 100
    box = ((S - 100 * scale) / 2, (S - 100 * scale) / 2 + 2 * scale)
    width = 12.5 * scale
    def ctx():
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); cr = cairo.Context(surf)
        cr.set_antialias(cairo.ANTIALIAS_BEST); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        return surf, cr
    # shadow layer (blurred at quarter size)
    sh, sc = ctx()
    rope_path(sc, (box[0], box[1] + 2.4 * scale), scale)
    sc.set_source_rgba(0.02, 0.18, 0.16, 0.5); sc.set_line_width(width); sc.stroke()
    shadow = to_pil(sh).resize((S // 4, S // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)).resize((S, S), Image.LANCZOS)
    # art layer: pretzel (rim, golden body, highlight) + skeleton
    surf, cr = ctx()
    rope_path(cr, box, scale); cr.set_source_rgba(*hexc("#c96a12")); cr.set_line_width(width + 2.2 * scale); cr.stroke()
    body = cairo.LinearGradient(0, box[1], 0, box[1] + 100 * scale)
    body.add_color_stop_rgba(0, *hexc("#ffc062")); body.add_color_stop_rgba(1, *hexc("#f08a1c"))
    rope_path(cr, box, scale); cr.set_source(body); cr.set_line_width(width); cr.stroke()
    rope_path(cr, (box[0] - 0.6 * scale, box[1] - 1.6 * scale), scale)
    cr.set_source_rgba(1, 0.95, 0.85, 0.35); cr.set_line_width(width * 0.28); cr.stroke()
    P = lambda k: (box[0] + KP[k][0] * scale, box[1] + KP[k][1] * scale)
    cr.set_source_rgba(*hexc("#1f1a56", 0.92)); cr.set_line_width(2.6 * scale)
    for a, b in EDGES:
        cr.move_to(*P(a)); cr.line_to(*P(b)); cr.stroke()
    for k in KP:
        x, y = P(k); rr = (4.3 if k in ("x", "lf", "rf") else 3.6) * scale
        cr.arc(x, y, rr + 1.1 * scale, 0, 6.2832); cr.set_source_rgba(*hexc("#1f1a56")); cr.fill()
        cr.arc(x, y, rr, 0, 6.2832); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
    bg = render_bg(rounded)
    out = Image.alpha_composite(bg, Image.composite(shadow, Image.new("RGBA", (S, S)), bg.split()[3]))
    return Image.alpha_composite(out, to_pil(surf))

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
