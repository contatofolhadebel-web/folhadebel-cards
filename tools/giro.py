#!/usr/bin/env python3
"""Folha de Belford Roxo: modelo GIRO DE NOTÍCIAS para Story (1080x1920).

Uma notícia por tela, no mesmo layout do card de feed (card_feed.py): foto com listras
diagonais escuras e degradê castanho só na base, logo no topo, marca d'água, tag com traço,
título em caixa alta com faixa azul atrás de cada linha (sem sombra) e a assinatura
"Siga @folhadebel no Instagram". Acrescenta o selo "GIRO DE NOTÍCIAS" com contador (1/3...),
um resumo curto e os pontinhos de progresso. Sem caixa para adesivo de link.
Topo (até ~250 px) e base (últimos ~200 px) ficam livres para a interface do Instagram.

Uso:
  python3 giro.py --foto foto.jpg --n 1 --total 3 --tag "BELFORD ROXO" \
      --titulo "..." --resumo "..." --out stories/giro-1.jpg [--foco-x 0.5] [--foco 0.35]
Sem --foto, o fundo é um degradê azul da marca (para notícia de serviço sem imagem).
"""
import argparse, html, pathlib
from PIL import Image, ImageOps

from story import BASE, W, H, b64

AZUL_FAIXA = "rgb(74,114,191)"   # faixa atrás do título (igual ao feed)
AZUL = "#1967f7"                 # azul da marca (selo do giro)


def cobrir(foto, fx=0.5, fy=0.35):
    """Só recorta a foto para o quadro, sem filtro de cor (como no feed)."""
    im = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * fx); y = int((im.height - H) * fy)
    return im.crop((x, y, x + W, y + H))


def fundo_marca():
    import numpy as np
    y = np.linspace(0, 1, H)[:, None, None]
    topo, base = np.array([25, 103, 247]), np.array([8, 20, 48])
    a = (topo * (1 - y) ** 1.6 + base * (1 - (1 - y) ** 1.6)) * np.ones((H, W, 1))
    return Image.fromarray(a.astype("uint8"))


def html_giro(fundo, n, total, tag, titulo, resumo):
    fonts = "".join(
        f"@font-face{{font-family:Saira;src:url('{(BASE/'fonts'/f'Saira-{nome}.ttf').as_uri()}');font-weight:{w}}}"
        for nome, w in [("Regular", 400), ("Medium", 500), ("Bold", 700), ("ExtraBold", 800)])
    pontos = "".join(f'<i class="{"on" if i == n else ""}"></i>' for i in range(1, total + 1))
    ig = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2">'
          '<rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.3"/>'
          '<circle cx="17.6" cy="6.4" r="1.1" fill="#fff" stroke="none"/></svg>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#221a14;font-family:Saira,sans-serif;color:#fff}}
