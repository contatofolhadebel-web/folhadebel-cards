#!/usr/bin/env python3
"""Folha de Belford Roxo: arte animada de "documento" para reels (1080x1920), estilo telejornal.

Mostra uma nota, um comentário ou uma resposta como um cartão que entra em perspectiva sobre um
fundo desfocado, com selo de origem no topo, autor, texto e marca-texto animado na frase que a
narração lê. Sai um mp4 (30 fps, com trilha muda) para entrar na montagem.

Uso:
  python3 nota_tv.py spec.json
spec.json = lista de artes:
  [{"out": "arte1.mp4", "dur": 8.4, "fundo": "foto_ou_video.jpg", "fundo_t": 0.5,
    "selo": "INSTAGRAM DA PREFEITA", "credito": "Reprodução/Instagram",
    "cartoes": [{"autor": "Mariana Canella", "verificado": true, "sub": "Prefeita de Belford Roxo",
                 "texto": "Oi, pode ficar tranquila (...)", "marca": "trecho a destacar",
                 "entra": 0.0, "marca_em": 1.2}]}]
Até dois cartões por arte (o segundo entra por baixo do primeiro, que sobe).
"""
import html, json, pathlib, shutil, subprocess, sys
from PIL import Image, ImageFilter, ImageEnhance, ImageOps

BASE = pathlib.Path(__file__).parent
W, H, FPS = 1080, 1920, 30
AZUL = "#1967f7"


def fundo_img(src, t, destino):
    src = pathlib.Path(src)
    if src.suffix.lower() in (".mp4", ".mov", ".m4v"):
        tmp = destino.with_suffix(".src.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(src), "-frames:v", "1", str(tmp)], check=True)
        im = Image.open(tmp); tmp.unlink()
    else:
        im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    s = max(W * 1.15 / im.width, H * 1.15 / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - int(W * 1.15)) // 2; y = (im.height - int(H * 1.15)) // 2
    im = im.crop((x, y, x + int(W * 1.15), y + int(H * 1.15))).filter(ImageFilter.GaussianBlur(28))
    im = ImageEnhance.Brightness(im).enhance(0.55)
    im.save(destino, quality=90)


def cartao_html(c, i):
    texto = html.escape(c["texto"])
    m = c.get("marca")
    if m and m in c["texto"]:
        mm = html.escape(m)
        texto = texto.replace(mm, f'<span class="mk" id="mk{i}">{mm}</span>', 1)
    inicial = html.escape(c["autor"][:1].upper())
    ver = '<svg class="ver" viewBox="0 0 24 24"><path fill="#1d9bf0" d="M12 1.5l2.4 1.8 3-.2 1 2.8 2.6 1.6-.6 2.9 1.4 2.6-2 2.2.1 3-2.9.8-1.5 2.6-2.9-.7-2.6 1.5-2.2-2-3-.1-.8-2.9L.9 15l.7-2.9L.1 9.5l2-2.2-.1-3 2.9-.8L6.4.9l2.9.7z"/><path fill="#fff" d="M10.4 15.6l-3.5-3.5 1.4-1.4 2.1 2.1 5-5 1.4 1.4z"/></svg>' if c.get("verificado") else ""
    sub = f'<div class="sub">{html.escape(c["sub"])}</div>' if c.get("sub") else ""
    return f'''<div class="card" id="c{i}"><div class="cab"><div class="av">{inicial}</div>
<div><div class="nome">{html.escape(c["autor"])}{ver}</div>{sub}</div></div>
<div class="txt">{texto}</div></div>'''


def pagina(arte, fundo):
    fonts = "".join(
        f"@font-face{{font-family:Saira;src:url('{(BASE/'fonts'/f'Saira-{n}.ttf').as_uri()}');font-weight:{w}}}"
        for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)])
    cards = "".join(cartao_html(c, i) for i, c in enumerate(arte["cartoes"]))
    dados = json.dumps([{"entra": c.get("entra", 0.0), "marca_em": c.get("marca_em", 1.0),
                         "marca_dur": c.get("marca_dur", 1.1)} for c in arte["cartoes"]])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:Saira,sans-serif;background:#0b1d4a}}
