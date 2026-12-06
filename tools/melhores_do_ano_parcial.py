#!/usr/bin/env python3
"""Folha de Bel: story de parcial do Melhores do Ano (1080x1920), todos os duelos do dia numa tela.

Uso (votos como aparecem nas enquetes; porcentagem opcional, senão é calculada):
  python3 tools/melhores_do_ano_parcial.py --hora 23h --proxima "amanhã às 11h" \
      --duelo Q1 323 389 45 55 --duelo Q2 247 299 --out stories/melhores-do-ano/parcial.jpg
"""
import argparse, html, pathlib
import melhores_do_ano as m
from melhores_do_ano_duelos import DUELOS, FASE, retrato_ia

BASE = pathlib.Path(__file__).parent
AMARELO = "#f5b800"


def linha(cod, va, vb, pa=None, pb=None):
    _, a, b, _ = DUELOS[cod]
    tot = va + vb
    pa = pa if pa is not None else round(100 * va / tot)
    pb = pb if pb is not None else 100 - pa
    la, lb = ("lider" if va > vb else ""), ("lider" if vb > va else "")
    w = 100 * va / tot
    def ft(n, cls):
        return f'<img class="ft {cls}" src="{m.b64(retrato_ia(n, 240, 240, rosto_frac=0.5, rosto_cy=0.42), "JPEG")}">'
    return f"""<div class="du">
  <div class="cod">{cod}</div>
  {ft(a, la)}
  <div class="meio">
    <div class="nomes"><span class="{la}">{html.escape(a)}</span><span class="{lb}">{html.escape(b)}</span></div>
    <div class="barra"><div class="ba {la}" style="width:{w:.1f}%"></div><div class="bb {lb}"></div></div>
    <div class="nums"><span class="{la}"><b>{pa}%</b> · {va} votos</span><span class="{lb}">{vb} votos · <b>{pb}%</b></span></div>
  </div>
  {ft(b, lb)}
</div>"""


def story(duelos, hora, proxima, oficial="amanhã às 21h", rotulo="Nova parcial"):
    fase = FASE[duelos[0][0][0]][0]
    linhas = "".join(linha(*d) for d in duelos)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{m.css()}
