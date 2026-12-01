#!/usr/bin/env python3
"""Folha de Bel: capa de reels (1080x1920) no layout do card estático de feed.

Mesmo acabamento do card de feed (skill card-feed-estatico-folha-de-bel-v2): listras diagonais,
degradê castanho na base, marca d'água no meio, logo no topo, chapéu com traço, título em
CAIXA ALTA sobre faixas azuis e "Siga @folhadebel no Instagram". O texto fica dentro do recorte
4:5 central, para a capa funcionar também na grade do perfil.

Uso:
  python3 tools/capa_reels.py --foto base.png --titulo "..." --tag "MELHORES DO ANO" --out capa.jpg
"""
import argparse, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).parent
W, H = 1080, 1920
MARGEM = 64
SIG_CENTRO_Y = 1560
GAP_SIG = 90
GAP_TAG_TITULO = 40
TITULO_TAM_MAX, TITULO_TAM_MIN, TITULO_MAX_LINHAS = 78, 56, 4
AZUL_DESTAQUE = (74, 114, 191, 255)
BRANCO = (255, 255, 255, 255)
SHEAR = 0.2


def fonte(nome, tam):
    return ImageFont.truetype(str(BASE / "fonts" / f"Saira-{nome}.ttf"), tam)


def sombras(card, inicio=0.50):
    alfa = np.zeros((H, W), np.float32)
    base = int(H * (1 - inicio))
    f = np.linspace(0, 1, base)
    alfa[H - base:] = np.interp(f, [0, 0.3, 0.62, 1], [0, 0.34, 0.72, 0.92])[:, None]
    cor = np.zeros((H, W, 4), np.uint8); cor[..., :3] = (34, 26, 20); cor[..., 3] = (alfa * 255).astype(np.uint8)
    return Image.alpha_composite(card, Image.fromarray(cor, "RGBA"))


def listras(card, periodo=12, espessura=3, alfa=0.10):
    yy, xx = np.indices((H, W))
    camada = np.zeros((H, W, 4), np.uint8)
    camada[((xx - yy) % periodo) < espessura] = (0, 0, 0, int(alfa * 255))
    return Image.alpha_composite(card, Image.fromarray(camada, "RGBA"))


def italico(partes, tam, altura):
    larg = int(sum(fonte(n, tam).getlength(t) for t, n in partes)) + int(altura * SHEAR) + 10
    camada = Image.new("RGBA", (larg, altura), (0, 0, 0, 0)); d = ImageDraw.Draw(camada); x = 0
    for t, n in partes:
        f = fonte(n, tam); d.text((x, altura // 2), t, font=f, fill=BRANCO, anchor="lm"); x += f.getlength(t)
    return camada.transform(camada.size, Image.AFFINE, (1, SHEAR, -SHEAR * altura, 0, 1, 0), resample=Image.BICUBIC)


def quebrar(d, texto, f, largura):
    linhas, atual = [], ""
    for p in texto.upper().split():
        teste = (atual + " " + p).strip()
        if d.textlength(teste, font=f) <= largura: atual = teste
        else:
            if atual: linhas.append(atual)
            atual = p
    return linhas + ([atual] if atual else [])


def gerar(foto, titulo, tag, out, marca_y=H // 2):
    im = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    card = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.35)).convert("RGBA")
    card = listras(sombras(card))
    marca = Image.open(BASE / "assets" / "marca-dagua.png").convert("RGBA")
    marca = marca.resize((round(marca.width * 22 / marca.height), 22), Image.LANCZOS)
    card.alpha_composite(marca, (0, marca_y - 11))
    logo = Image.open(BASE / "assets" / "logo-folha-belford-roxo.png").convert("RGBA")
    logo = logo.resize((210, round(logo.height * 210 / logo.width)), Image.LANCZOS)
    card.alpha_composite(logo, (MARGEM, 300))  # dentro do recorte 4:5 (y 285..1635)

    d = ImageDraw.Draw(card)
    for tam in range(TITULO_TAM_MAX, TITULO_TAM_MIN - 1, -2):
        f = fonte("ExtraBold", tam); linhas = quebrar(d, titulo, f, W - 2 * MARGEM)
        if len(linhas) <= TITULO_MAX_LINHAS: break
    lh = round(tam * 1.03)
    topo = SIG_CENTRO_Y - GAP_SIG - len(linhas) * lh
    for i, linha in enumerate(linhas):
        y = topo + i * lh
        x0, y0, x1, y1 = d.textbbox((MARGEM, y), linha, font=f, anchor="la")
        d.rectangle([x0 - 12, y0 - 6, x1 + 12, y1 + 6], fill=AZUL_DESTAQUE)
        d.text((MARGEM, y), linha, font=f, fill=BRANCO, anchor="la")
    if tag:
        cy = topo - GAP_TAG_TITULO; ft = fonte("Bold", 25); x = MARGEM
        for ch in tag.upper():
            d.text((x, cy), ch, font=ft, fill=BRANCO, anchor="lm"); x += ft.getlength(ch) + 3.5
        d.rectangle([x + 20, cy - 1, x + 92, cy + 1], fill=BRANCO)

    icone, gap = 36, 16
    partes = [("Siga ", "Regular"), ("@folhadebel", "Bold"), (" no Instagram", "Regular")]
    larg = sum(fonte(n, 29).getlength(t) for t, n in partes)
    sx = (W - round(icone + gap + larg)) // 2
    ic = Image.new("RGBA", (icone * 4, icone * 4), (0, 0, 0, 0)); di = ImageDraw.Draw(ic); k = icone * 4 / 24
    di.rounded_rectangle([2.5 * k, 2.5 * k, 21.5 * k, 21.5 * k], 5.5 * k, outline=BRANCO, width=int(2 * k))
    di.ellipse([7.7 * k, 7.7 * k, 16.3 * k, 16.3 * k], outline=BRANCO, width=int(2 * k))
    di.ellipse([16.5 * k, 5.3 * k, 18.7 * k, 7.5 * k], fill=BRANCO)
    card.alpha_composite(ic.resize((icone, icone), Image.LANCZOS), (sx, SIG_CENTRO_Y - icone // 2))
    card.alpha_composite(italico(partes, 29, 44), (sx + icone + gap, SIG_CENTRO_Y - 22))
    card.convert("RGB").save(out, quality=95)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--foto", required=True); ap.add_argument("--titulo", required=True)
    ap.add_argument("--tag", default=""); ap.add_argument("--out", default="capa.jpg")
    ap.add_argument("--marca-y", type=int, default=H // 2, help="altura da faixa de marca d'água (padrão: meio)")
    a = ap.parse_args()
    print(gerar(a.foto, a.titulo, a.tag, a.out, a.marca_y))
