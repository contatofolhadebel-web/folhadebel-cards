#!/usr/bin/env python3
"""Folha de Bel: cards de feed (1080x1350) dos duelos do Melhores do Ano.

Duas fotos lado a lado, enquadradas pelo rosto (mesmo tamanho e altura nos dois lados),
título "Quem é o vereador mais atuante de 2026?", linha "A X B" e "Vote agora nos stories",
no modelo de card estático da Folha (tools/card_feed.py) com degradê forte.

Fotos: fotos/melhores-do-ano/instagram/original/<slug>.jpg
Rostos: fotos/melhores-do-ano/instagram/rostos.json  ({slug: [x, y, w, h]})
Com --ia: retratos padronizados de fotos/melhores-do-ano/ia/<slug>.png (tools/retrato_ia.py)

Uso:
  python3 tools/melhores_do_ano_feed.py --dia 1/12
  python3 tools/melhores_do_ano_feed.py --duelos P6 P7
"""
import argparse, json, pathlib, sys, tempfile

BASE = pathlib.Path(__file__).parent
sys.path.insert(0, str(BASE))
import card_feed, enquadrar
from melhores_do_ano_duelos import DUELOS, FOTO

PASTA = BASE.parent / "fotos" / "melhores-do-ano" / "instagram"
TITULO = "Quem é o vereador mais atuante de 2026?"


def slug(nome):
    return FOTO[nome].removesuffix(".jpg").replace("dudino", "dudino-meneses")


IA = BASE.parent / "fotos" / "melhores-do-ano" / "ia"


def card(cod, out, ia=False):
    _, a, b, _ = DUELOS[cod]
    pasta = IA if ia else PASTA
    rostos = json.loads((pasta / "rostos.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        cols = []
        for n in (a, b):
            s = slug(n)
            col = pathlib.Path(tmp) / f"{s}.jpg"
            foto = IA / f"{s}.png" if ia else PASTA / "original" / f"{s}.jpg"
            enquadrar.coluna(foto, rostos[s], out=col)
            cols.append(col)
        return card_feed.gerar(cols, TITULO, BASE / "fonts", out, tag="Grande final · Melhores do Ano" if cod[0] == "F" else "Melhores do Ano",
                               foco_x=(0.5, 0.5), foco_y=(0.5, 0.5), duelo=(a, b),
                               cta="Vote agora nos stories", degrade="forte")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dia"); ap.add_argument("--duelos", nargs="*", default=[])
    ap.add_argument("--ia", action="store_true", help="usa os retratos padronizados (fotos/melhores-do-ano/ia)")
    ap.add_argument("--out", default="cards/melhores-do-ano")
    a = ap.parse_args()
    cods = a.duelos or [c for c, d in DUELOS.items() if d[0] == a.dia]
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    for c in cods:
        print(card(c, f"{a.out}/{c.lower()}{'-ia' if a.ia else ''}.jpg", a.ia))
