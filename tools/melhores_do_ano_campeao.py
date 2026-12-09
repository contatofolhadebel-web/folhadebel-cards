#!/usr/bin/env python3
"""Folha de Bel: story do campeão do Melhores do Ano (1080x1920).

Uso:
  python3 tools/melhores_do_ano_campeao.py --nome Ribeiro --foto fotos/melhores-do-ano/campeao/ribeiro-campeao-a.png \
      --fase "Oitavas:Amigo Binho" --fase "Quartas:Regina do Valtinho" --fase "Semifinal:Sidney Canella" \
      --fase "Final:Dudino Meneses" --out stories/melhores-do-ano/campeao-ribeiro.jpg
"""
import argparse, html, pathlib
from PIL import Image, ImageOps
import melhores_do_ano as m

BASE = pathlib.Path(__file__).parent
AMARELO = "#f5b800"


def story(nome, foto, fases):
    im = ImageOps.fit(Image.open(foto).convert("RGB"), (1080, 1350), centering=(0.5, 0.2))
    chips = "".join(f'<div class="f"><span class="k">{html.escape(f)}</span><span class="v">{html.escape(a)}</span></div>'
                    for f, a in fases)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{m.css()}
.s{{background:#060f28}}
.sombra-topo,.sombra-base{{display:none}}
.foto{{position:absolute;left:0;top:110px;width:1080px;height:1350px;object-fit:cover}}
.véu{{position:absolute;inset:0;background:linear-gradient(#060f28 5%,rgba(6,15,40,0) 16%,rgba(6,15,40,0) 45%,#060f28 70%)}}
.logo{{left:50%;transform:translateX(-50%);top:30px;width:180px}}
.tag{{position:absolute;left:0;right:0;top:1000px;text-align:center;z-index:2}}
.tag span{{display:inline-block;background:{AMARELO};color:#0a1a44;padding:10px 34px;font-weight:900;font-size:44px;letter-spacing:.18em;text-transform:uppercase}}
.tit{{position:absolute;left:60px;right:60px;top:1100px;text-align:center;font-weight:800;font-size:82px;line-height:1.12;text-transform:uppercase;z-index:2}}
.tit span{{background:{m.AZUL};padding:2px 16px;box-decoration-break:clone;-webkit-box-decoration-break:clone;line-height:1.3}}
.sub{{position:absolute;left:0;right:0;top:1340px;text-align:center;font-weight:700;font-size:36px;letter-spacing:.2em;text-transform:uppercase;color:{AMARELO};z-index:2}}
.traj{{position:absolute;left:110px;right:110px;top:1420px;z-index:2;display:flex;flex-direction:column;gap:14px}}
.f{{display:flex;justify-content:space-between;align-items:center;border:2px solid rgba(255,255,255,.18);border-radius:16px;padding:14px 26px;background:rgba(255,255,255,.05)}}
.f .k{{font-weight:800;font-size:28px;letter-spacing:.14em;text-transform:uppercase;color:{AMARELO}}}
.f .v{{font-size:32px;font-weight:600}}
.f .v::before{{content:"venceu ";font-weight:400;opacity:.7}}
.siga{{top:1820px}}
</style></head>
<body><div class="s">
<img class="foto" src="{m.b64(im, 'JPEG')}">
<div class="véu"></div>
<img class="logo" src="{m.b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="tag"><span>🏆 Campeão</span></div>
<div class="tit"><span>{html.escape(nome)} é o Vereador do Ano</span></div>
<div class="sub">Melhores do Ano 2026</div>
<div class="traj">{chips}</div>
<div class="siga">{m.IG}<span>Siga <b>@folhadebel</b> no Instagram</span></div>
</div><script>document.body.dataset.ok=1</script></body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nome", required=True); ap.add_argument("--foto", required=True)
    ap.add_argument("--fase", action="append", default=[], help="Fase:Adversário")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    fases = [tuple(f.split(":", 1)) for f in a.fase]
    for f in m.render([(out.stem, story(a.nome, a.foto, fases))], out.parent):
        print(f)
