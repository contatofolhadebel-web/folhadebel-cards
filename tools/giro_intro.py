#!/usr/bin/env python3
"""Folha de Belford Roxo: abertura animada do GIRO DE NOTÍCIAS (Story 1080x1920, ~7,6 s, com som).

Roteiro:
  0,0-0,7 s  fundo azul da marca, logo entra girando, "FOLHA" vazado ao fundo (impacto)
  0,7-3,7 s  roleta 3D de fotos do Rio e de Belford Roxo, acelerando (whoosh a cada foto),
             faixa "RIO • BAIXADA • BELFORD ROXO • BRASIL" correndo embaixo
  3,7-4,2 s  clarão azul (som crescente + batida)
  4,2-7,6 s  tela final: selo GIRO DE NOTÍCIAS em faixa azul, data, "Veja agora as principais
             notícias", quantidade de notícias, assinatura (locução)

Uso:
  python3 giro_intro.py --qtd 3 --data "SEGUNDA, 30/11" --voz stories/intro-giro/vozes/voz-orus.wav \
      --out stories/2026-11-30-giro-0-abertura.mp4
As fotos da roleta ficam em FOTOS (abaixo); troque à vontade (caminho, foco_x, foco_y).
"""
import argparse, datetime, html, math, pathlib, shutil, subprocess, wave
import numpy as np
from PIL import Image, ImageOps

BASE = pathlib.Path(__file__).parent
RAIZ = BASE.parent
W, H, FPS = 1080, 1920, 30
DUR = 7.6
T_ROLETA, T_CLARAO, T_FINAL = 0.7, 3.7, 4.2
PAINEL_W, PAINEL_H = 620, 880

# (arquivo, foco_x, foco_y): Rio e Belford Roxo alternados, terminando em Belford Roxo
FOTOS = [
    ("fotos/busca/cristo-redentor/02.jpg", 0.5, 0.3),
    ("fotos/2026-11-01-praca-cruzeirinho.jpg", 0.45, 0.5),
    ("fotos/busca/arcos-da-lapa/02.jpg", 0.5, 0.5),
    ("fotos/2026-11-10-camara-belford-roxo.jpg", 0.5, 0.4),
    ("fotos/busca/maracana-estadio/01.jpg", 0.5, 0.5),
    ("fotos/2026-11-01-praca-roncalli.jpg", 0.4, 0.5),
    ("fotos/busca/pao-de-acucar-rio/05.jpg", 0.3, 0.5),
    ("fotos/busca/arcos-da-lapa/05.jpg", 0.55, 0.5),
    ("fotos/busca/jogos-estudantis-belford-roxo-2026/07.jpg", 0.5, 0.5),
]
DIAS = ["SEGUNDA", "TERÇA", "QUARTA", "QUINTA", "SEXTA", "SÁBADO", "DOMINGO"]


def painel(arq, fx, fy, destino):
    im = ImageOps.exif_transpose(Image.open(RAIZ / arq)).convert("RGB")
    s = max(PAINEL_W / im.width, PAINEL_H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - PAINEL_W) * fx); y = int((im.height - PAINEL_H) * fy)
    im.crop((x, y, x + PAINEL_W, y + PAINEL_H)).save(destino, quality=92)


def angulo(u):
    """Ângulo da roleta (graus) para u em [0,1]: começa devagar e acelera."""
    return 640 * u ** 2.3


def html_intro(paineis, qtd, data):
    fonts = "".join(
        f"@font-face{{font-family:Saira;src:url('{(BASE/'fonts'/f'Saira-{n}.ttf').as_uri()}');font-weight:{w}}}"
        for n, w in [("Regular", 400), ("Medium", 500), ("Bold", 700), ("ExtraBold", 800), ("Black", 900)])
    logo = (BASE / "assets" / "logo-folha-belford-roxo.png").as_uri()
    marca = (BASE / "assets" / "marca-dagua.png").as_uri()
    imgs = "".join(f'<div class="p" id="p{i}"><img src="{p.as_uri()}"><i></i></div>' for i, p in enumerate(paineis))
    faixa = " • ".join(["RIO", "BAIXADA", "BELFORD ROXO", "BRASIL"] * 4)
    pontos = "".join("<b></b>" for _ in range(qtd))
    ig = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/>'
          '<circle cx="12" cy="12" r="4.3"/><circle cx="17.6" cy="6.4" r="1.1" fill="#fff" stroke="none"/></svg>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:Saira,sans-serif;color:#fff;background:#0b1d4a}}