#bg{{position:absolute;left:-81px;top:-144px;width:{int(W*1.15)}px;height:{int(H*1.15)}px;background:url('{fundo.as_uri()}') center/cover}}
.tint{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(25,103,247,.45),rgba(11,29,74,.55) 60%,rgba(11,29,74,.75))}}
.listras{{position:absolute;inset:0;background:repeating-linear-gradient(45deg,rgba(0,0,0,.10) 0 3px,transparent 3px 12px)}}
#selo{{position:absolute;left:64px;top:300px;display:flex;align-items:center;gap:18px;color:#fff;font-weight:800;font-size:34px;letter-spacing:.12em}}
#selo::before{{content:"";width:14px;height:52px;background:{AZUL}}}
#palco{{position:absolute;left:64px;right:64px;top:420px;bottom:420px;perspective:1600px;display:flex;flex-direction:column;justify-content:center;gap:34px}}
.card{{background:#fff;border-radius:22px;padding:40px 44px 46px;box-shadow:0 40px 80px rgba(0,0,0,.45);transform-origin:50% 100%}}
.cab{{display:flex;align-items:center;gap:22px;margin-bottom:26px}}
.av{{width:78px;height:78px;border-radius:50%;background:linear-gradient(135deg,#f9ce34,#ee2a7b,#6228d7);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:38px;flex:none}}
.nome{{font-weight:700;font-size:36px;color:#111;display:flex;align-items:center;gap:10px}}
.ver{{width:34px;height:34px}}
.sub{{font-size:27px;color:#666;font-weight:500}}
.txt{{font-size:43px;line-height:1.36;color:#1d1d1d;font-weight:500}}
.mk{{font-weight:700;color:#000;padding:0 4px;background:linear-gradient(#ffe14d,#ffe14d) no-repeat 0 60%/0% 88%}}
#cred{{position:absolute;right:64px;bottom:330px;color:rgba(255,255,255,.85);font-size:26px;font-style:italic}}
</style></head><body>
<div id="bg"></div><div class="tint"></div><div class="listras"></div>
<div id="selo">{html.escape(arte.get("selo", ""))}</div>
<div id="palco">{cards}</div>
<div id="cred">{html.escape(arte.get("credito", "Reprodução/Instagram"))}</div>
<script>
const D={dados},$=id=>document.getElementById(id);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),eo=x=>1-Math.pow(1-cl(x),3);
const eb=x=>{{x=cl(x);const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
function setT(t){{
  $('bg').style.transform=`scale(${{1+t*0.012}})`;
  const s=$('selo'); s.style.opacity=cl(t/0.3); s.style.transform=`translateX(${{-40*(1-eo(t/0.4))}}px)`;
  $('cred').style.opacity=cl((t-0.4)/0.4);
  D.forEach((d,i)=>{{
    const c=$('c'+i), u=(t-d.entra)/0.6;
    c.style.opacity=cl(u*1.6);
    c.style.transform=`translateY(${{(1-eb(u))*260}}px) rotateX(${{(1-eo(u))*38}}deg) scale(${{0.92+0.08*eo(u)+0.0025*Math.max(0,t-d.entra)}})`;
    const mk=$('mk'+i); if(mk) mk.style.backgroundSize=`${{100*cl((t-d.marca_em)/d.marca_dur)}}% 88%`;
  }});
}}
setT(0);document.body.dataset.ok=1;
</script></body></html>"""


def render(arte, pasta):
    from playwright.sync_api import sync_playwright
    tmp = pasta / ("_" + pathlib.Path(arte["out"]).stem)
    if tmp.exists(): shutil.rmtree(tmp)
    (tmp / "f").mkdir(parents=True)
    fundo = tmp / "fundo.jpg"; fundo_img(pasta / arte["fundo"], arte.get("fundo_t", 0.5), fundo)
    pag = tmp / "p.html"; pag.write_text(pagina(arte, fundo), encoding="utf-8")
    exe = pathlib.Path("/opt/pw-browsers/chromium")
    with sync_playwright() as p:
        b = p.chromium.launch(**({"executable_path": str(exe)} if exe.exists() else {}))
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(pag.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
        for k in range(round(arte["dur"] * FPS)):
            pg.evaluate(f"setT({k / FPS})")
            pg.screenshot(path=str(tmp / "f" / f"{k:04d}.jpg"), type="jpeg", quality=92)
        b.close()
    out = pasta / arte["out"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(tmp / "f" / "%04d.jpg"),
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(arte["dur"]),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-shortest", str(out)], check=True)
    shutil.rmtree(tmp)
    return out


if __name__ == "__main__":
    spec = pathlib.Path(sys.argv[1]).resolve()
    for arte in json.loads(spec.read_text(encoding="utf-8")):
        print(render(arte, spec.parent))
