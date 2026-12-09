#!/usr/bin/env python3
"""Folha de Bel: stories de duelo do Melhores do Ano (Vereador do Ano), 1080x1920.

Um story por duelo: dois retratos oficiais lado a lado com o "X" no meio, nomes em tarja azul,
espaço livre para a figurinha de enquete (colocada no app) e a chamada para a próxima fase.
Mesmo visual do story "Começa hoje às 21h" (fundo azul-marinho, logo no topo, tarja azul).

Uso:
  python3 tools/melhores_do_ano_duelos.py --dia 1/12            # P1 a P5
  python3 tools/melhores_do_ano_duelos.py --duelos P6 P7 --guias  # com a área da enquete marcada
"""
import argparse, html, pathlib
import numpy as np
from PIL import Image, ImageOps

import melhores_do_ano as m

BASE = pathlib.Path(__file__).parent
FOTOS = BASE.parent / "fotos" / "melhores-do-ano" / "todos"
AMARELO = "#f5b800"

FOTO = {  # nome no card -> arquivo em fotos/melhores-do-ano/todos
    "Alex Abençoado": "alex-abencoado.jpg", "Amigo Binho": "amigo-binho.jpg",
    "Anjinho": "angelo-ramos-anjinho.jpg", "Armandinho Penélis": "armandinho-penelis.jpg",
    "Filippe Jesus": "filippe-jesus.jpg", "Henrique Farofa": "henrique-farofa.jpg",
    "Julio Piu": "julio-piu.jpg", "Juninho do Pica-Pau": "juninho-do-pica-pau.jpg",
    "Marcelo Irineu": "marcelo-irineu.jpg", "Marcio Franco": "marcio-franco.jpg",
    "Markinho Gandra": "markinho-gandra.jpg", "Matheus Igual a Você": "matheus-igual-a-voce.jpg",
    "Nuna": "nuna.jpg", "Rodrigo com a Força do Povo": "rodrigo-com-a-forca-do-povo.jpg",
    "Rodrigo Gomes": "rodrigo-gomes.jpg", "Teixeira do Carvão": "teixeira-do-carvao.jpg",
    "Tuninho Medeiros": "tuninho-medeiros.jpg", "Vitor do Gelo": "vitor-do-gelo.jpg",
    "Telminho": "telminho.jpg", "Sidney Canella": "sidney-canella.jpg", "Ribeiro": "ribeiro.jpg",
    "Regina do Valtinho": "regina-do-valtinho.jpg", "Dudino Meneses": "dudino.jpg",
    "André Feijão": "andre-feijao.jpg", "Igo Menezes": "igo-menezes.jpg",
}

# Preliminar sorteada em 1/12/2026 (random.seed(322002)); ver melhores-do-ano/PLANEJAMENTO.md
DUELOS = {
    "P1": ("1/12", "Armandinho Penélis", "Marcio Franco", "Telminho"),
    "P2": ("1/12", "Tuninho Medeiros", "Julio Piu", "Sidney Canella"),
    "P3": ("1/12", "Amigo Binho", "Rodrigo com a Força do Povo", "Ribeiro"),
    "P4": ("1/12", "Alex Abençoado", "Anjinho", "Regina do Valtinho"),
    "P5": ("1/12", "Rodrigo Gomes", "Marcelo Irineu", "Dudino Meneses"),
    "P6": ("2/12", "Matheus Igual a Você", "Nuna", "André Feijão"),
    "P7": ("2/12", "Teixeira do Carvão", "Vitor do Gelo", "Igo Menezes"),
    "P8": ("2/12", "Filippe Jesus", "Markinho Gandra", "o vencedor do P9"),
    "P9": ("2/12", "Juninho do Pica-Pau", "Henrique Farofa", "o vencedor do P8"),
    # Oitavas (cruzamento confirmado em 3/12); 4º campo = adversário nas quartas
    "O1": ("3/12", "Telminho", "Marcio Franco", "Sidney Canella ou Julio Piu"),
    "O2": ("3/12", "Sidney Canella", "Julio Piu", "Telminho ou Marcio Franco"),
    "O3": ("3/12", "Ribeiro", "Amigo Binho", "Regina do Valtinho ou Alex Abençoado"),
    "O4": ("3/12", "Regina do Valtinho", "Alex Abençoado", "Ribeiro ou Amigo Binho"),
    "O5": ("4/12", "Dudino Meneses", "Marcelo Irineu", "André Feijão ou Nuna"),
    "O6": ("4/12", "André Feijão", "Nuna", "Dudino Meneses ou Marcelo Irineu"),
    "O7": ("4/12", "Igo Menezes", "Teixeira do Carvão", "Markinho Gandra ou Juninho do Pica-Pau"),
    "O8": ("4/12", "Markinho Gandra", "Juninho do Pica-Pau", "Igo Menezes ou Teixeira do Carvão"),
    "Q1": ("5/12", "Telminho", "Sidney Canella", "Ribeiro ou Regina do Valtinho"),
    "Q2": ("5/12", "Ribeiro", "Regina do Valtinho", "Telminho ou Sidney Canella"),
    "Q3": ("5/12", "Dudino Meneses", "André Feijão", "Igo Menezes ou Juninho do Pica-Pau"),
    "Q4": ("5/12", "Igo Menezes", "Juninho do Pica-Pau", "Dudino Meneses ou André Feijão"),
    "S1": ("6/12", "Sidney Canella", "Ribeiro", "Dudino Meneses ou Juninho do Pica-Pau"),
    "S2": ("7/12", "Dudino Meneses", "Juninho do Pica-Pau", "Ribeiro"),
    "F1": ("8/12", "Ribeiro", "Dudino Meneses", "Vereador do Ano 2026"),
}
PROXFASE = {"O": "nas quartas", "Q": "na semifinal", "S": "na final"}
FASE = {"P": ("Preliminar", 9), "O": ("Oitavas de final", 8), "Q": ("Quartas de final", 4), "S": ("Semifinal", 2), "F": ("Grande final", 1)}


