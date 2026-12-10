#!/usr/bin/env python3
"""Folha de Bel: carrossel de marca (números do perfil), 1080x1350.

Uso: python3 tools/carrossel_marca.py --out cards/marca/2026-12-09
"""
import argparse, html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import melhores_do_ano as m
from PIL import Image

W, H = 1080, 1350
AMARELO = "#f5b800"
LOGO = m.BASE / "assets" / "logo-folha-belford-roxo.png"

PAGINAS = [
    ("01-capa", "capa", {"kicker": "Folha de Bel", "titulo": "A Folha de Bel<br>não para de <em>crescer</em>",
                         "sub": "Os números das últimas 72 horas"}),
    ("02-seguidores", "num", {"num": "+6 mil", "txt": "novos seguidores<br>em apenas <b>72 horas</b>"}),
    ("03-interacoes", "num", {"num": "+15 mil", "txt": "interações<br>nos nossos <b>stories</b>"}),
    ("04-obrigado", "fim", {"titulo": "Obrigado,<br><em>Belford Roxo!</em>",
                            "sub": "Notícia da cidade, com credibilidade,<br>todos os dias."}),
]


def doc(i, tipo, d, total, fundo):
    dots = "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(1, total + 1))
    if tipo == "capa":
        corpo = f"""<div class="meio"><div class="kick">{d['kicker']}</div><h1>{d['titulo']}</h1>
<div class="sub">{d['sub']}</div><div class="arraste">Arraste para o lado &rarr;</div></div>"""
    elif tipo == "num":
        corpo = f"""<div class="meio"><div class="num">{html.escape(d['num'])}</div><div class="txt">{d['txt']}</div></div>"""
    else:
        corpo = f"""<div class="meio"><h1>{d['titulo']}</h1><div class="sub">{d['sub']}</div>
<div class="cta">{m.IG}<span>Siga <b>@folhadebel</b><br>e ative as notificações</span></div></div>"""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{m.css()}
body{{width:{W}px;height:{H}px}} .s{{width:{W}px;height:{H}px}}
.fundo{{object-fit:cover;object-position:top}}
.vel{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(25,103,247,.28),rgba(8,14,34,.0) 60%),
  linear-gradient(rgba(6,12,30,.55),rgba(6,12,30,.82) 45%,rgba(4,8,20,.97))}}
.logo{{left:50%;transform:translateX(-50%);top:70px;width:250px}}
.meio{{position:absolute;left:80px;right:80px;top:0;bottom:120px;display:flex;flex-direction:column;
  justify-content:center;align-items:center;text-align:center;z-index:2}}
.kick{{font-weight:800;font-size:30px;letter-spacing:.2em;text-transform:uppercase;background:{m.AZUL};padding:6px 24px;margin-bottom:34px}}
h1{{font-weight:900;font-size:96px;line-height:1.05;text-transform:uppercase}}
h1 em{{font-style:normal;color:{AMARELO}}}
.sub{{margin-top:34px;font-size:40px;font-weight:500;line-height:1.3;opacity:.92}}
.arraste{{margin-top:60px;font-size:30px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:{AMARELO}}}
.num{{font-weight:900;font-size:250px;line-height:1;color:{AMARELO};text-transform:uppercase;letter-spacing:-.02em;
  text-shadow:0 8px 40px rgba(245,184,0,.25)}}
.txt{{margin-top:30px;font-size:62px;font-weight:600;line-height:1.15;text-transform:uppercase}}
.txt b{{color:#fff;background:{m.AZUL};padding:0 14px;font-weight:800}}
.cta{{margin-top:60px;display:flex;align-items:center;gap:22px;text-align:left;font-size:38px;line-height:1.25;
  border:3px solid {AMARELO};padding:22px 34px;border-radius:18px}}
.cta svg{{width:64px;height:64px;flex:none}} .cta b{{color:{AMARELO};font-weight:800}}
.dots{{top:auto;bottom:60px}}
</style></head><body><div class="s">
<img class="fundo" src="{m.b64(fundo, 'JPEG')}"><div class="vel"></div>
<img class="logo" src="{m.b64(LOGO)}">{corpo}<div class="dots">{dots}</div>
</div><script>document.body.dataset.ok=1</script></body></html>"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="cards/marca")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    fundo = m.fundo_camara(topo=-60).crop((0, 0, W, H))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = m._abrir(p); pg = b.new_page(viewport={"width": W, "height": H})
        for i, (nome, tipo, d) in enumerate(PAGINAS, 1):
            tmp = out / f"_{nome}.html"; tmp.write_text(doc(i, tipo, d, len(PAGINAS), fundo), encoding="utf-8")
            pg.goto(tmp.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
            png = out / f"{nome}.png"; pg.screenshot(path=str(png)); tmp.unlink()
            Image.open(png).convert("RGB").save(out / f"{nome}.jpg", quality=92); png.unlink()
            print(out / f"{nome}.jpg")
        b.close()


if __name__ == "__main__":
    main()
