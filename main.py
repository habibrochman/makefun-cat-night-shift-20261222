"""Cat working the night shift: flat 1024x1024 PNG, stdlib only.

Miso the cat sits at the till at 3 a.m., paw on the scanner, shelves behind.
Deterministic raster drawing with a tiny bitmap font; no image libraries.
"""
import os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i+3] = bytes(c)

def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, c)

def tri(p1, p2, p3, c):
    xs = [p1[0], p2[0], p3[0]]; ys = [p1[1], p2[1], p3[1]]
    def sign(a, b, p):
        return (p[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p[1] - b[1])
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            d1, d2, d3 = sign(p1, p2, (x, y)), sign(p2, p3, (x, y)), sign(p3, p1, (x, y))
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                set_px(x, y, c)

FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'I':["01110","00100","00100","00100","00100","00100","01110"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 ' ':["00000"]*7,
}
def text(s, x, y, scale, c):
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale

def draw():
    rect(0, 0, W, H, (18, 42, 54))                 # night wall
    rect(0, 830, W, H, (24, 30, 38))               # floor
    for i in range(0, W, 128):                     # floor tiles
        rect(i, 830, i + 4, H, (34, 44, 54))
    # shelves with snack boxes
    colors = [(232, 99, 79), (244, 183, 49), (80, 190, 160), (240, 120, 170),
              (110, 160, 240), (250, 240, 210), (170, 220, 90)]
    for shelf, sy in enumerate((180, 330, 480)):
        rect(40, sy + 110, 984, sy + 126, (90, 64, 44))
        for i in range(11):
            x = 60 + i * 84
            c = colors[(i + shelf * 3) % len(colors)]
            rect(x, sy + 18, x + 62, sy + 110, c)
            rect(x + 8, sy + 34, x + 54, sy + 58, (255, 250, 235))
            ellipse(x + 31, sy + 84, 13, 13, (255, 250, 235))
    # hanging sign + clock
    rect(302, 28, 722, 128, (250, 240, 210))
    rect(302, 28, 722, 40, (232, 99, 79))
    text("OPEN 3 AM", 330, 60, 6, (30, 40, 50))
    ellipse(896, 92, 58, 58, (250, 240, 210))
    ellipse(896, 92, 50, 50, (255, 255, 255))
    rect(892, 52, 900, 96, (30, 40, 50))           # hour hand to 3-ish
    rect(896, 88, 932, 96, (30, 40, 50))
    # counter
    rect(90, 700, 934, 760, (150, 96, 58))
    rect(90, 760, 934, 900, (110, 68, 42))
    for i in range(6):
        rect(130 + i * 140, 786, 230 + i * 140, 874, (92, 56, 36))
    # till / register left
    rect(150, 560, 330, 700, (52, 64, 74))
    rect(170, 470, 310, 570, (38, 50, 60))
    rect(186, 486, 294, 540, (140, 230, 190))
    text("3 AM", 200, 498, 4, (20, 60, 44))
    for r in range(3):
        for col in range(4):
            rect(176 + col * 38, 586 + r * 34, 204 + col * 38, 612 + r * 34, (220, 226, 232))
    # scanner right with red beam
    rect(700, 640, 880, 706, (52, 64, 74))
    rect(726, 618, 854, 648, (30, 38, 46))
    rect(726, 628, 854, 636, (255, 60, 60))
    rect(756, 560, 824, 620, (250, 240, 210))      # barcode box under paw
    for i in range(7):
        rect(764 + i * 8, 572, 768 + i * 8, 608, (30, 30, 30))
    # cat body behind counter
    orange, cream, dark = (240, 150, 70), (255, 232, 200), (40, 32, 28)
    ellipse(512, 690, 170, 150, orange)
    ellipse(512, 720, 105, 105, cream)
    tri((392, 420), (420, 268), (500, 392), orange)   # ears
    tri((632, 420), (604, 268), (524, 392), orange)
    tri((410, 398), (428, 312), (476, 384), (250, 170, 170))
    tri((614, 398), (596, 312), (548, 384), (250, 170, 170))
    ellipse(512, 470, 168, 148, orange)               # head
    for sx in (452, 512, 572):                        # forehead stripes
        rect(sx - 9, 332, sx + 9, 386, (205, 112, 44))
    ellipse(512, 528, 92, 66, cream)                  # muzzle
    ellipse(452, 466, 30, 36, (255, 255, 255))        # eyes, half-mast
    ellipse(572, 466, 30, 36, (255, 255, 255))
    ellipse(452, 478, 15, 20, dark)
    ellipse(572, 478, 15, 20, dark)
    rect(416, 424, 490, 452, orange)                  # sleepy lids
    rect(536, 424, 610, 452, orange)
    tri((492, 512), (532, 512), (512, 538), (230, 110, 130))  # nose
    rect(508, 538, 516, 556, dark)
    for sgn in (-1, 1):                               # whiskers
        for dy in (-16, 0, 16):
            for t in range(110):
                set_px(512 + sgn * (70 + t), 528 + dy + t // 9, (255, 250, 240))
                set_px(512 + sgn * (70 + t), 529 + dy + t // 9, (255, 250, 240))
    # uniform vest + name tag
    rect(408, 620, 616, 760, (44, 110, 120))
    tri((462, 620), (562, 620), (512, 700), cream)
    rect(548, 676, 640, 716, (250, 240, 210))
    text("MISO", 558, 686, 3, (30, 40, 50))
    # paw stretched to scanner, other paw on counter
    ellipse(660, 640, 92, 40, orange)
    ellipse(768, 626, 52, 34, orange)
    for i in range(4):
        ellipse(736 + i * 22, 606, 10, 14, cream)
    ellipse(372, 712, 58, 34, orange)
    for i in range(4):
        ellipse(340 + i * 22, 734, 10, 12, cream)
    # coffee cup, third of the night
    rect(356, 626, 416, 700, (250, 240, 210))
    rect(356, 626, 416, 644, (232, 99, 79))
    rect(368, 606, 404, 628, (90, 64, 44))

def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def emit():
    draw()
    data = png_bytes()
    assert len(data) <= 1048576
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(data)

if __name__ == "__main__":
    emit()