def retrato(nome, w=470, h=600):
    """Retrato oficial sem margem branca e sem a plaquinha de nome."""
    im = ImageOps.exif_transpose(Image.open(FOTOS / FOTO[nome])).convert("RGB")
    a = np.asarray(im.convert("L"))
    ys, xs = np.where(a < 235)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    im = im.crop((0, int(im.height * 0.035), im.width, int(im.height * 0.765)))
    return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.2))


IA = BASE.parent / "fotos" / "melhores-do-ano" / "ia"


def retrato_ia(nome, w=470, h=600, rosto_frac=0.42, rosto_cy=0.36):
    """Retrato padronizado por IA, recortado pelo rosto: mesmo tamanho e altura em todos."""
    import json
    slug = FOTO[nome].removesuffix(".jpg").replace("dudino", "dudino-meneses")
    x, y, fw, fh = json.loads((IA / "rostos.json").read_text())[slug]
    im = Image.open(IA / f"{slug}.png").convert("RGB")
    ch = fh / rosto_frac; cw = ch * w / h
    cx, cy = x + fw / 2, y + fh / 2
    x0 = min(max(cx - cw / 2, 0), im.width - cw); y0 = min(max(cy - ch * rosto_cy, 0), im.height - ch)
    return im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((w, h), Image.LANCZOS)


