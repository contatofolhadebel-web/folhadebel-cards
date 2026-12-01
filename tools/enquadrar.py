#!/usr/bin/env python3
"""Enquadra uma foto pelo rosto: gera a coluna do card duplo (537x1350) com o rosto
sempre do mesmo tamanho e na mesma altura, para as duas fotos ficarem alinhadas.

A foto sempre cobre a coluna inteira: se o rosto pedir uma escala menor que isso, ele fica
maior que ROSTO_ALTURA (melhor que sobrar fundo). O rosto vem de um JSON {nome: [x, y, w, h]} (caixa do rosto na foto original, ex.: detecção
Haar do OpenCV conferida a olho). Onde a foto não cobre a coluna, o fundo é a própria foto
ampliada, desfocada e escurecida.

Uso:
  python3 tools/enquadrar.py --foto original/x.jpg --rosto 164 26 59 59 --out col.jpg
"""
import argparse
from PIL import Image, ImageFilter, ImageOps, ImageEnhance

CW, CH = 537, 1350
ROSTO_ALTURA = 210      # altura da caixa do rosto na coluna (px)
ROSTO_CENTRO_Y = 400    # centro do rosto na coluna (acima da marca d'água, que fica em 675)


def coluna(foto, rosto, alt=ROSTO_ALTURA, cy=ROSTO_CENTRO_Y, out=None):
    im = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    x, y, w, h = rosto
    # na largura a foto sempre cobre a coluna; na altura, o que faltar é completado esticando
    # a faixa da borda da própria foto (em retratos de estúdio é só fundo, a emenda some)
    s = max(alt / h, CW / im.width)
    big = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    if s > 1.3:
        big = big.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    ox = round(CW / 2 - (x + w / 2) * s)
    oy = round(cy - (y + h / 2) * s)
    ox = min(0, max(CW - big.width, ox))
    if big.height >= CH:
        oy = min(0, max(CH - big.height, oy))
    # fundo: a própria foto cobrindo a coluna, desfocada e escurecida
    fundo = Image.new("RGB", (CW, CH))
    faixa = max(40, round(big.height * 0.12))
    if oy > 0:  # estica a faixa de cima
        topo = big.crop((0, 0, big.width, faixa)).resize((big.width, oy + faixa), Image.BICUBIC)
        fundo.paste(topo.filter(ImageFilter.GaussianBlur(10)), (ox, 0))
    if oy + big.height < CH:  # estica a faixa de baixo
        falta = CH - (oy + big.height)
        base = big.crop((0, big.height - faixa, big.width, big.height)).resize((big.width, falta + faixa), Image.BICUBIC)
        fundo.paste(base.filter(ImageFilter.GaussianBlur(10)), (ox, CH - falta - faixa))
    borda = 40  # suaviza só os lados da foto que ficam dentro da coluna
    fundo.paste(big, (ox, oy), _mascara(big.size, ox, oy, borda))
    if out:
        fundo.save(out, quality=95)
    return fundo


def _mascara(tam, ox, oy, borda):
    """Suaviza só os lados da foto que ficam dentro da coluna (onde aparece o fundo)."""
    from PIL import ImageDraw
    w, h = tam
    m = Image.new("L", tam, 255)
    d = ImageDraw.Draw(m)
    lados = {"e": ox > 0, "d": ox + w < CW, "t": oy > 0, "b": oy + h < CH}
    for i in range(borda):
        v = round(255 * i / borda)
        if lados["e"]: d.line([(i, 0), (i, h)], fill=v)
        if lados["d"]: d.line([(w - 1 - i, 0), (w - 1 - i, h)], fill=v)
    m2 = Image.new("L", tam, 255); d2 = ImageDraw.Draw(m2)
    for i in range(borda):
        v = round(255 * i / borda)
        if lados["t"]: d2.line([(0, i), (w, i)], fill=v)
        if lados["b"]: d2.line([(0, h - 1 - i), (w, h - 1 - i)], fill=v)
    from PIL import ImageChops
    return ImageChops.multiply(m, m2)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--foto", required=True)
    ap.add_argument("--rosto", type=int, nargs=4, required=True, metavar=("X", "Y", "W", "H"))
    ap.add_argument("--altura", type=int, default=ROSTO_ALTURA)
    ap.add_argument("--centro-y", type=int, default=ROSTO_CENTRO_Y)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    coluna(a.foto, a.rosto, a.altura, a.centro_y, a.out)
    print(a.out)
