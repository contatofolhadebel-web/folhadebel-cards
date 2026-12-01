#!/usr/bin/env python3
"""Folha de Bel: stories do Melhores do Ano (Vereador do Ano), 1080x1920.

Segue o modelo de stories da Folha (o mesmo do "Giro de notícias"): foto em tela cheia
tratada, logo no alto à esquerda, selo azul da série com contador (1/3) à direita,
marca d'água, chapéu com traço, título em CAIXA ALTA com tarja azul por linha,
linha fina, "Siga @folhadebel no Instagram" e bolinhas de página.

Uso:
  python3 tools/melhores_do_ano.py --fotos fotos/melhores-do-ano --out stories/melhores-do-ano
"""
import argparse, base64, glob, html, io, pathlib
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

BASE = pathlib.Path(__file__).parent
W, H = 1080, 1920
SERIE = "Melhores do Ano"
AZUL = "#1967f7"
TARJA = "rgba(52,104,214,.88)"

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


def tratar(im, escuro=0.12, grao=14, desfoque=0):
    """Mesmo tratamento do story.py: contraste, nitidez, escurecer e grão."""
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=60, threshold=2))
    if desfoque: im = im.filter(ImageFilter.GaussianBlur(desfoque))
    a = np.asarray(im).astype(np.float32) * (1 - escuro)
    n = np.random.default_rng(7).normal(0, 1, (im.height, im.width)).astype(np.float32)
    a += n[..., None] * grao * 0.7
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def mosaico(fotos, desfoque=0, escuro=0.12):
    """Fundo em tela cheia com os retratos dos classificados (4 em cima, 3 embaixo)."""
    fundo = Image.new("RGB", (W, H), "#0a0a0a")
    cima, baixo = CLASSIFICADOS[:4], CLASSIFICADOS[4:]
    alt = H // 2
    for linha, y in ((cima, 0), (baixo, alt)):
        lw = W // len(linha)
        for i, (_, f) in enumerate(linha):
            fundo.paste(retrato(fotos / f, lw, alt), (i * lw, y))
    return tratar(fundo, escuro=escuro, desfoque=desfoque)


def css():
    fonts = "".join(
        f"@font-face{{font-family:Saira;src:url('{(BASE/'fonts'/f'Saira-{n}.ttf').as_uri()}');font-weight:{w}{';font-style:'+s if s else ''}}}"
        for n, w, s in [("Regular", 400, ""), ("Medium", 500, ""), ("SemiBold", 600, ""), ("Bold", 700, ""),
                        ("ExtraBold", 800, ""), ("Black", 900, "")])
    return fonts + f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#0a0a0a;font-family:Saira,sans-serif;color:#fff}}
.s{{position:relative;width:{W}px;height:{H}px;overflow:hidden}}
.fundo{{position:absolute;inset:0;width:100%;height:100%}}
.sombra-topo{{position:absolute;inset:0 0 auto 0;height:440px;background:linear-gradient(rgba(0,0,0,.55),rgba(0,0,0,0))}}
.sombra-base{{position:absolute;inset:auto 0 0 0;height:1250px;
  background:linear-gradient(rgba(10,10,10,0) 0%,rgba(10,10,10,.45) 25%,rgba(10,10,10,.78) 50%,rgba(10,10,10,.92) 75%)}}
.logo{{position:absolute;left:64px;top:150px;width:230px;z-index:3}}
.selo{{position:absolute;right:64px;top:162px;display:flex;height:60px;z-index:3;font-weight:800;font-size:28px;
  letter-spacing:.14em;text-transform:uppercase;line-height:60px}}