def story(cod, guias=False, ia=False):
    dia, a, b, prox = DUELOS[cod]
    fase, total = FASE[cod[0]]
    num = int(cod[1:])
    def lado(n):
        # nome longo (ex.: Matheus Igual a Você) reduz a fonte para caber numa linha
        tam = ' style="font-size:30px"' if len(n) > 19 else ''
        return (f'<div class="v"><img src="{m.b64(retrato_ia(n) if ia else retrato(n), "JPEG")}">'
                f'<div class="n"{tam}><span>{html.escape(n)}</span></div></div>')
    cabeca = "<br>" if prox.startswith("o vencedor") else "o cabeça de chave<br>"
    prox_txt = (f'O vencedor enfrenta {cabeca}<b>{html.escape(prox)}</b> nas oitavas'
                if cod[0] == "P" else f'O vencedor é o<br><b>{html.escape(prox)}</b>' if cod[0] == "F"
                else f'O vencedor enfrenta {PROXFASE[cod[0]]}<br><b>{html.escape(prox)}</b>')
    caixa = ('<div class="enq g">ENQUETE</div>' if guias else '<div class="enq"></div>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{m.css()}
.s{{background:#0a0a0a}}
.sombra-topo,.sombra-base{{display:none}}
.véu{{position:absolute;inset:0;background:linear-gradient(rgba(8,20,52,.74),rgba(8,20,52,.62) 32%,#081534 58%,#060f28)}}
.logo{{left:50%;transform:translateX(-50%);top:120px;width:220px}}
.topo{{position:absolute;left:0;right:0;top:300px;text-align:center;z-index:2}}
.fase{{font-weight:700;font-size:30px;letter-spacing:.32em;text-transform:uppercase}}
.fase b{{color:{AMARELO};font-weight:800}}
.premio{{font-weight:800;font-size:68px;line-height:1.08;margin:18px auto 0;width:960px;text-transform:uppercase;letter-spacing:-.005em}}
.ed{{display:inline-block;margin-top:18px;background:{m.AZUL};padding:6px 26px;font-weight:800;font-size:29px;letter-spacing:.2em}}
.duelo{{position:absolute;left:40px;right:40px;top:560px;display:flex;justify-content:space-between;z-index:2}}
.v{{width:478px;display:flex;flex-direction:column;align-items:center}}
.v img{{width:470px;height:600px;object-fit:cover;display:block;border:4px solid #fff;
  box-shadow:0 18px 40px rgba(0,0,0,.55)}}
.n{{margin-top:-34px;width:470px;white-space:nowrap;text-align:center;font-weight:800;font-size:36px;line-height:1.12;
  text-transform:uppercase;letter-spacing:.01em}}
.n span{{background:{m.AZUL};padding:4px 14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.x{{position:absolute;left:50%;top:790px;transform:translateX(-50%);width:132px;height:132px;border-radius:66px;
  background:{AMARELO};color:#0a1a44;font-weight:900;font-size:74px;line-height:132px;text-align:center;z-index:3;
  box-shadow:0 0 0 8px rgba(8,20,52,.9),0 14px 30px rgba(0,0,0,.5)}}
.chama{{position:absolute;left:0;right:0;top:1300px;text-align:center;font-weight:800;font-size:40px;
  text-transform:uppercase;letter-spacing:.06em;z-index:2}}
.chama b{{color:{AMARELO}}}
.enq{{position:absolute;left:170px;right:170px;top:1365px;height:215px;z-index:2}}
.enq.g{{border:3px dashed rgba(255,255,255,.45);border-radius:28px;display:flex;align-items:center;justify-content:center;
  font-size:32px;letter-spacing:.2em;color:rgba(255,255,255,.55);font-weight:600}}
.rodape{{position:absolute;left:60px;right:60px;top:1605px;text-align:center;font-size:32px;line-height:1.35;
  font-weight:500;z-index:2}}
.rodape b{{font-weight:800}}
.rodape small{{display:block;margin-top:6px;font-size:28px;color:rgba(255,255,255,.75)}}
.siga{{top:1790px}}
</style></head>
<body><div class="s">
<img class="fundo" src="{m.b64(m.fundo_camara(topo=-120), 'JPEG')}">
<div class="véu"></div>
<img class="logo" src="{m.b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="topo">
  <div class="fase">{fase} · <b>Melhores do Ano</b></div>
  <div class="premio">Quem é o vereador mais atuante de 2026?</div>
</div>
<div class="duelo">{lado(a)}{lado(b)}</div>
<div class="x">X</div>
<div class="chama">{"Quem é o campeão?" if cod[0] == "F" else "Quem avança?"} <b>Vote!</b></div>
{caixa}
<div class="rodape">{prox_txt}<small>Enquete aberta por 24h · resultado amanhã às 21h</small></div>
<div class="siga">{m.IG}<span>Siga <b>@folhadebel</b> no Instagram</span></div>
</div><script>document.body.dataset.ok=1</script></body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dia", help="gera todos os duelos do dia, ex.: 1/12")
    ap.add_argument("--duelos", nargs="*", default=[])
    ap.add_argument("--guias", action="store_true", help="também gera versão com a área da enquete marcada")
    ap.add_argument("--ia", action="store_true", help="usa os retratos padronizados por IA (fotos/melhores-do-ano/ia)")
    ap.add_argument("--out", default="stories/melhores-do-ano/duelos")
    a = ap.parse_args()
    cods = a.duelos or [c for c, d in DUELOS.items() if d[0] == a.dia]
    pags = []
    for c in cods:
        suf = "-ia" if a.ia else ""
        pags.append((f"{c.lower()}{suf}", story(c, ia=a.ia)))
        if a.guias: pags.append((f"{c.lower()}{suf}-guias", story(c, guias=True, ia=a.ia)))
    for f in m.render(pags, a.out):
        print(f)
