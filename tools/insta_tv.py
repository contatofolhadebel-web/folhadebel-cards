#!/usr/bin/env python3
"""Folha de Belford Roxo: gravação de tela do Instagram em mockup de celular, estilo telejornal.

A gravação real aparece dentro de um celular sobre fundo desfocado (sem barra de status e sem a
barra de baixo de quem gravou). No momento indicado, o recorte real do comentário "sai" da tela,
cresce em direção à câmera e recebe marca-texto amarelo na frase lida pela narração. Nomes e fotos
de terceiros são borrados (retângulos em coordenadas da gravação original).

Uso:  python3 insta_tv.py spec.json
spec: lista de trechos
  {"out": "x.mp4", "dur": 8.4, "gravacao": "temp.mov", "fundo": "fachada.mov", "fundo_t": 0.3,
   "selo": "INSTAGRAM OFICIAL DA PREFEITA",
   "tela": {"modo": "video", "ini": 1.0} | {"modo": "quadro", "t": 21.5},
   "borrar": [[x0,y0,x1,y1], ...],
   "destaque": {"recorte": [x0,y0,x1,y1], "sai_em": 0.6, "marcas": [[x0,y0,x1,y1], ...],
                "marca_em": 2.6, "marca_dur": 1.2}}          (destaque é opcional)
"""
import json, math, pathlib, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps

BASE = pathlib.Path(__file__).parent
W, H, FPS = 1080, 1920, 30
TELA_Y0, TELA_Y1 = 80, 1380          # recorte vertical da gravação (sem status e sem barra de baixo)
FONE_W = 640                          # largura da tela no mockup
BEZEL = 20
AMARELO = (255, 225, 77)


def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3


def quadro(grav, t, destino):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t}", "-i", str(grav), "-frames:v", "1", str(destino)], check=True)
    return Image.open(destino).convert("RGB")


def borrar(im, rets):
    for r in rets:
        x0, y0, x1, y1 = r
        reg = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(9))
        im.paste(reg, (x0, y0))
    return im


def fundo(src, t, tmp):
    im = quadro(src, t, tmp / "fundo_src.png")
    s = max(W / im.width, H / im.height) * 1.1
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(26))
    im = ImageEnhance.Brightness(im).enhance(0.5)
    tint = Image.new("RGB", (W, H), (14, 40, 110))
    im = Image.blend(im, tint, 0.35)
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(-H, W, 12):
        d.line([(k, H), (k + H, 0)], fill=(0, 0, 0, 26), width=3)
    return im


def cantos(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m); return out


