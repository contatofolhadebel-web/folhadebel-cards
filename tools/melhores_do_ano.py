#!/usr/bin/env python3
"""Folha de Bel: stories do Melhores do Ano (Vereador do Ano), 1080x1920.

Gera a sequência de stories de abertura: explicação, os classificados direto
e como funcionam as próximas fases.

Uso:
  python3 tools/melhores_do_ano.py --fotos fotos/melhores-do-ano --out stories/melhores-do-ano
"""
import argparse, base64, html, io, pathlib
from PIL import Image, ImageOps

BASE = pathlib.Path(__file__).parent
W, H = 1080, 1920

CLASSIFICADOS = [  # (nome no card, arquivo da foto oficial da Câmara/SAPL)
    ("Telminho", "telminho.jpg"),
    ("Sidney Canella", "sidney-canella.jpg"),
    ("Ribeiro", "ribeiro.jpg"),
    ("Regina do Valtinho", "regina-do-valtinho.jpg"),
    ("Dudinho Menezes", "dudinho-menezes.jpg"),
    ("André Feijão", "andre-feijao.jpg"),
    ("Igo Menezes", "igo-menezes.jpg"),
]


def b64(p_or_img, fmt="PNG"):
    if isinstance(p_or_img, Image.Image):
        buf = io.BytesIO(); p_or_img.save(buf, fmt, quality=90); data = buf.getvalue()
    else:
        data = pathlib.Path(p_or_img).read_bytes()
    return f"data:image/{'jpeg' if fmt == 'JPEG' else 'png'};base64," + base64.b64encode(data).decode()


def retrato(foto, w=440, h=560):
    """Recorta o retrato oficial sem a plaquinha de nome (parte de baixo)."""
    im = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    y0, y1 = int(im.height * 0.035), int(im.height * 0.765)
    im = im.crop((0, y0, im.width, y1))
    return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.15))


def css():
    fonts = "".join(
        f"@font-face{{font-family:Saira;src:url('{(BASE/'fonts'/f'Saira-{n}.ttf').as_uri()}');font-weight:{w}}}"
        for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800), ("Black", 900)])
    return fonts + f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#0a0a0a;font-family:Saira,sans-serif;color:#fff}}
