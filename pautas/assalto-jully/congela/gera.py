import sys
from PIL import Image, ImageDraw, ImageFilter
im = Image.open(sys.argv[1]).convert("RGB")
W, H = im.size
FPS, ZIN, HOLD, ZOUT = 30, 0.5, 2.8, 0.4
alvo = tuple(map(int, sys.argv[3].split(",")))           # região do zoom (proporção do vídeo)
circ = tuple(map(int, sys.argv[4].split(",")))                # cx, cy, raio (coords originais) — cintura/mãos
def ease(t): return t*t*(3-2*t)
def lerp(a, b, t): return a + (b - a) * t
n = 0
def quadro(t, circulo):
    global n
    box = tuple(lerp(f, a, t) for f, a in zip((0, 0, W, H), alvo))
    fr = im.crop(tuple(int(round(v)) for v in box)).resize((W, H), Image.LANCZOS)
    fr = fr.filter(ImageFilter.UnsharpMask(radius=2, percent=80))
    if circulo > 0:
        sx = W / (box[2]-box[0]); sy = H / (box[3]-box[1])
        cx = (circ[0]-box[0])*sx; cy = (circ[1]-box[1])*sy; r = circ[2]*sx
        d = ImageDraw.Draw(fr)
        d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=(230, 20, 20), width=7)
    fr.save(f"{sys.argv[2]}/f{n:04d}.png"); n += 1
for i in range(int(ZIN*FPS)): quadro(ease(i/(ZIN*FPS)), 0)
for i in range(int(HOLD*FPS)):
    pisca = 1 if (i // 8) % 2 == 0 or i > 48 else 0
    quadro(1, pisca if i > 3 else 0)
for i in range(int(ZOUT*FPS)): quadro(1-ease(i/(ZOUT*FPS)), 0)
