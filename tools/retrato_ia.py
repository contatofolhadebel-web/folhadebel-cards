#!/usr/bin/env python3
"""Folha de Bel: retrato padronizado por IA (Gemini) para o Melhores do Ano.

Recorta o vereador em volta do rosto (para o modelo não misturar pessoas em fotos de grupo)
e pede ao Gemini o retrato no padrão do prompt (terno branco, palco de premiação, 4:5).

Uso:
  python3 tools/retrato_ia.py julio-piu tuninho-medeiros ...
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


def gerar(slug):
    buf = io.BytesIO(); recorte(slug).save(buf, "JPEG", quality=95)
    corpo = {"contents": [{"parts": [
        {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}},
        {"text": (IA / "prompt.txt").read_text()}]}],
        "generationConfig": {"responseModalities": ["IMAGE", "TEXT"], "imageConfig": {"aspectRatio": "4:5"}}}
    req = urllib.request.Request(API, data=json.dumps(corpo).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": "proxy"})
    for tent in range(3):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=300))
            for p in r["candidates"][0]["content"]["parts"]:
                if "inlineData" in p:
                    out = IA / f"{slug}.png"
                    out.write_bytes(base64.b64decode(p["inlineData"]["data"]))
                    return f"{slug}: ok"
        except Exception as e:
            erro = e
    return f"{slug}: falhou ({erro if 'erro' in dir() else 'sem imagem'})"


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as ex:
        for linha in ex.map(gerar, sys.argv[1:]):
            print(linha, flush=True)
