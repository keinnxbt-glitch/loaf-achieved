"""Loaf Achieved: a flour-dusted robot's first sourdough.

Draws one 1024x1024 picture with Pillow at 2x and downscales:
a tiny earnest kitchen robot, apron and face dusted white, one
glowing eye squinting with pride, hoisting a hilariously lopsided
sourdough loaf that sags off its board in a warm kitchen.
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
W = 1024 * S


def u(v):
    return v * S


def box(x0, y0, x1, y1):
    return [u(x0), u(y0), u(x1), u(y1)]


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, u(size))
    try:
        return ImageFont.load_default(size=u(size))
    except TypeError:
        return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    strip = Image.new("RGB", (1, size[1]))
    for y in range(size[1]):
        strip.putpixel((0, y), lerp(top, bottom, y / max(1, size[1] - 1)))
    return strip.resize(size)


def layer():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def paste_blur(base, lay, radius, alpha=255):
    if alpha < 255:
        a = lay.getchannel("A").point(lambda v: v * alpha // 255)
        lay.putalpha(a)
    bb = lay.getchannel("A").getbbox()
    if not bb:
        return
    m = u(radius) * 3
    bb = (max(0, bb[0] - m), max(0, bb[1] - m),
          min(W, bb[2] + m), min(W, bb[3] + m))
    base.alpha_composite(lay.crop(bb).filter(
        ImageFilter.GaussianBlur(u(radius))), (bb[0], bb[1]))


def blob(d, cx, cy, rx, ry, fill, wobble=0.12, seed=1):
    pts = []
    for i in range(48):
        t = i / 48 * 2 * math.pi
        r = 1 + wobble * math.sin(3 * t + seed) + 0.05 * math.sin(7 * t + seed * 2)
        pts.append((u(cx + rx * r * math.cos(t)), u(cy + ry * r * math.sin(t))))
    d.polygon(pts, fill=fill)


def heart(d, cx, cy, s, fill):
    pts = []
    for i in range(60):
        t = i / 60 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((u(cx + x * s / 16), u(cy - y * s / 16)))
    d.polygon(pts, fill=fill)


def arc_line(d, cx, cy, rx, ry, a0, a1, fill, width):
    pts = []
    for i in range(41):
        t = math.radians(a0 + (a1 - a0) * i / 40)
        pts.append((u(cx + rx * math.cos(t)), u(cy + ry * math.sin(t))))
    d.line(pts, fill=fill, width=u(width), joint="curve")
    for p in (pts[0], pts[-1]):
        r = u(width) / 2
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def main():
    img = vgrad((W, W), (255, 226, 178), (247, 183, 128)).convert("RGBA")
    d = ImageDraw.Draw(img)

    # --- warm kitchen: arched window, shelf, string lights ---
    glow = layer()
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(120, 40, 900, 760), fill=(255, 244, 200, 120))
    paste_blur(img, glow, 60)
    d = ImageDraw.Draw(img)
    # window left
    d.rounded_rectangle(box(56, 120, 268, 520), radius=u(100), fill=(255, 243, 205))
    d.rounded_rectangle(box(56, 120, 268, 520), radius=u(100), outline=(176, 106, 62), width=u(14))
    d.line([u(162), u(128), u(162), u(512)], fill=(176, 106, 62), width=u(10))
    d.line([u(64), u(320), u(260), u(320)], fill=(176, 106, 62), width=u(10))
    d.ellipse(box(96, 168, 176, 248), fill=(255, 205, 92))  # morning sun
    blob(d, 205, 255, 40, 15, (255, 255, 255, 150), 0.18, 3)
    blob(d, 118, 430, 44, 16, (255, 255, 255, 120), 0.18, 5)
    # shelf right with jars
    d.rounded_rectangle(box(756, 300, 976, 326), radius=u(10), fill=(166, 98, 55))
    for x, c, h in ((786, (214, 90, 70), 78), (852, (84, 150, 140), 96), (922, (240, 178, 80), 66)):
        d.rounded_rectangle(box(x - 26, 300 - h, x + 26, 300), radius=u(14), fill=c)
        d.rounded_rectangle(box(x - 30, 300 - h - 16, x + 30, 300 - h + 4), radius=u(8), fill=(120, 72, 42))
        d.ellipse(box(x - 14, 300 - h + 22, x + 14, 300 - 18), fill=(255, 246, 224, 200))
    # hanging pan
    d.line([u(880), u(356), u(880), u(404)], fill=(110, 70, 45), width=u(8))
    d.ellipse(box(818, 404, 942, 528), fill=(92, 96, 110))
    d.ellipse(box(840, 426, 920, 506), fill=(126, 132, 148))
    d.ellipse(box(858, 440, 898, 480), fill=(170, 176, 190, 160))
    # string lights
    pts = [(u(x), u(58 + 34 * math.sin(x / 1024 * math.pi * 3))) for x in range(0, 1025, 16)]
    d.line(pts, fill=(150, 92, 55), width=u(4))
    for i, x in enumerate(range(70, 1000, 92)):
        y = 58 + 34 * math.sin(x / 1024 * math.pi * 3)
        d.line([u(x), u(y), u(x), u(y + 22)], fill=(150, 92, 55), width=u(4))
        halo = layer()
        ImageDraw.Draw(halo).ellipse(box(x - 30, y + 8, x + 30, y + 68), fill=(255, 214, 110, 110))
        paste_blur(img, halo, 14)
        d = ImageDraw.Draw(img)
        d.ellipse(box(x - 13, y + 20, x + 13, y + 48), fill=(255, 196, 82))
        d.ellipse(box(x - 6, y + 26, x + 4, y + 38), fill=(255, 240, 190))

    # --- counter ---
    d.rectangle(box(0, 856, 1024, 1024), fill=(196, 124, 72))
    d.rectangle(box(0, 856, 1024, 884), fill=(222, 152, 92))
    for y in (920, 968):
        d.line([0, u(y), W, u(y)], fill=(172, 104, 58), width=u(5))
    for x in range(60, 1024, 190):
        d.line([u(x), u(884), u(x - 26), u(1024)], fill=(180, 112, 64), width=u(4))

    # soft shadow under robot
    sh = layer()
    ImageDraw.Draw(sh).ellipse(box(300, 862, 740, 934), fill=(120, 62, 30, 130))
    paste_blur(img, sh, 18)
    d = ImageDraw.Draw(img)

    # --- tipped flour sack, left ---
    sack = layer()
    sd = ImageDraw.Draw(sack)
    sd.rounded_rectangle(box(96, 716, 272, 884), radius=u(38), fill=(238, 220, 186))
    sd.rounded_rectangle(box(96, 716, 272, 884), radius=u(38), outline=(196, 164, 116), width=u(6))
    sd.rectangle(box(96, 716, 272, 762), fill=(214, 92, 70))
    sd.ellipse(box(140, 776, 228, 852), fill=(255, 248, 230))
    for k in range(-2, 3):  # wheat sprig
        sd.line([u(184), u(846), u(184 + k * 13), u(792)], fill=(214, 158, 62), width=u(6))
        sd.ellipse(box(184 + k * 13 - 9, 780, 184 + k * 13 + 9, 806), fill=(232, 178, 80))
    sd.text((u(184), u(739)), "FLOUR", font=font(30), fill=(255, 246, 230), anchor="mm")
    img.alpha_composite(sack.rotate(9, resample=Image.BICUBIC, center=(u(184), u(800))))
    d = ImageDraw.Draw(img)
    blob(d, 292, 890, 88, 26, (255, 252, 244, 235), 0.22, 7)  # spilled flour
    blob(d, 238, 872, 46, 18, (255, 255, 255, 235), 0.22, 9)

    # --- robot legs and feet (tiptoe strain) ---
    d.rounded_rectangle(box(430, 800, 486, 892), radius=u(24), fill=(96, 110, 128))
    d.rounded_rectangle(box(540, 800, 596, 880), radius=u(24), fill=(96, 110, 128))
    d.rounded_rectangle(box(398, 878, 508, 916), radius=u(19), fill=(214, 92, 70))
    d.rounded_rectangle(box(524, 864, 634, 902), radius=u(19), fill=(214, 92, 70))  # raised heel
    d.rounded_rectangle(box(398, 878, 508, 894), radius=u(8), fill=(240, 130, 104))
    d.rounded_rectangle(box(524, 864, 634, 880), radius=u(8), fill=(240, 130, 104))

    # --- arms hoisting (behind board, in front of body sides) ---
    for sx, hx, bend in ((392, 330, 372), (632, 700, 656)):
        d.line([u(sx), u(676), u(bend), u(520), u(hx), u(392)],
               fill=(110, 124, 144), width=u(46), joint="curve")
        d.line([u(sx), u(676), u(bend), u(520), u(hx), u(392)],
               fill=(150, 164, 184), width=u(30), joint="curve")
        d.ellipse(box(sx - 40, 636, sx + 40, 716), fill=(84, 150, 140))  # shoulder
        d.ellipse(box(sx - 40, 636, sx + 40, 676), fill=(112, 180, 168))

    # --- body with apron ---
    body = layer()
    bd = ImageDraw.Draw(body)
    bd.rounded_rectangle(box(378, 622, 646, 852), radius=u(88), fill=(250, 240, 220))
    bd.rounded_rectangle(box(378, 622, 646, 852), radius=u(88), outline=(196, 164, 130), width=u(6))
    bd.polygon([(u(428), u(646)), (u(596), u(646)), (u(626), u(852)), (u(398), u(852))],
               fill=(62, 140, 132))  # apron
    bd.line([u(428), u(646), u(470), u(600)], fill=(62, 140, 132), width=u(20))
    bd.line([u(596), u(646), u(554), u(600)], fill=(62, 140, 132), width=u(20))
    bd.rounded_rectangle(box(452, 756, 572, 838), radius=u(20), fill=(50, 120, 112))
    bd.rounded_rectangle(box(452, 756, 572, 838), radius=u(20), outline=(140, 200, 188), width=u(5))
    heart(bd, 512, 700, 26, (255, 214, 110))  # apron heart badge
    # flour handprint on apron
    blob(bd, 468, 806, 24, 20, (255, 255, 255, 225), 0.2, 4)
    for k in range(4):
        bd.ellipse(box(442 + k * 17, 762 - (k % 2) * 8, 458 + k * 17, 792 - (k % 2) * 8),
                   fill=(255, 255, 255, 225))
    blob(bd, 580, 700, 34, 22, (255, 255, 255, 170), 0.25, 6)
    blob(bd, 438, 724, 26, 16, (255, 255, 255, 150), 0.25, 8)
    img.alpha_composite(body)
    d = ImageDraw.Draw(img)

    # --- head ---
    head = layer()
    hd = ImageDraw.Draw(head)
    hd.ellipse(box(322, 398, 702, 668), fill=(252, 243, 226))
    hd.ellipse(box(322, 398, 702, 668), outline=(196, 164, 130), width=u(6))
    hd.ellipse(box(356, 424, 560, 540), fill=(255, 252, 242, 150))  # enamel sheen
    # ear caps
    hd.rounded_rectangle(box(300, 512, 344, 588), radius=u(20), fill=(214, 92, 70))
    hd.rounded_rectangle(box(680, 512, 724, 588), radius=u(20), fill=(214, 92, 70))
    hd.ellipse(box(308, 536, 336, 564), fill=(255, 205, 120))
    hd.ellipse(box(688, 536, 716, 564), fill=(255, 205, 120))
    # face screen
    hd.rounded_rectangle(box(378, 452, 646, 632), radius=u(84), fill=(52, 58, 78))
    hd.rounded_rectangle(box(378, 452, 646, 632), radius=u(84), outline=(110, 124, 144), width=u(6))
    # left eye: big glowing, hopeful, looking up at loaf
    glow_eye = layer()
    ImageDraw.Draw(glow_eye).ellipse(box(414, 484, 506, 584), fill=(255, 190, 80, 150))
    paste_blur(head, glow_eye, 16)
    hd = ImageDraw.Draw(head)
    hd.ellipse(box(426, 492, 494, 572), fill=(255, 200, 92))
    hd.ellipse(box(440, 504, 480, 552), fill=(255, 226, 150))
    hd.ellipse(box(452, 498, 476, 526), fill=(255, 255, 255))
    hd.ellipse(box(434, 538, 448, 554), fill=(255, 255, 255, 220))
    # right eye: squinting with pride (happy arc)
    arc_line(hd, 566, 548, 40, 34, 195, 345, (255, 200, 92), 17)
    arc_line(hd, 566, 548, 40, 34, 215, 325, (255, 232, 170), 7)
    # raised proud brows
    arc_line(hd, 566, 508, 40, 24, 205, 330, (255, 214, 140), 9)
    # open delighted mouth
    hd.pieslice(box(478, 556, 556, 636), start=8, end=172, fill=(255, 150, 130))
    hd.pieslice(box(492, 580, 542, 632), start=15, end=165, fill=(196, 84, 92))
    hd.ellipse(box(500, 604, 534, 626), fill=(255, 140, 150))
    # rosy cheeks
    for cx in (414, 612):
        ch = layer()
        ImageDraw.Draw(ch).ellipse(box(cx - 34, 566, cx + 34, 606), fill=(255, 140, 130, 130))
        paste_blur(head, ch, 10)
    hd = ImageDraw.Draw(head)
    # flour dusted over face and dome
    blob(hd, 392, 446, 58, 30, (255, 255, 255, 235), 0.28, 11)
    blob(hd, 628, 470, 44, 26, (255, 255, 255, 220), 0.28, 13)
    blob(hd, 530, 424, 52, 16, (255, 255, 255, 170), 0.3, 15)
    blob(hd, 640, 596, 30, 20, (255, 255, 255, 200), 0.28, 17)
    for x, y, r in ((430, 470, 7), (596, 448, 6), (664, 540, 7), (366, 560, 6), (520, 640, 6)):
        hd.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 255, 230))
    img.alpha_composite(head)
    d = ImageDraw.Draw(img)


    # --- the loaf on its board, leaning, sagging off the edge ---
    loaf_lay = layer()
    ld = ImageDraw.Draw(loaf_lay)
    # board
    ld.rounded_rectangle(box(196, 336, 836, 382), radius=u(23), fill=(178, 112, 62))
    ld.rounded_rectangle(box(196, 336, 836, 360), radius=u(12), fill=(206, 142, 84))
    for x in range(250, 820, 92):
        ld.line([u(x), u(344), u(x + 40), u(374)], fill=(156, 96, 50), width=u(4))
    # loaf body: parametric, right side droops
    cx, cy, rx, ry = 508, 248, 318, 128
    pts = []
    for i in range(96):
        t = i / 96 * 2 * math.pi
        x = cx + rx * math.cos(t)
        y = cy + ry * math.sin(t)
        lean = (x - cx) / rx
        if math.sin(t) > 0:  # underside sags on the right
            y += 64 * max(0.0, lean) ** 2 * math.sin(t)
        else:  # crown higher on the left, slumped on the right
            y += 34 * lean * -math.sin(t)
        y += 10 * math.sin(3 * t + 1)
        pts.append((x, y))
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon([(u(x), u(y)) for x, y in pts], fill=255)
    crust = vgrad((W, W), (246, 186, 104), (196, 118, 52)).convert("RGBA")
    loaf_lay.paste(crust, (0, 0), mask)
    ld = ImageDraw.Draw(loaf_lay)
    ld.line([(u(x), u(y)) for x, y in pts] + [(u(pts[0][0]), u(pts[0][1]))],
            fill=(168, 96, 42), width=u(7), joint="curve")
    # big bubble bump, top left
    ld.ellipse(box(268, 118, 420, 226), fill=(244, 190, 110))
    ld.ellipse(box(300, 134, 378, 186), fill=(255, 220, 152, 200))
    # scoring slashes
    for sx, sy, ln in ((452, 210, 128), (580, 230, 118), (696, 258, 96)):
        ang = math.radians(24)
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        lens = [(sx - dx * ln / 2, sy - dy * ln / 2),
                (sx + px * 15, sy + py * 15),
                (sx + dx * ln / 2, sy + dy * ln / 2),
                (sx - px * 15, sy - py * 15)]
        ld.polygon([(u(x), u(y)) for x, y in lens], fill=(255, 240, 204))
        ld.line([(u(sx - dx * ln / 2 + px * 8), u(sy - dy * ln / 2 + py * 8)),
                 (u(sx + dx * ln / 2 + px * 8), u(sy + dy * ln / 2 + py * 8))],
                fill=(222, 150, 80), width=u(6))
    # flour dusting on crown
    blob(ld, 500, 152, 118, 22, (255, 250, 238, 150), 0.3, 23)
    blob(ld, 680, 198, 72, 17, (255, 250, 238, 130), 0.3, 25)
    blob(ld, 340, 198, 52, 16, (255, 250, 238, 135), 0.3, 27)
    # drip bead under the sagging right underside
    # hands gripping board edge
    for hx in (330, 700):
        ld.ellipse(box(hx - 44, 340, hx + 44, 408), fill=(252, 243, 226))
        ld.ellipse(box(hx - 44, 340, hx + 44, 408), outline=(196, 164, 130), width=u(5))
        for k in range(3):
            ld.line([u(hx - 18 + k * 18), u(356), u(hx - 18 + k * 18), u(384)],
                    fill=(196, 164, 130), width=u(5))
        blob(ld, hx, 366, 26, 14, (255, 255, 255, 220), 0.3, hx)
    img.alpha_composite(loaf_lay.rotate(-6, resample=Image.BICUBIC, center=(u(512), u(360))))
    d = ImageDraw.Draw(img)

    # --- tilted chef hat, flour-dusted, slipping ---
    hat = layer()
    td = ImageDraw.Draw(hat)
    td.rounded_rectangle(box(262, 406, 422, 462), radius=u(24), fill=(255, 252, 246))
    td.rounded_rectangle(box(262, 406, 422, 462), radius=u(24), outline=(206, 190, 168), width=u(5))
    for cx, cy, r in ((296, 386, 52), (352, 358, 62), (400, 390, 48)):
        td.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=(255, 252, 246))
    for cx, cy, r in ((296, 386, 52), (352, 358, 62), (400, 390, 48)):
        td.arc(box(cx - r, cy - r, cx + r, cy + r), start=200, end=340,
               fill=(214, 198, 176), width=u(5))
    blob(td, 364, 370, 40, 20, (255, 255, 255, 255), 0.3, 19)
    blob(td, 292, 416, 28, 14, (244, 234, 214, 255), 0.3, 21)
    td.rectangle(box(262, 440, 422, 462), fill=(214, 92, 70))
    img.alpha_composite(hat.rotate(20, resample=Image.BICUBIC, center=(u(342), u(414))))
    d = ImageDraw.Draw(img)

    # --- flour cloud puffs + sparkles + steam hearts ---
    for cx, cy, rx, ry, seed in ((330, 908, 58, 20, 31), (700, 904, 62, 21, 33),
                                 (512, 926, 70, 18, 35), (822, 892, 40, 15, 37)):
        puff = layer()
        blob(ImageDraw.Draw(puff), cx, cy, rx, ry, (255, 252, 244, 205), 0.24, seed)
        paste_blur(img, puff, 3)
    d = ImageDraw.Draw(img)
    for cx, cy, s in ((238, 150, 30), (806, 128, 36), (872, 226, 26)):
        steam = layer()
        heart(ImageDraw.Draw(steam), cx, cy, s, (255, 255, 255, 190))
        paste_blur(img, steam, 3)
    d = ImageDraw.Draw(img)
    for x, y, s in ((196, 300, 20), (848, 470, 18), (760, 640, 15), (262, 620, 15), (906, 640, 14)):
        d.polygon([(u(x), u(y - s)), (u(x + s * 0.28), u(y - s * 0.28)), (u(x + s), u(y)),
                   (u(x + s * 0.28), u(y + s * 0.28)), (u(x), u(y + s)),
                   (u(x - s * 0.28), u(y + s * 0.28)), (u(x - s), u(y)),
                   (u(x - s * 0.28), u(y - s * 0.28))], fill=(255, 214, 110))
    # motion ticks by the sliding loaf
    for x, y, a in ((884, 300, -18), (896, 352, -6), (876, 404, 8)):
        dx, dy = 44 * math.cos(math.radians(a)), 44 * math.sin(math.radians(a))
        d.line([u(x), u(y), u(x + dx), u(y + dy)], fill=(176, 106, 62), width=u(9))

    # --- ribbon caption ---
    d.polygon([(u(212), u(946)), (u(140), u(926)), (u(168), u(968)), (u(140), u(1006)),
               (u(212), u(990))], fill=(178, 66, 52))
    d.polygon([(u(812), u(946)), (u(884), u(926)), (u(856), u(968)), (u(884), u(1006)),
               (u(812), u(990))], fill=(178, 66, 52))
    d.rounded_rectangle(box(206, 922, 818, 1000), radius=u(24), fill=(214, 92, 70))
    d.rounded_rectangle(box(206, 922, 818, 952), radius=u(15), fill=(232, 118, 92))
    text = "LOAF ACHIEVED!"
    f = font(52)
    tw = d.textlength(text, font=f)
    d.text(((W - tw) / 2, u(934)), text, font=f, fill=(255, 248, 232))

    # gentle vignette
    inv = Image.new("L", (256, 256), 90)
    ImageDraw.Draw(inv).ellipse([-50, -50, 306, 306], fill=0)
    inv = inv.filter(ImageFilter.GaussianBlur(24)).resize((W, W))
    img.alpha_composite(Image.merge("RGBA", (
        Image.new("L", (W, W), 90), Image.new("L", (W, W), 40),
        Image.new("L", (W, W), 20), inv)))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    final = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    final.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