def sombra(size, r, blur=30, alpha=150):
    pad = blur * 2
    s = Image.new("RGBA", (size[0] + pad * 2, size[1] + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle([pad, pad, pad + size[0], pad + size[1]], r, fill=(0, 0, 0, alpha))
    return s.filter(ImageFilter.GaussianBlur(blur)), pad


def render(sp, pasta):
    tmp = pasta / ("_" + pathlib.Path(sp["out"]).stem)
    if tmp.exists(): shutil.rmtree(tmp)
    (tmp / "f").mkdir(parents=True); (tmp / "src").mkdir()
    grav = pasta / sp["gravacao"]
    bg = fundo(pasta / sp["fundo"], sp.get("fundo_t", 0.3), tmp)
    fonte = ImageFont.truetype(str(BASE / "fonts" / "Saira-ExtraBold.ttf"), 34)
    fonte_c = ImageFont.truetype(str(BASE / "fonts" / "Saira-Regular.ttf"), 26)
    n = round(sp["dur"] * FPS)
    tela = sp["tela"]
    if tela["modo"] == "video":
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{tela['ini']}", "-t", f"{sp['dur']}", "-i", str(grav),
                        "-vf", f"fps={FPS}", str(tmp / "src" / "%04d.png")], check=True)
        srcs = sorted((tmp / "src").glob("*.png"))
        congelado = None
    else:
        congelado = borrar(quadro(grav, tela["t"], tmp / "q.png"), sp.get("borrar", []))
    esc = FONE_W / 720
    tela_h = round((TELA_Y1 - TELA_Y0) * esc)
    fx0 = (W - FONE_W) // 2; fy0 = 420
    dest = sp.get("destaque")
    if dest:
        base_q = congelado if congelado is not None else borrar(quadro(grav, tela.get("t", 0), tmp / "q2.png"), sp.get("borrar", []))
        x0, y0, x1, y1 = dest["recorte"]
        rec = base_q.crop((x0, y0, x1, y1)).convert("RGB")
        # marca-texto em camada própria (desenhada por baixo do texto com multiply)
        marcas = dest.get("marcas", [])
    for k in range(n):
        t = k / FPS
        im = bg.copy()
        d = ImageDraw.Draw(im)
        # selo
        a = eo(t / 0.4)
        sx = 64 - int(40 * (1 - a))
        d.rectangle([sx, 270, sx + 12, 320], fill=(25, 103, 247))
        d.text((sx + 30, 295), sp.get("selo", ""), font=fonte, fill=(255, 255, 255), anchor="lm")
        # tela do celular
        src = (Image.open(srcs[min(k, len(srcs) - 1)]).convert("RGB") if congelado is None else congelado)
        if congelado is None: src = borrar(src, sp.get("borrar", []))
        scr = src.crop((0, TELA_Y0, 720, TELA_Y1)).resize((FONE_W, tela_h), Image.LANCZOS)
        p = eo((t - dest["sai_em"]) / 0.7) if dest else 0
        if p > 0:
            scr = ImageEnhance.Brightness(scr).enhance(1 - 0.45 * p)
        zoom = 1 + 0.015 * t / max(sp["dur"], 1) - 0.04 * p
        fw, fh = round((FONE_W + 2 * BEZEL) * zoom), round((tela_h + 2 * BEZEL) * zoom)
        corpo = Image.new("RGBA", (FONE_W + 2 * BEZEL, tela_h + 2 * BEZEL), (0, 0, 0, 0))
        ImageDraw.Draw(corpo).rounded_rectangle([0, 0, corpo.width - 1, corpo.height - 1], 64, fill=(16, 16, 18, 255),
                                                outline=(70, 70, 76, 255), width=3)
        corpo.alpha_composite(cantos(scr, 46), (BEZEL, BEZEL))
        ilha = ImageDraw.Draw(corpo); ilha.rounded_rectangle([corpo.width // 2 - 70, BEZEL + 14, corpo.width // 2 + 70, BEZEL + 50], 18, fill=(0, 0, 0, 255))
        corpo = corpo.resize((fw, fh), Image.LANCZOS)
        cx, cy = W // 2, fy0 + (tela_h + 2 * BEZEL) // 2
        ox, oy = cx - fw // 2, cy - fh // 2
        sh, pad = sombra((fw, fh), 64, 34, 140)
        im = im.convert("RGBA"); im.alpha_composite(sh, (ox - pad, oy - pad + 20)); im.alpha_composite(corpo, (ox, oy))
        # recorte saindo da tela
        if dest and p > 0:
            # posição de origem (dentro do celular) e destino (centro, largo)
            sx0 = ox + (BEZEL + (x0 * esc)) * zoom; sy0 = oy + (BEZEL + (y0 - TELA_Y0) * esc) * zoom
            sw0 = (x1 - x0) * esc * zoom
            tw = W - 2 * 56; th = tw * (y1 - y0) / (x1 - x0)
            tx, ty = 56, cy - th / 2 - 40
            cw = sw0 + (tw - sw0) * p; ch = cw * (y1 - y0) / (x1 - x0)
            px = sx0 + (tx - sx0) * p; py = sy0 + (ty - sy0) * p - math.sin(math.pi * p) * 60
            card = rec.copy()
            m = min(1, max(0, (t - dest["marca_em"]) / dest["marca_dur"]))
            if m > 0 and marcas:
                total = sum(r[2] - r[0] for r in marcas); feito = m * total
                hl = Image.new("RGB", card.size, (255, 255, 255)); dh = ImageDraw.Draw(hl)
                for r in marcas:
                    w = r[2] - r[0]; f = max(0, min(w, feito)); feito -= w
                    if f > 0:
                        dh.rectangle([r[0] - x0 - 3, r[1] - y0 + 2, r[0] - x0 + f + 3, r[3] - y0], fill=AMARELO)
                from PIL import ImageChops
                card = ImageChops.multiply(card, hl)
            margem = 26
            moldura = Image.new("RGB", (card.width + 2 * margem, card.height + 2 * margem), (255, 255, 255))
            moldura.paste(card, (margem, margem))
            cw2, ch2 = round(cw * moldura.width / card.width), round(ch * moldura.height / card.height)
            cardi = cantos(moldura.resize((max(1, cw2), max(1, ch2)), Image.LANCZOS), 28)
            sh2, pad2 = sombra((cw2, ch2), 28, 30, int(170 * p))
            pxi, pyi = round(px - margem * cw2 / moldura.width), round(py - margem * ch2 / moldura.height)
            im.alpha_composite(sh2, (pxi - pad2, pyi - pad2 + 24)); im.alpha_composite(cardi, (pxi, pyi))
        d = ImageDraw.Draw(im)
        d.text((W - 64, 1600), "Reprodução/Instagram", font=fonte_c, fill=(255, 255, 255, 215), anchor="rm")
        im.convert("RGB").save(tmp / "f" / f"{k:04d}.jpg", quality=92)
    out = pasta / sp["out"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(tmp / "f" / "%04d.jpg"),
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{sp['dur']}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-shortest", str(out)], check=True)
    shutil.rmtree(tmp)
    return out


if __name__ == "__main__":
    spec = pathlib.Path(sys.argv[1]).resolve()
    for sp in json.loads(spec.read_text(encoding="utf-8")):
        print(render(sp, spec.parent))
