#!/usr/bin/env python3
"""Folha de Bel: card só de texto (1080x1350, feed 4:5).

Fundo no castanho escuro do degradê do card estático, bem suave, com as listras diagonais, "FOLHA" vazado gigante saindo
pelas bordas, título centralizado e assinatura "Siga @folhadebel no Instagram".

Uso:
  python3 tools/card_texto.py --titulo "Texto do card" --out cards/saida.png
  --destaque "R$ 10 bilhões"   trecho do título em vermelho (opcional)
  --vazado "FOLHA"             palavra do fundo (padrão FOLHA)
"""
import argparse, base64, html, pathlib

BASE = pathlib.Path(__file__).parent
W, H = 1080, 1350


def b64(path):
    return "data:image/png;base64," + base64.b64encode(pathlib.Path(path).read_bytes()).decode()


def html_card(titulo, destaque="", vazado="FOLHA"):
    fonts = "".join(
        f"@font-face{{font-family:Saira;src:url('{(BASE/'fonts'/f'Saira-{n}.ttf').as_uri()}');font-weight:{w}}}"
        for n, w in [("Regular", 400), ("Bold", 700), ("ExtraBold", 800), ("Black", 900)])
    t = html.escape(titulo)
    if destaque and html.escape(destaque) in t:
        d = html.escape(destaque)
        t = t.replace(d, f'<span class="dest">{d}</span>', 1)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#120e0b;font-family:Saira,sans-serif;color:#fff}}
.card{{position:relative;width:{W}px;height:{H}px;overflow:hidden;
  background:
    repeating-linear-gradient(-45deg,rgba(0,0,0,.10) 0 3px,rgba(0,0,0,0) 3px 12px),
    radial-gradient(110% 55% at 50% 0%,rgba(92,72,56,.45) 0%,rgba(62,48,38,.18) 50%,rgba(34,26,20,0) 80%),
    linear-gradient(180deg,#2a211a 0%,#1e1813 45%,#16110d 100%)}}
.vazado{{position:absolute;left:-30px;top:50%;font-weight:900;font-size:720px;line-height:1;letter-spacing:-.03em;
  white-space:nowrap;color:transparent;-webkit-text-stroke:4px rgba(255,236,215,.16);transform:translateY(-54%)}}
.logo{{position:absolute;left:50%;top:70px;width:230px;transform:translateX(-50%)}}
.conteudo{{position:absolute;left:84px;right:84px;top:50%;transform:translateY(-50%);text-align:center}}
.titulo{{font-weight:800;font-size:84px;line-height:1.08;letter-spacing:-.012em;text-shadow:0 4px 28px rgba(0,0,0,.45)}}
.dest{{color:#ea1c34}}
.siga{{display:flex;align-items:center;justify-content:center;gap:14px;margin-top:70px;font-size:30px;font-style:italic;
  font-weight:400;color:rgba(255,255,255,.62)}}
.siga b{{font-weight:700;color:rgba(255,255,255,.85)}}
.ig{{width:34px;height:34px;flex:none}}
</style></head><body><div class="card">
<div class="vazado">{html.escape(vazado)}</div>
<img class="logo" src="{b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="conteudo">
  <div class="titulo" id="t">{t}</div>
  <div class="siga">
    <svg class="ig" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,.7)" stroke-width="1.8"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.3"/><circle cx="17.6" cy="6.4" r="1.1" fill="rgba(255,255,255,.7)" stroke="none"/></svg>
    <span>Siga <b>@folhadebel</b> no Instagram</span></div>
</div></div>
<script>
const t=document.getElementById('t');let s=84;
const linhas=()=>Math.round(t.getBoundingClientRect().height/(s*1.08));
while(linhas()>6&&s>56){{s-=2;t.style.fontSize=s+'px'}}
document.body.dataset.ok=1;
</script></body></html>"""


NODE_SHOT = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:%d,height:%d}});await p.goto(process.argv[1]);
await p.waitForSelector('body[data-ok]');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:process.argv[2]});await b.close();})();""" % (W, H)


def render(titulo, out, destaque="", vazado="FOLHA"):
    (BASE / "out").mkdir(exist_ok=True)
    tmp = BASE / "out" / "_card_texto.html"
    tmp.write_text(html_card(titulo, destaque, vazado), encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:  # sem o pacote Python: usa o Playwright do Node
        import subprocess
        subprocess.run(["node", "-e", NODE_SHOT, tmp.as_uri(), str(pathlib.Path(out).resolve())], check=True)
        return out
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(tmp.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(out), type="png"); b.close()
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--destaque", default="")
    ap.add_argument("--vazado", default="FOLHA")
    ap.add_argument("--out", default="card_texto.png")
    a = ap.parse_args()
    render(a.titulo, a.out, a.destaque, a.vazado)
