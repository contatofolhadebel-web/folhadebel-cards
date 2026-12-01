#!/usr/bin/env python3
"""Folha de Bel: retrato padronizado por IA (Gemini) para o Melhores do Ano.

Recorta o vereador em volta do rosto (para o modelo não misturar pessoas em fotos de grupo)
e pede ao Gemini o retrato no padrão do prompt (terno branco, palco de premiação, 4:5).

Uso:
  python3 tools/retrato_ia.py julio-piu tuninho-medeiros ...
  python3 tools/retrato_ia.py --oficial amigo-binho   # manda também a foto oficial da Câmara como referência
Entrada: fotos/melhores-do-ano/instagram/original/<slug>.jpg + rostos.json
Saída:   fotos/melhores-do-ano/ia/<slug>.png
"""
import base64, io, json, pathlib, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps

BASE = pathlib.Path(__file__).parent.parent
ORIG = BASE / "fotos/melhores-do-ano/instagram/original"
IA = BASE / "fotos/melhores-do-ano/ia"
MODELO = "gemini-3-pro-image"
API = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"


def recorte(slug):
    x, y, w, h = json.loads((ORIG.parent / "rostos.json").read_text())[slug]
    im = ImageOps.exif_transpose(Image.open(ORIG / f"{slug}.jpg")).convert("RGB")
    cx = x + w / 2
    box = (max(0, cx - 1.9 * w), max(0, y - 1.0 * h), min(im.width, cx + 1.9 * w), min(im.height, y + 5.5 * h))
    return im.crop(tuple(map(round, box)))


OFICIAL = BASE / "fotos/melhores-do-ano/todos"
REFORCO = ("\n\nAs duas fotos acima são da MESMA pessoa: a primeira é recente e a segunda é o retrato "
           "oficial da Câmara (ignore a plaquinha de nome, o fundo e a roupa dela). Use as duas como "
           "referência do rosto, priorizando a semelhança exata: formato da cabeça, linha do cabelo, "
           "olhos, nariz, boca, barba, rugas e marcas de expressão. Não idealize o rosto.")


def _jpeg(im):
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=95)
    return {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}}


SO_OFICIAL = ("\n\nA foto acima é o retrato oficial da Câmara (ignore a plaquinha de nome, o fundo e a roupa). "
              "Mantenha o rosto idêntico ao dela: formato do rosto, bochechas, linha do cabelo, olhos, nariz, "
              "boca, pele e barba exatamente como estão (não acrescente barba). Não idealize o rosto.")


def gerar(slug, oficial=False, sufixo="", so_oficial=False):
    partes = [] if so_oficial else [_jpeg(recorte(slug))]
    texto = (IA / "prompt.txt").read_text()
    if so_oficial:
        of = ImageOps.exif_transpose(Image.open(OFICIAL / f"{slug}.jpg")).convert("RGB")
        of = of.crop((0, 0, of.width, int(of.height * 0.75))); of.thumbnail((1200, 1200))
        partes.append(_jpeg(of)); texto += SO_OFICIAL
    elif oficial:
        of = ImageOps.exif_transpose(Image.open(OFICIAL / f"{slug}.jpg")).convert("RGB")
        of = of.crop((0, 0, of.width, int(of.height * 0.75)))
        of.thumbnail((1200, 1200))
        partes.append(_jpeg(of)); texto += REFORCO
    corpo = {"contents": [{"parts": partes + [{"text": texto}]}],
        "generationConfig": {"responseModalities": ["IMAGE", "TEXT"], "imageConfig": {"aspectRatio": "4:5"}}}
    req = urllib.request.Request(API, data=json.dumps(corpo).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": "proxy"})
    for tent in range(3):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=300))
            for p in r["candidates"][0]["content"]["parts"]:
                if "inlineData" in p:
                    out = IA / f"{slug}{sufixo}.png"
                    out.write_bytes(base64.b64decode(p["inlineData"]["data"]))
                    return f"{slug}: ok"
        except Exception as e:
            erro = e
    return f"{slug}: falhou ({erro if 'erro' in dir() else 'sem imagem'})"


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="+")
    ap.add_argument("--oficial", action="store_true", help="usa também a foto oficial como referência do rosto")
    ap.add_argument("--so-oficial", action="store_true", help="usa só a foto oficial da Câmara (quando a recente é ruim)")
    ap.add_argument("--versoes", type=int, default=1, help="gera N versões (sufixo -v1, -v2...)")
    a = ap.parse_args()
    jobs = [(s, f"-v{k + 1}" if a.versoes > 1 else "") for s in a.slugs for k in range(a.versoes)]
    with ThreadPoolExecutor(5) as ex:
        for linha in ex.map(lambda j: gerar(j[0], a.oficial, j[1], a.so_oficial), jobs):
            print(linha, flush=True)