.c{{position:absolute;inset:0;overflow:hidden}}
#fundo{{background:radial-gradient(120% 80% at 50% 40%,#2a76fb 0%,#1967f7 35%,#0d3aa8 70%,#0b1d4a 100%)}}
.listras{{position:absolute;inset:0;background:repeating-linear-gradient(45deg,rgba(0,0,0,.10) 0 3px,transparent 3px 12px)}}
#vazado{{position:absolute;left:0;top:560px;font-weight:900;font-size:520px;line-height:1;white-space:nowrap;color:transparent;
  -webkit-text-stroke:3px rgba(255,255,255,.18);letter-spacing:-.02em}}
#logo{{position:absolute;width:520px;left:280px;top:820px;transform-origin:center}}
#cena{{perspective:1700px;perspective-origin:50% 46%}}
.p{{position:absolute;left:{(W-PAINEL_W)//2}px;top:470px;width:{PAINEL_W}px;height:{PAINEL_H}px;transform-style:preserve-3d;
  box-shadow:0 30px 60px rgba(0,0,0,.45);outline:6px solid #fff;outline-offset:-6px}}
.p img{{width:100%;height:100%;display:block}}
.p i{{position:absolute;inset:0;background:repeating-linear-gradient(45deg,rgba(0,0,0,.10) 0 3px,transparent 3px 12px)}}
#marca{{position:absolute;left:0;right:0;top:900px;height:24px;background:url('{marca}') left center/auto 24px repeat-x;opacity:.9}}
#ticker{{position:absolute;left:0;right:0;top:1440px;height:92px;background:#fff;color:#1967f7;overflow:hidden;
  display:flex;align-items:center;transform:rotate(-4deg) scaleX(1.1)}}
#ticker span{{white-space:nowrap;font-weight:800;font-size:46px;letter-spacing:.06em;padding-left:40px}}
#clarao{{background:#fff;opacity:0}}
#final{{opacity:0}}
#final .bg{{position:absolute;inset:0;background:linear-gradient(180deg,#1967f7 0%,#0f3fae 45%,#221a14 100%)}}
#vazado2{{position:absolute;left:-20px;top:300px;font-weight:900;font-size:640px;line-height:.9;color:transparent;
  -webkit-text-stroke:3px rgba(255,255,255,.14);white-space:nowrap}}
