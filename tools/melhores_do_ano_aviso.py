#!/usr/bin/env python3
"""Folha de Bel: story de aviso do Melhores do Ano (1080x1920), no visual dos stories de duelo.

Uso:
  python3 tools/melhores_do_ano_aviso.py --out stories/melhores-do-ano
"""
import argparse, pathlib
import melhores_do_ano as m

BASE = pathlib.Path(__file__).parent
AMARELO = "#f5b800"


def story():
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{m.css()}
.s{{background:#0a0a0a}}
.sombra-topo,.sombra-base{{display:none}}
.véu{{position:absolute;inset:0;background:linear-gradient(rgba(8,20,52,.80),rgba(8,20,52,.72) 30%,#081534 55%,#060f28)}}
.logo{{left:50%;transform:translateX(-50%);top:120px;width:220px}}
.topo{{position:absolute;left:0;right:0;top:300px;text-align:center;z-index:2}}
.fase{{font-weight:700;font-size:30px;letter-spacing:.32em;text-transform:uppercase}}
.fase b{{color:{AMARELO};font-weight:800}}
.alerta{{position:absolute;left:50%;top:430px;transform:translateX(-50%);width:200px;height:200px;border-radius:100px;
  background:{AMARELO};color:#0a1a44;font-weight:900;font-size:150px;line-height:200px;text-align:center;z-index:3;
  box-shadow:0 0 0 12px rgba(245,184,0,.22),0 18px 40px rgba(0,0,0,.5)}}
.tag{{position:absolute;left:0;right:0;top:690px;text-align:center;z-index:2}}
.tag span{{display:inline-block;background:{AMARELO};color:#0a1a44;padding:10px 34px;font-weight:900;font-size:44px;
  letter-spacing:.16em;text-transform:uppercase}}
.tit{{position:absolute;left:70px;right:70px;top:830px;text-align:center;font-weight:800;font-size:76px;line-height:1.12;
  text-transform:uppercase;z-index:2}}
.tit span{{background:{m.AZUL};padding:2px 16px;box-decoration-break:clone;-webkit-box-decoration-break:clone;line-height:1.3}}
.txt{{position:absolute;left:90px;right:90px;top:1200px;text-align:center;font-size:44px;line-height:1.36;font-weight:500;z-index:2}}
.txt b{{font-weight:800;color:{AMARELO}}}
.chama{{position:absolute;left:90px;right:90px;top:1500px;text-align:center;font-weight:800;font-size:42px;line-height:1.3;
  text-transform:uppercase;letter-spacing:.04em;z-index:2}}
.chama b{{color:{AMARELO}}}
.siga{{top:1790px}}
</style></head>
<body><div class="s">
<img class="fundo" src="{m.b64(m.fundo_camara(topo=-120), 'JPEG')}">
<div class="véu"></div>
<img class="logo" src="{m.b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="topo"><div class="fase">Vereador do Ano · <b>Melhores do Ano</b></div></div>
<div class="alerta">!</div>
<div class="tag"><span>Aviso importante</span></div>
<div class="tit"><span>Só vale o voto de quem segue a @folhadebel</span></div>
<div class="txt">Para evitar <b>bots e robôs</b> que prejudicam a votação, só serão aceitos os votos de quem estiver <b>seguindo a nossa conta</b>.</div>
<div class="chama">Ainda não segue?<br><b>Siga agora e vote!</b></div>
<div class="siga">{m.IG}<span>Siga <b>@folhadebel</b> no Instagram</span></div>
</div><script>document.body.dataset.ok=1</script></body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="stories/melhores-do-ano")
    a = ap.parse_args()
    for f in m.render([("06-aviso-so-seguidores", story())], a.out):
        print(f)