.selo span{{background:{AZUL};padding:0 22px}}
.selo b{{background:#fff;color:{AZUL};padding:0 18px;font-weight:800;letter-spacing:.06em}}
.marca{{position:absolute;left:0;right:0;top:690px;height:26px;z-index:1;
  background:url('{b64(BASE/'assets'/'marca-dagua.png')}') left center/auto 26px repeat-x}}
.bloco{{position:absolute;left:64px;right:64px;z-index:2}}
.chapeu{{display:flex;align-items:center;gap:22px;font-weight:700;font-size:28px;letter-spacing:.16em;
  text-transform:uppercase;margin-bottom:28px}}
.chapeu::after{{content:"";width:72px;height:3px;background:#fff;flex:none}}
.titulo{{font-weight:800;font-size:84px;line-height:1.19;text-transform:uppercase;letter-spacing:-.005em}}
.titulo span{{background:{TARJA};padding:0 14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.fina{{margin-top:30px;font-size:35px;line-height:1.38;font-weight:500;text-shadow:0 2px 10px rgba(0,0,0,.4)}}
.siga{{position:absolute;left:0;right:0;top:1615px;display:flex;justify-content:center;align-items:center;gap:16px;
  font-size:31px;font-style:italic;z-index:2}}
.siga svg{{width:36px;height:36px;flex:none}}
.siga b{{font-weight:800}}
.dots{{position:absolute;left:0;right:0;top:1700px;display:flex;justify-content:center;gap:12px;z-index:2}}
.dots i{{width:12px;height:12px;border-radius:6px;background:rgba(255,255,255,.55)}}
.dots i.on{{width:40px;background:#fff}}
"""


IG = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/>'
      '<circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1.1" fill="#fff" stroke="none"/></svg>')


def pagina(fundo, n, total, corpo, extra_css="", marca=True):
    dots = "".join(f'<i class="{"on" if i == n else ""}"></i>' for i in range(1, total + 1))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css()}{extra_css}</style></head>
<body><div class="s">
<img class="fundo" src="{b64(fundo, 'JPEG')}">
<div class="sombra-topo"></div><div class="sombra-base"></div>
{'<div class="marca"></div>' if marca else ''}
<img class="logo" src="{b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="selo"><span>{html.escape(SERIE)}</span><b>{n}/{total}</b></div>
{corpo}
<div class="siga">{IG}<span>Siga <b>@folhadebel</b> no Instagram</span></div>
<div class="dots">{dots}</div>
</div><script>document.body.dataset.ok=1</script></body></html>"""


def titulo(txt):
    return f'<div class="titulo"><span>{html.escape(txt)}</span></div>'


TOTAL = 3


CAMARA = BASE.parent / "fotos" / "2026-11-10-camara-belford-roxo.jpg"


def fundo_camara(topo=-250):
    """Fachada da Câmara Municipal no alto, tratada em tom azul escuro, sumindo no preto."""
    ph = ImageOps.exif_transpose(Image.open(CAMARA)).convert("RGB")
    ph = ph.resize((W, round(ph.height * W / ph.width)), Image.LANCZOS)
    ph = ImageEnhance.Color(ph).enhance(0.75).filter(ImageFilter.GaussianBlur(1.6))
    fundo = Image.new("RGB", (W, H), "#0a0a0a"); fundo.paste(ph, (0, topo))
    a = np.asarray(fundo).astype(np.float32)
    tinta = np.array([12, 32, 78], np.float32)  # azul-marinho
    a = a * 0.52 + tinta * 0.30
    return tratar(Image.fromarray(a.clip(0, 255).astype(np.uint8)), escuro=0.0, grao=12)


# foto de grupo: 3 atrás (mais altos e menores) e 4 na frente
GRUPO_FRENTE = [0, 2, 4, 6]   # Telminho, Ribeiro, Dudinho, Igo
GRUPO_ATRAS = [1, 3, 5]       # Sidney, Regina, André


def grupo(fotos):
    rec = fotos / "recorte"
    def img(i, cx, base, alt, z):
        _, f = CLASSIFICADOS[i]
        return (f'<img class="p{" tras" if z == 1 else ""}" style="left:{cx}px;top:{base - alt}px;height:{alt}px;z-index:{z}" '
                f'src="{b64(rec / f.replace(".jpg", ".png"))}">')
    atras = "".join(img(i, 270 * (k + 1), 800, 470, 1) for k, i in enumerate(GRUPO_ATRAS))
    frente = "".join(img(i, 135 + 270 * k, 1070, 500, 2) for k, i in enumerate(GRUPO_FRENTE))
    return f'<div class="grupo"><div class="luz"></div>{atras}{frente}<div class="chao"></div></div>'


def story_abertura(fotos):
    corpo = f"""
{grupo(fotos)}
<div class="bloco" style="top:1000px">
  <div class="chapeu">Política | Vereador do Ano</div>
  {titulo("7 vereadores avançam direto para as oitavas do Vereador do Ano")}
  <p class="fina">Os 25 vereadores de Belford Roxo estão na disputa. Os 7 mais votados pelo público,
  no nosso post do feed, já garantiram vaga.</p>
</div>"""
    extra = """
.sombra-topo{height:330px;background:linear-gradient(rgba(10,10,10,.7),rgba(10,10,10,0))}
.sombra-base{height:1000px;background:linear-gradient(rgba(10,10,10,0) 0%,rgba(10,10,10,.9) 12%,#0a0a0a 22%)}
.grupo{position:absolute;inset:0;z-index:1}
.luz{position:absolute;left:60px;right:60px;top:300px;height:700px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(25,103,247,.55),rgba(25,103,247,0));filter:blur(10px)}
.p{position:absolute;transform:translateX(-50%);filter:drop-shadow(0 14px 26px rgba(0,0,0,.55))}
.tras{-webkit-mask-image:linear-gradient(#000 62%,transparent 92%);mask-image:linear-gradient(#000 62%,transparent 92%)}
.chao{position:absolute;left:0;right:0;top:880px;height:220px;z-index:3;
  background:linear-gradient(rgba(10,10,10,0),rgba(10,10,10,.85) 70%,#0a0a0a)}
.titulo{font-size:76px}
.fina{font-size:31px;margin-top:24px}
"""
    return pagina(fundo_camara(), 1, TOTAL, corpo, extra, marca=False)


def story_classificados(fotos):
    cards = "".join(
        f'<div class="c"><img src="{b64(retrato(fotos/f), "JPEG")}"><div class="n">{html.escape(n)}</div></div>'
        for n, f in CLASSIFICADOS)
    corpo = f"""
<div class="grade">{cards}</div>
<div class="bloco" style="top:1140px">
  <div class="chapeu">Classificados direto</div>
  {titulo("Estes são os 7 mais votados")}
  <p class="fina">Telminho, Sidney Canella, Ribeiro, Regina do Valtinho, Dudinho Menezes, André Feijão
  e Igo Menezes já estão nas oitavas de final.</p>
</div>"""
    extra = f"""
.grade{{position:absolute;left:52px;right:52px;top:300px;display:flex;flex-wrap:wrap;justify-content:center;gap:22px 16px;z-index:2}}
.c{{width:230px;display:flex;flex-direction:column;align-items:center}}
.c img{{width:230px;height:290px;object-fit:cover;display:block;border-bottom:6px solid {AZUL}}}
.n{{margin-top:10px;font-weight:800;font-size:24px;line-height:1.1;text-transform:uppercase;text-align:center;
  letter-spacing:.02em;min-height:54px}}
.sombra-base{{height:1920px;background:linear-gradient(rgba(10,10,10,.55),rgba(10,10,10,.8) 40%,rgba(10,10,10,.93) 70%)}}
"""
    return pagina(mosaico(fotos, desfoque=22, escuro=0.35), 2, TOTAL, corpo, extra, marca=False)


def story_fases(fotos):
    fases = [
        ("1", "Preliminar", "Os 18 vereadores restantes formam 9 duelos. Quem vencer, avança."),
        ("2", "Oitavas de final", "Os 7 classificados direto + os 9 vencedores da preliminar: 16 vereadores."),
        ("3", "Quartas de final", "8 vereadores em 4 duelos."),
        ("4", "Semifinal", "4 vereadores em 2 duelos."),
        ("5", "Grande final", "Os 2 finalistas disputam o título de Vereador do Ano."),
    ]
    itens = "".join(f'<div class="f"><div class="num">{k}</div><div><h2>{t}</h2><p>{d}</p></div></div>'
                    for k, t, d in fases)
    corpo = f"""
<div class="bloco" style="top:330px">
  <div class="chapeu">Próximas fases</div>
  {titulo("Como vai funcionar a disputa")}
</div>
<div class="lista">{itens}</div>"""
    extra = f"""
.lista{{position:absolute;left:64px;right:64px;top:720px;display:flex;flex-direction:column;gap:18px;z-index:2}}
.f{{display:flex;gap:26px;align-items:flex-start;background:rgba(10,10,10,.55);border-left:6px solid {AZUL};padding:20px 24px}}
.num{{flex:none;width:64px;height:64px;background:{AZUL};display:flex;align-items:center;justify-content:center;
  font-weight:900;font-size:38px}}
.f h2{{font-weight:800;font-size:38px;text-transform:uppercase;line-height:1.05;margin:2px 0 6px;letter-spacing:.01em}}
.f p{{font-size:29px;line-height:1.3;font-weight:500}}
.sombra-base{{height:1920px;background:linear-gradient(rgba(10,10,10,.5),rgba(10,10,10,.75) 35%,rgba(10,10,10,.9) 70%)}}
"""
    return pagina(mosaico(fotos, desfoque=22, escuro=0.35), 3, TOTAL, corpo, extra, marca=False)


def _abrir(p):
    try:
        return p.chromium.launch()
    except Exception:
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
                     ("03-fases", story_fases(fotos))], a.out):
        print(f)