#flogo{{position:absolute;left:64px;top:150px;width:230px}}
#bloco{{position:absolute;left:64px;right:64px;top:720px}}
.tag{{display:flex;align-items:center;gap:22px;font-weight:700;font-size:32px;letter-spacing:.16em;margin-bottom:40px}}
.tag::after{{content:"";width:var(--tr,0px);height:3px;background:#fff;flex:none}}
.l{{display:block;overflow:hidden;margin-bottom:14px}}
.l span{{display:inline-block;background:rgb(74,114,191);font-weight:800;text-transform:uppercase;line-height:1.06;padding:.02em .14em .06em}}
#l1 span{{font-size:250px;letter-spacing:-.01em}}
#l2 span{{font-size:118px}}
#veja{{margin-top:56px;font-weight:600;font-size:54px;line-height:1.2}}
#qtd{{margin-top:36px;display:flex;align-items:center;gap:22px;font-weight:700;font-size:34px;letter-spacing:.1em}}
#qtd .d{{display:flex;gap:12px}}
#qtd b{{width:16px;height:16px;border-radius:50%;background:#fff}}
#ass{{position:absolute;left:0;right:0;bottom:250px;display:flex;align-items:center;justify-content:center;gap:16px;font-size:31px;font-style:italic}}
#ass b{{font-weight:700}} #ass svg{{width:38px;height:38px}}
</style></head><body>
<div class="c" id="fundo"><div class="listras"></div><div id="vazado">FOLHA DE BEL</div></div>
<div class="c" id="cena">{imgs}</div>
<div id="marca"></div>
<div id="ticker"><span>{faixa}</span></div>
<img id="logo" src="{logo}">
<div class="c" id="final"><div class="bg"></div><div class="listras"></div><div id="vazado2">GIRO</div>
  <img id="flogo" src="{logo}">
  <div id="bloco">
    <div class="tag" id="tag">{html.escape(data)}</div>
    <div class="l" id="l1"><span>GIRO</span></div>
    <div class="l" id="l2"><span>DE NOTÍCIAS</span></div>
    <div id="veja">Veja agora as principais notícias</div>
    <div id="qtd"><span class="d">{pontos}</span><span>{qtd} NOTÍCIAS</span></div>
  </div>
  <div id="ass">{ig}<span>Siga <b>@folhadebel</b> no Instagram</span></div>
</div>
<div class="c" id="clarao"></div>
<script>
const N={len(paineis)},STEP=360/N,R={PAINEL_W}*0.5/Math.tan(Math.PI/N)+40;
const $=id=>document.getElementById(id);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const eo=x=>1-Math.pow(1-cl(x),3), ei=x=>Math.pow(cl(x),3);
const eback=x=>{{x=cl(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
function ang(u){{return 640*Math.pow(cl(u),2.3)}}
function setT(t){{
  // logo de abertura: entra girando e sobe para o topo quando a roleta começa
  const a0=eback(t/0.55), sobe=eo((t-0.55)/0.35);
  const lg=$('logo');
  lg.style.opacity=cl(t/0.15)*(1-cl((t-3.5)/0.2));
  const esc=(0.25+0.75*a0)*(1-0.56*sobe), rot=(1-a0)*-160;
  lg.style.transform=`translate(${{-216*sobe}}px,${{-690*sobe}}px) scale(${{esc}}) rotate(${{rot}}deg)`;
  $('vazado').style.transform=`translateX(${{40-t*260}}px)`;
  // roleta
  const u=(t-{T_ROLETA})/({T_CLARAO}-{T_ROLETA}), A=ang(u), ent=eo((t-0.45)/0.5);
  for(let i=0;i<N;i++){{
    const th=(i*STEP-A+3600)%360-180, r=th*Math.PI/180;   // th: -180..180, 0 = de frente
    const x=R*Math.sin(r), z=R*Math.cos(r)-R, c=Math.cos(r);
    const p=$('p'+i);
    p.style.transform=`translateY(${{(1-ent)*900}}px) translateX(${{x}}px) translateZ(${{z}}px) rotateY(${{th}}deg)`;
    p.style.opacity=(c>-0.15?1:0)*ent;
    p.style.filter=`brightness(${{0.45+0.55*Math.max(c,0)}})`;
    p.style.zIndex=Math.round(1000+z);
  }}
  const vel=u>0&&u<1?2.3*640*Math.pow(u,1.3)/3:0;           // graus/s aproximado
  $('cena').style.filter=`blur(${{cl((vel-150)/250,0,1)*3}}px)`;
  $('cena').style.opacity=1-cl((t-{T_CLARAO})/0.15);
  $('ticker').style.opacity=cl((t-0.7)/0.25)*(1-cl((t-{T_CLARAO})/0.15));
  $('ticker').firstChild.style.transform=`translateX(${{-(t*520+Math.pow(cl(u),2)*900)}}px)`;
  $('marca').style.opacity=0.9*(1-cl((t-{T_CLARAO})/0.15));
  // clarão
  const f=t<{T_CLARAO}?cl((t-({T_CLARAO}-0.12))/0.12):1-cl((t-{T_CLARAO})/0.45);
  $('clarao').style.opacity=f*0.95;
  // tela final
  const tf=t-{T_FINAL}+0.25;
  $('final').style.opacity=cl(tf/0.05);
  $('vazado2').style.transform=`translateX(${{-tf*60}}px)`;
  $('tag').style.opacity=cl((tf-0.35)/0.25); $('tag').style.setProperty('--tr',(72*eo((tf-0.4)/0.4))+'px');
  $('l1').firstChild.style.transform=`translateX(${{-110*(1-eo(tf/0.35))}}%)`;
  $('l2').firstChild.style.transform=`translateX(${{-110*(1-eo((tf-0.12)/0.35))}}%)`;
  const veja=$('veja'); veja.style.opacity=cl((tf-0.6)/0.3); veja.style.transform=`translateY(${{30*(1-eo((tf-0.6)/0.4))}}px)`;
  $('qtd').style.opacity=cl((tf-0.9)/0.3);
  [...document.querySelectorAll('#qtd b')].forEach((b,k)=>{{b.style.transform=`scale(${{eback((tf-1.0-k*0.12)/0.3)}})`}});
  $('ass').style.opacity=cl((tf-1.1)/0.3);
  $('flogo').style.opacity=cl((tf-0.2)/0.3);
}}
setT(0);document.body.dataset.ok=1;
</script></body></html>"""


# ---------------- som ----------------
SR = 48000


def _env(n, a, d):
    e = np.ones(n); ka = max(1, int(a * SR)); e[:ka] = np.linspace(0, 1, ka)
    e[ka:] = np.exp(-np.arange(n - ka) / (d * SR)); return e


def impacto(dur=1.2, f0=58, nivel=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1 + 2.5 * np.exp(-t * 18))
    tom = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.35)
    ruido = np.random.default_rng(1).normal(0, 1, n) * _env(n, 0.001, 0.05) * 0.35
    return (tom + ruido) * nivel


def whoosh(dur=0.32, nivel=0.35, seed=0):
    n = int(dur * SR); x = np.random.default_rng(seed).normal(0, 1, n)
    # ruído passado num passa-banda que sobe e desce (varredura simples por média móvel variável)
    y = np.zeros(n); acc = 0.0; t = np.linspace(0, 1, n)
    k = 0.02 + 0.5 * np.sin(np.pi * t) ** 2          # coeficiente do filtro (mais aberto no meio)
    for i in range(n):
        acc += k[i] * (x[i] - acc); y[i] = acc
    y = y - np.convolve(y, np.ones(40) / 40, "same")  # tira o grave
    env = np.sin(np.pi * t) ** 1.5
    return y / (np.abs(y).max() + 1e-9) * env * nivel


def riser(dur=1.0, nivel=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 180 + 1400 * (t / dur) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + np.random.default_rng(3).normal(0, 1, n) * 0.25 * (t / dur)
    return s * (t / dur) ** 2 * nivel


def bumbo(nivel=0.5):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.08) * nivel


def pad(dur, nivel=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) for f in (110, 164.8, 220, 277.2)) / 4
    e = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.6)
    return s * e * nivel


def ler_voz(caminho):
    with wave.open(str(caminho)) as w:
        sr, a = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    # reamostra para 48 kHz e corta silêncio das pontas
    a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a)
    idx = np.where(np.abs(a) > 0.02)[0]
    return a[max(0, idx[0] - 800): idx[-1] + 2400] if len(idx) else a


def trilha(voz=None):
    mix = np.zeros(int((DUR + 0.5) * SR))
    def put(sig, t):
        i = int(t * SR); j = min(len(mix), i + len(sig)); mix[i:j] += sig[:j - i]
    put(impacto(), 0.05)
    # whoosh quando cada foto passa pela frente (ângulo cruza múltiplos do passo)
    step = 360 / len(FOTOS); ult = -1
    for k in range(1, 40):
        u = (k * step / 640) ** (1 / 2.3)
        if u >= 1: break
        t = T_ROLETA + u * (T_CLARAO - T_ROLETA)
        if t - ult < 0.11: continue
        put(whoosh(nivel=0.28 + 0.12 * u, seed=k), t - 0.12); ult = t
    for b in np.arange(T_ROLETA, T_CLARAO, 0.5): put(bumbo(0.45), b)
    put(riser(1.0), T_CLARAO - 1.0)
    put(impacto(1.6, 48, 1.0), T_CLARAO)
    put(pad(DUR - T_FINAL + 0.3), T_FINAL - 0.1)
    if voz:
        v = ler_voz(voz); put(v / (np.abs(v).max() + 1e-9) * 0.95, T_FINAL - 0.05)
    mix = np.tanh(mix * 1.1) * 0.92
    return mix[: int(DUR * SR)]


def salvar_wav(sig, destino):
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(sig, -1, 1) * 32767).astype(np.int16).tobytes())


def render(qtd, data, voz, out):
    from playwright.sync_api import sync_playwright
    tmp = BASE / "out" / "giro_intro"
    if tmp.exists(): shutil.rmtree(tmp)
    (tmp / "frames").mkdir(parents=True)
    paineis = []
    for i, (arq, fx, fy) in enumerate(FOTOS):
        d = tmp / f"p{i}.jpg"; painel(arq, fx, fy, d); paineis.append(d)
    pag = tmp / "intro.html"; pag.write_text(html_intro(paineis, qtd, data), encoding="utf-8")
    exe = pathlib.Path("/opt/pw-browsers/chromium")
    with sync_playwright() as p:
        b = p.chromium.launch(**({"executable_path": str(exe)} if exe.exists() else {}))
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(pag.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        for k in range(int(DUR * FPS)):
            pg.evaluate(f"setT({k / FPS})")
            pg.screenshot(path=str(tmp / "frames" / f"{k:04d}.jpg"), type="jpeg", quality=92)
        b.close()
    salvar_wav(trilha(voz), tmp / "trilha.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(tmp / "frames" / "%04d.jpg"),
                    "-i", str(tmp / "trilha.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)],
                   check=True)
    return out


if __name__ == "__main__":
    hoje = datetime.date.today()
    ap = argparse.ArgumentParser(description="Abertura animada do GIRO DE NOTÍCIAS")
    ap.add_argument("--qtd", type=int, default=3, help="quantas notícias tem o giro")
    ap.add_argument("--data", default=f"{DIAS[hoje.weekday()]}, {hoje:%d/%m}")
    ap.add_argument("--voz", default=None, help="WAV da locução (sem voz se omitido)")
    ap.add_argument("--out", default="giro-abertura.mp4")
    a = ap.parse_args()
    print(render(a.qtd, a.data, a.voz, a.out))