.s{{background:#0a0a0a}}
.sombra-topo,.sombra-base{{display:none}}
.véu{{position:absolute;inset:0;background:linear-gradient(rgba(8,20,52,.84),rgba(8,20,52,.78) 25%,#081534 45%,#060f28)}}
.logo{{left:50%;transform:translateX(-50%);top:100px;width:190px}}
.topo{{position:absolute;left:0;right:0;top:235px;text-align:center;z-index:2}}
.fase{{font-weight:700;font-size:28px;letter-spacing:.3em;text-transform:uppercase}}
.fase b{{color:{AMARELO};font-weight:800}}
.tit{{margin-top:34px;font-weight:900;font-size:96px;line-height:1;text-transform:uppercase}}
.tit span{{background:{m.AZUL};padding:4px 26px}}
.hora{{margin-top:30px;font-weight:700;font-size:34px;letter-spacing:.06em}}
.hora b{{color:{AMARELO}}}
.lista{{position:absolute;left:44px;right:44px;top:545px;z-index:2;display:flex;flex-direction:column;gap:30px}}
.du{{position:relative;display:flex;align-items:center;gap:22px;background:rgba(255,255,255,.06);
  border:2px solid rgba(255,255,255,.12);border-radius:26px;padding:26px 22px 22px}}
.cod{{position:absolute;left:50%;top:-20px;transform:translateX(-50%);background:{AMARELO};color:#0a1a44;font-weight:900;
  font-size:26px;letter-spacing:.14em;padding:4px 18px;border-radius:8px}}
.ft{{width:150px;height:150px;border-radius:75px;object-fit:cover;border:5px solid rgba(255,255,255,.35);flex:none}}
.ft.lider{{border-color:{AMARELO}}}
.meio{{flex:1;min-width:0}}
.nomes,.nums{{display:flex;justify-content:space-between;gap:12px}}
.nomes span{{font-weight:800;font-size:31px;text-transform:uppercase;white-space:nowrap;color:rgba(255,255,255,.8)}}
.nomes span.lider{{color:#fff}}
.barra{{display:flex;height:34px;border-radius:17px;overflow:hidden;margin:14px 0 12px;background:rgba(255,255,255,.15)}}
.ba,.bb{{height:100%;background:rgba(255,255,255,.35)}}
.bb{{flex:1}}
.ba.lider,.bb.lider{{background:{AMARELO}}}
.ba{{border-right:4px solid #081534}}
.nums span{{font-size:28px;color:rgba(255,255,255,.75);white-space:nowrap}}
.nums span.lider{{color:#fff}}
.nums b{{font-weight:900;font-size:34px}}
.nums span.lider b{{color:{AMARELO}}}
.rodape{{position:absolute;left:60px;right:60px;top:1545px;text-align:center;z-index:2}}
.prox{{display:inline-block;background:{AMARELO};color:#0a1a44;font-weight:900;font-size:40px;padding:10px 30px;
  text-transform:uppercase;letter-spacing:.04em}}
.of{{margin-top:18px;font-weight:700;font-size:32px}}
.of b{{color:{AMARELO}}}
.obs{{margin-top:12px;font-size:25px;color:rgba(255,255,255,.7);line-height:1.35}}
.siga{{top:1845px}}
</style></head>
<body><div class="s">
<img class="fundo" src="{m.b64(m.fundo_camara(topo=-120), 'JPEG')}">
<div class="véu"></div>
<img class="logo" src="{m.b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="topo">
  <div class="fase">{html.escape(fase)} · <b>Melhores do Ano</b></div>
  <div class="tit"><span>Parcial</span></div>
  <div class="hora">Votos até <b>{html.escape(hora)}</b></div>
</div>
<div class="lista">{linhas}</div>
<div class="rodape">
  {f'<div class="prox">{html.escape(rotulo)} {html.escape(proxima)}</div>' if proxima else ''}
  <div class="of">Resultado oficial <b>{html.escape(oficial)}</b></div>
  <div class="obs">Parcial sujeita à remoção de votos inválidos.<br>Só vale o voto de quem segue a @folhadebel.</div>
</div>
<div class="siga">{m.IG}<span>Siga <b>@folhadebel</b> no Instagram</span></div>
</div><script>document.body.dataset.ok=1</script></body></html>"""


def story_duelo(cod, va, vb, pa=None, pb=None, hora=""):
    """Uma tela por duelo (para o vídeo da parcial): retratos grandes, porcentagens e votos."""
    _, a, b, _ = DUELOS[cod]
    tot = va + vb
    pa = pa if pa is not None else round(100 * va / tot)
    pb = pb if pb is not None else 100 - pa
    la, lb = ("lider" if va > vb else ""), ("lider" if vb > va else "")
    def lado(n, p, v, cls):
        return (f'<div class="v {cls}"><img src="{m.b64(retrato_ia(n, 470, 600), "JPEG")}">'
                f'<div class="n"><span>{html.escape(n)}</span></div>'
                f'<div class="p">{p}%</div><div class="vt">{v} votos</div></div>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{m.css()}
.s{{background:#0a0a0a}}
.sombra-topo,.sombra-base{{display:none}}
.véu{{position:absolute;inset:0;background:linear-gradient(rgba(8,20,52,.80),rgba(8,20,52,.70) 30%,#081534 55%,#060f28)}}
.logo{{left:50%;transform:translateX(-50%);top:110px;width:200px}}
.topo{{position:absolute;left:0;right:0;top:280px;text-align:center;z-index:2}}
.fase{{font-weight:700;font-size:30px;letter-spacing:.3em;text-transform:uppercase}}
.fase b{{color:{AMARELO};font-weight:800}}
.cod{{display:inline-block;margin-top:24px;background:{AMARELO};color:#0a1a44;font-weight:900;font-size:40px;
  letter-spacing:.14em;padding:6px 26px;border-radius:10px}}
.duelo{{position:absolute;left:40px;right:40px;top:470px;display:flex;justify-content:space-between;z-index:2}}
.v{{width:478px;display:flex;flex-direction:column;align-items:center}}
.v img{{width:470px;height:600px;object-fit:cover;display:block;border:5px solid rgba(255,255,255,.5);
  box-shadow:0 18px 40px rgba(0,0,0,.55)}}
.v.lider img{{border-color:{AMARELO}}}
.n{{margin-top:-34px;width:470px;white-space:nowrap;text-align:center;font-weight:800;font-size:36px;text-transform:uppercase}}
.n span{{background:{m.AZUL};padding:4px 14px}}
.p{{margin-top:34px;font-weight:900;font-size:150px;line-height:1;color:rgba(255,255,255,.75)}}
.v.lider .p{{color:{AMARELO}}}
.vt{{margin-top:10px;font-weight:600;font-size:40px;color:rgba(255,255,255,.8)}}
.v.lider .vt{{color:#fff}}
.x{{position:absolute;left:50%;top:700px;transform:translateX(-50%);width:132px;height:132px;border-radius:66px;
  background:{AMARELO};color:#0a1a44;font-weight:900;font-size:74px;line-height:132px;text-align:center;z-index:3;
  box-shadow:0 0 0 8px rgba(8,20,52,.9),0 14px 30px rgba(0,0,0,.5)}}
.barra{{position:absolute;left:80px;right:80px;top:1500px;display:flex;height:48px;border-radius:24px;overflow:hidden;
  background:rgba(255,255,255,.15);z-index:2}}
.ba,.bb{{height:100%;background:rgba(255,255,255,.35)}}
.bb{{flex:1}}
.ba{{border-right:6px solid #081534}}
.ba.lider,.bb.lider{{background:{AMARELO}}}
.hora{{position:absolute;left:0;right:0;top:1600px;text-align:center;font-weight:700;font-size:34px;z-index:2}}
.hora b{{color:{AMARELO}}}
.siga{{top:1800px}}
</style></head>
<body><div class="s">
<img class="fundo" src="{m.b64(m.fundo_camara(topo=-120), 'JPEG')}">
<div class="véu"></div>
<img class="logo" src="{m.b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="topo"><div class="fase">Parcial · <b>{html.escape(FASE[cod[0]][0])}</b></div><div class="cod">{cod}</div></div>
<div class="duelo">{lado(a, pa, va, la)}{lado(b, pb, vb, lb)}</div>
<div class="x">X</div>
<div class="barra"><div class="ba {la}" style="width:{100*va/tot:.1f}%"></div><div class="bb {lb}"></div></div>
<div class="hora">Votos até <b>{html.escape(hora)}</b></div>
<div class="siga">{m.IG}<span>Siga <b>@folhadebel</b> no Instagram</span></div>
</div><script>document.body.dataset.ok=1</script></body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--duelo", nargs="+", action="append", required=True, help="COD votosA votosB [pctA pctB]")
    ap.add_argument("--hora", required=True); ap.add_argument("--proxima", default="amanhã às 11h")
    ap.add_argument("--oficial", default="amanhã às 21h")
    ap.add_argument("--rotulo", default="Nova parcial")
    ap.add_argument("--out", required=True)
    ap.add_argument("--telas", action="store_true", help="também gera uma tela por duelo (para o vídeo)")
    a = ap.parse_args()
    ds = [(d[0], *map(int, d[1:])) for d in a.duelo]
    out = pathlib.Path(a.out)
    pags = [(out.stem, story(ds, a.hora, a.proxima, a.oficial, a.rotulo))]
    if a.telas:
        pags += [(f"{out.stem}-{d[0].lower()}", story_duelo(*d, hora=a.hora)) for d in ds]
    for f in m.render(pags, out.parent):
        print(f)