.s{{position:relative;width:{W}px;height:{H}px;overflow:hidden;
  background:radial-gradient(900px 700px at 85% 8%,rgba(25,103,247,.38),transparent 70%),
             radial-gradient(800px 700px at 0% 100%,rgba(245,184,0,.16),transparent 70%),#0a0a0a}}
.logo{{position:absolute;left:72px;top:150px;width:200px;z-index:5}}
.marca{{position:absolute;left:0;right:0;height:24px;opacity:.55;
  background:url('{b64(BASE/'assets'/'marca-dagua.png')}') left center/auto 24px repeat-x}}
.selo{{display:inline-flex;align-items:center;gap:14px;padding:10px 26px 12px;border-radius:999px;
  background:#f5b800;color:#0a0a0a;font-weight:800;font-size:30px;letter-spacing:.12em;text-transform:uppercase}}
.kicker{{display:flex;align-items:center;gap:20px;font-weight:700;font-size:28px;letter-spacing:.14em;text-transform:uppercase}}
.kicker::after{{content:"";width:80px;height:3px;background:#fff;flex:none}}
h1{{font-weight:900;text-transform:uppercase;line-height:.95;letter-spacing:-.01em}}
.ouro{{color:#f5b800}}
.azul{{color:#5b95ff}}
.site{{position:absolute;left:0;right:0;bottom:250px;display:flex;justify-content:center}}
.site span{{display:inline-block;padding:10px 34px 12px;border-radius:999px;background:#1967f7;font-size:32px;line-height:1}}
.site b{{font-weight:700}}
.siga{{position:absolute;left:0;right:0;bottom:190px;text-align:center;font-size:28px;font-weight:500;opacity:.85}}
"""


def pagina(corpo, extra_css=""):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css()}{extra_css}</style></head>
<body><div class="s">
<img class="logo" src="{b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
{corpo}
<div class="siga">Siga <b>@folhadebel</b> e acompanhe</div>
</div><script>document.body.dataset.ok=1</script></body></html>"""


def story_abertura(fotos):
    mosaico = "".join(f'<img src="{b64(retrato(fotos/f, 360, 460), "JPEG")}">' for _, f in CLASSIFICADOS)
    corpo = f"""
<div class="mosaico">{mosaico}</div>
<div class="veu"></div>
<div class="marca" style="top:600px"></div>
<div class="txt">
  <div class="selo">★ Melhores do Ano 2026</div>
  <h1>Vereador<br><span class="ouro">do Ano</span></h1>
  <p class="lead">Os <b>25 vereadores</b> de Belford Roxo estão na disputa.</p>
  <div class="caixa">
    <p>Na primeira etapa, quem decidiu foi você: a <b>votação popular</b> no nosso post do feed.</p>
    <p>Os <b class="ouro">7 mais votados</b> passam direto para as <b>oitavas de final</b>.</p>
  </div>
  <p class="prox">Veja quem são ➜</p>
</div>"""
    extra = """
.mosaico{position:absolute;left:-40px;right:-40px;top:0;height:1000px;display:grid;
  grid-template-columns:repeat(4,1fr);gap:8px;transform:rotate(-4deg) scale(1.08);opacity:.55;filter:saturate(.8)}
.mosaico img{width:100%;height:480px;object-fit:cover;border-radius:10px}
.veu{position:absolute;inset:0;background:linear-gradient(rgba(10,10,10,.92) 0%,rgba(10,10,10,.8) 13%,rgba(10,10,10,.35) 24%,rgba(10,10,10,.55) 35%,#0a0a0a 52%)}
.txt{position:absolute;left:72px;right:72px;top:760px}
.txt h1{font-size:150px;margin:34px 0 30px}
.lead{font-size:42px;font-weight:500;line-height:1.25;margin-bottom:34px}
.caixa{border-left:6px solid #f5b800;padding:6px 0 6px 30px;display:flex;flex-direction:column;gap:22px}
.caixa p{font-size:38px;line-height:1.28;font-weight:400}
.prox{margin-top:50px;font-size:36px;font-weight:700;letter-spacing:.04em}
"""
    return pagina(corpo, extra)


def story_classificados(fotos):
    cards = "".join(
        f'<div class="c"><img src="{b64(retrato(fotos/f), "JPEG")}"><div class="n">{html.escape(n)}</div></div>'
        for n, f in CLASSIFICADOS)
    corpo = f"""
<div class="topo">
  <div class="selo">★ Melhores do Ano 2026</div>
  <h1>Classificados<br><span class="ouro">direto</span> para<br>as oitavas</h1>
  <p class="sub">Os 7 mais votados pelo público no nosso post do feed</p>
</div>
<div class="grade">{cards}</div>
"""
    extra = """
.topo{position:absolute;left:72px;right:72px;top:300px}
.topo h1{font-size:96px;margin:28px 0 18px}
.sub{font-size:32px;font-weight:500;opacity:.85}
.grade{position:absolute;left:56px;right:56px;top:860px;display:flex;flex-wrap:wrap;justify-content:center;gap:26px 18px}
.c{width:227px;display:flex;flex-direction:column;align-items:center}
.c img{width:227px;height:289px;object-fit:cover;border-radius:16px;border:4px solid #f5b800;box-shadow:0 10px 30px rgba(0,0,0,.5)}
.n{margin-top:12px;font-weight:800;font-size:25px;line-height:1.1;text-transform:uppercase;text-align:center;min-height:56px}
"""
    return pagina(corpo, extra)


def story_fases():
    fases = [
        ("1", "Preliminar", "Os <b>18 vereadores</b> que não passaram direto formam <b>9 duelos</b>. Quem vencer, avança."),
        ("2", "Oitavas de final", "Os <b>7 classificados direto</b> + os <b>9 vencedores</b> da preliminar: <b>16 vereadores</b> em 8 duelos."),
        ("3", "Quartas de final", "<b>8 vereadores</b> em 4 duelos."),
        ("4", "Semifinal", "<b>4 vereadores</b> em 2 duelos."),
        ("★", "Grande final", "<b>2 finalistas</b> e um campeão: o <b class='ouro'>Vereador do Ano</b> de Belford Roxo."),
    ]
    itens = "".join(
        f'<div class="f{" fim" if num == "★" else ""}"><div class="num">{num}</div>'
        f'<div><h2>{t}</h2><p>{d}</p></div></div>' for num, t, d in fases)
    corpo = f"""
<div class="topo">
  <div class="selo">★ Melhores do Ano 2026</div>
  <h1>Como funcionam<br><span class="ouro">as próximas fases</span></h1>
</div>
<div class="lista">{itens}</div>
<div class="voto">Em cada duelo, <b>quem decide é você</b>: o mais votado avança.</div>
"""
    extra = """
.topo{position:absolute;left:72px;right:72px;top:300px}
.topo h1{font-size:84px;margin-top:28px}
.lista{position:absolute;left:72px;right:72px;top:590px;display:flex;flex-direction:column;gap:22px}
.lista::before{content:"";position:absolute;left:39px;top:40px;bottom:60px;width:4px;background:rgba(255,255,255,.18)}
.f{position:relative;display:flex;gap:28px;align-items:flex-start;background:rgba(255,255,255,.06);
  border-radius:20px;padding:22px 26px 24px 0}
.num{flex:none;width:82px;height:82px;margin-left:-2px;border-radius:50%;background:#1967f7;display:flex;align-items:center;
  justify-content:center;font-weight:900;font-size:44px;box-shadow:0 0 0 8px #0a0a0a}
.f h2{font-weight:800;font-size:40px;text-transform:uppercase;line-height:1.05;margin:6px 0 8px}
.f p{font-size:29px;line-height:1.3;opacity:.92}
.fim{background:rgba(245,184,0,.12);border:2px solid rgba(245,184,0,.6)}
.fim .num{background:#f5b800;color:#0a0a0a}
.voto{position:absolute;left:72px;right:72px;bottom:310px;text-align:center;font-size:32px;line-height:1.3}
"""
    return pagina(corpo, extra)


def _abrir(p):
    try:
        return p.chromium.launch()
    except Exception:
        import glob
        exe = sorted(glob.glob("/opt/pw-browsers/chromium*/chrome-linux*/chrome")) or ["/opt/pw-browsers/chromium"]
        return p.chromium.launch(executable_path=exe[-1])


def render(paginas, out):
    from playwright.sync_api import sync_playwright
    out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    feitos = []
    with sync_playwright() as p:
        b = _abrir(p); pg = b.new_page(viewport={"width": W, "height": H})
        for nome, doc in paginas:
            tmp = out / f"_{nome}.html"; tmp.write_text(doc, encoding="utf-8")
            pg.goto(tmp.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
            png = out / f"{nome}.png"; pg.screenshot(path=str(png), type="png"); tmp.unlink()
            jpg = out / f"{nome}.jpg"; Image.open(png).convert("RGB").save(jpg, quality=92); png.unlink()
            feitos.append(jpg)
        b.close()
    return feitos


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fotos", default="fotos/melhores-do-ano")
    ap.add_argument("--out", default="stories/melhores-do-ano")
    a = ap.parse_args()
    fotos = pathlib.Path(a.fotos)
    for f in render([("01-abertura", story_abertura(fotos)), ("02-classificados", story_classificados(fotos)),
                     ("03-fases", story_fases())], a.out):
        print(f)