.s{{position:relative;width:{W}px;height:{H}px;overflow:hidden}}
.fundo{{position:absolute;inset:0;width:100%;height:100%}}
.listras{{position:absolute;inset:0;background:repeating-linear-gradient(45deg,rgba(0,0,0,.10) 0 3px,transparent 3px 12px)}}
.sombra-topo{{position:absolute;inset:0 0 auto 0;height:400px;background:linear-gradient(rgba(0,0,0,.40),rgba(0,0,0,0))}}
.sombra-base{{position:absolute;inset:auto 0 0 0;height:1150px;background:linear-gradient(rgba(34,26,20,0) 0%,rgba(34,26,20,.34) 28%,rgba(34,26,20,.72) 52%,rgba(34,26,20,.92) 72%,rgba(34,26,20,.96) 100%)}}
.logo{{position:absolute;left:64px;top:150px;width:230px}}
.selo{{position:absolute;right:64px;top:162px;display:flex;align-items:stretch;font-weight:800;font-size:28px;letter-spacing:.08em;line-height:1}}
.selo span{{background:{AZUL};padding:15px 20px 16px}}
.selo b{{background:#fff;color:{AZUL};padding:15px 18px 16px;font-weight:800}}
.marca{{position:absolute;left:0;right:0;top:700px;height:24px;background:url('{b64(BASE/'assets'/'marca-dagua.png')}') left center/auto 24px repeat-x}}
.conteudo{{position:absolute;left:64px;right:64px;bottom:360px}}
.tag{{display:flex;align-items:center;gap:22px;font-weight:700;font-size:28px;letter-spacing:.14em;text-transform:uppercase;margin-bottom:44px}}
.tag::after{{content:"";width:72px;height:3px;background:#fff;flex:none}}
.titulo{{font-weight:800;font-size:80px;line-height:1.26;text-transform:uppercase;letter-spacing:-.005em}}
.titulo span{{background:{AZUL_FAIXA};padding:.02em .15em .03em;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.resumo{{margin-top:38px;font-weight:500;font-size:36px;line-height:1.3;color:rgba(255,255,255,.94)}}
.assinatura{{position:absolute;left:0;right:0;bottom:250px;display:flex;align-items:center;justify-content:center;gap:16px;font-size:31px;font-style:italic}}
.assinatura b{{font-weight:700}}
.assinatura svg{{width:38px;height:38px;flex:none}}
.pontos{{position:absolute;left:0;right:0;bottom:205px;display:flex;justify-content:center;gap:12px}}
.pontos i{{width:14px;height:14px;border-radius:50%;background:rgba(255,255,255,.35)}}
.pontos i.on{{background:#fff;width:40px;border-radius:7px}}
</style></head><body><div class="s">
<img class="fundo" src="{fundo}">
<div class="listras"></div><div class="sombra-topo"></div><div class="sombra-base"></div>
<div class="marca"></div>
<img class="logo" src="{b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="selo"><span>GIRO DE NOTÍCIAS</span><b>{n}/{total}</b></div>
<div class="conteudo" id="c">
  {'<div class="tag">'+html.escape(tag)+'</div>' if tag else ''}
  <div class="titulo" id="t"><span>{html.escape(titulo)}</span></div>
  {'<div class="resumo" id="r">'+html.escape(resumo)+'</div>' if resumo else ''}
</div>
<div class="assinatura">{ig}<span>Siga <b>@folhadebel</b> no Instagram</span></div>
<div class="pontos">{pontos}</div>
</div><script>
// o bloco de texto não pode subir além de y=760 (logo abaixo da marca d'água)
const c=document.getElementById('c'),t=document.getElementById('t'),r=document.getElementById('r');
let s=80,rs=36;
while(c.getBoundingClientRect().top<760&&s>58){{s-=2;t.style.fontSize=s+'px'}}
while(r&&c.getBoundingClientRect().top<760&&rs>30){{rs-=1;r.style.fontSize=rs+'px'}}
document.body.dataset.ok=1;
</script></body></html>"""


def render(foto, n, total, tag, titulo, resumo, out, fx=0.5, fy=0.35):
    from playwright.sync_api import sync_playwright
    fundo = cobrir(foto, fx, fy) if foto else fundo_marca()
    page = html_giro(b64(fundo, "JPEG"), n, total, tag, titulo, resumo)
    (BASE / "out").mkdir(exist_ok=True)
    tmp = BASE / "out" / "_giro.html"; tmp.write_text(page, encoding="utf-8")
    png = pathlib.Path(out).with_suffix(".png")
    exe = pathlib.Path("/opt/pw-browsers/chromium")
    with sync_playwright() as p:
        b = p.chromium.launch(**({"executable_path": str(exe)} if exe.exists() else {}))
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(tmp.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(png), type="png"); b.close()
    if pathlib.Path(out).suffix.lower() in (".jpg", ".jpeg"):
        Image.open(png).convert("RGB").save(out, quality=92); png.unlink()
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Story GIRO DE NOTÍCIAS da Folha de Bel")
    ap.add_argument("--foto", default=None, help="opcional; sem foto usa degradê da marca")
    ap.add_argument("--n", type=int, required=True, help="posição da tela no giro (1, 2, 3...)")
    ap.add_argument("--total", type=int, required=True, help="total de telas do giro")
    ap.add_argument("--tag", default="")
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--resumo", default="", help="1 a 3 linhas curtas")
    ap.add_argument("--out", default="giro.jpg")
    ap.add_argument("--foco-x", type=float, default=0.5); ap.add_argument("--foco", type=float, default=0.35)
    a = ap.parse_args()
    print(render(a.foto, a.n, a.total, a.tag, a.titulo, a.resumo, a.out, a.foco_x, a.foco))
