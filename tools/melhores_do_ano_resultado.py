#!/usr/bin/env python3
"""Folha de Bel: reels de resultado do dia do Melhores do Ano, 1080x1920 a 30 fps.

Narração (Gemini TTS) + trilha + quadros desenhados numa página HTML (Playwright).
Blocos: fim do dia e vencedores, duelos de hoje, "cadê fulano?" com a arte dos 7 cabeças de
chave, chamada para os stories e assinatura. Os tempos vêm de tempos.json (Gemini).

Uso:
  python3 tools/melhores_do_ano_resultado.py --pasta videos/melhores-do-ano/resultado-1-12
"""
import argparse, html, json, pathlib, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import melhores_do_ano as M  # noqa: E402
import melhores_do_ano_duelos as D  # noqa: E402

BASE = M.BASE
RAIZ = BASE.parent
W, H, FPS = 1080, 1920, 30
AMARELO = "#f5b800"

VENCEDORES = [("P1", "Marcio Franco"), ("P2", "Julio Piu"), ("P3", "Amigo Binho"),
              ("P4", "Alex Abençoado"), ("P5", "Marcelo Irineu")]
HOJE = ["P6", "P7", "P8", "P9"]
CABECAS = ["Telminho", "Sidney Canella", "Ribeiro", "Regina do Valtinho", "Dudino Meneses",
           "André Feijão", "Igo Menezes"]
RECORTE = {"Telminho": "telminho", "Sidney Canella": "sidney-canella", "Ribeiro": "ribeiro",
           "Regina do Valtinho": "regina-do-valtinho", "Dudino Meneses": "dudinho-menezes",
           "André Feijão": "andre-feijao", "Igo Menezes": "igo-menezes"}


def tempos(pasta, dur):
    t = json.loads((pasta / "tempos.json").read_text())["tempos"]
    T = {k.split(" (")[0] if "(" in k else k: v for k, v in t.items()}
    T["fim"] = dur
    return T


def pagina(T):
    e = html.escape
    fonts = M.css().split("\n*{")[0]
    camara = M.b64(M.tratar(M.fundo_camara(topo=-120), escuro=0.35), "JPEG")
    arte7 = M.b64(RAIZ / "stories" / "melhores-do-ano" / "02-classificados.jpg", "JPEG")
    logo = M.b64(BASE / "assets" / "logo-folha-belford-roxo.png")
    retr = lambda n, w, h: M.b64(D.retrato_ia(n, w=w, h=h, rosto_frac=0.36 if h > 1000 else 0.42), "JPEG")

    # vencedores: retrato grande, um por vez
    venc = "".join(
        f'<div class="vc" id="w{i}"><img src="{retr(n, 1080, 1500)}"><div class="grad"></div>'
        f'<div class="wk">Venceu o {c}</div><div class="wn"><span>{e(n)}</span></div></div>'
        for i, (c, n) in enumerate(VENCEDORES))
    grade = "".join(f'<div class="gi"><img src="{retr(n, 330, 420)}"><b>{e(n)}</b></div>' for _, n in VENCEDORES)
    duelos = "".join(
        f'<div class="du" id="d{i}"><div class="dk">{c} · Preliminar</div>'
        f'<div class="dl"><img src="{retr(D.DUELOS[c][1], 500, 680)}"><span>{e(D.DUELOS[c][1])}</span></div>'
        f'<div class="dr"><img src="{retr(D.DUELOS[c][2], 500, 680)}"><span>{e(D.DUELOS[c][2])}</span></div>'
        f'<div class="dx">X</div></div>' for i, c in enumerate(HOJE))
    cab = "".join(
        f'<div class="ver" id="c{i}"><img src="{M.b64(RAIZ / "fotos" / "melhores-do-ano" / "recorte" / (RECORTE[n] + ".png"))}">'
        f'<div class="vk">Cabeça de chave · {i + 1}/7</div><div class="vn"><span>{e(n)}</span></div></div>'
        for i, n in enumerate(CABECAS))
    stories = "".join(f'<img src="{M.b64(M.Image.open(RAIZ / "stories" / "melhores-do-ano" / "duelos" / f"{c.lower()}-ia.jpg").convert("RGB").resize((400, 711)), "JPEG")}">' for c in HOJE)
    S = lambda s: f"<span>{e(s)}</span>"

    t = {k: round(v, 2) for k, v in T.items()}
    tv = [t[n] for _, n in VENCEDORES]
    td = [t["Matheus Igual a Você"], t["Teixeira do Carvão"], t["Filippe Jesus"], t["Juninho do Pica-Pau"]]
    tc = [t[n] for n in CABECAS]
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#081534;font-family:Saira,sans-serif;color:#fff}}
.a,.vc,.du,.ver{{position:absolute;opacity:0;will-change:transform,opacity}}
.full{{position:absolute;inset:0}}
.cam{{background:url('{camara}') center/cover}}
.navy{{background:radial-gradient(circle at 50% 35%,#16337a,#081534 70%)}}
.t{{left:64px;right:64px;font-weight:900;text-transform:uppercase;line-height:1.14}}
.t span{{background:{M.TARJA};padding:0 16px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.k{{left:64px;right:64px;display:flex;align-items:center;gap:22px;font-weight:700;font-size:34px;letter-spacing:.16em;text-transform:uppercase}}
.k::after{{content:"";width:80px;height:4px;background:#fff;flex:none}}
.c{{left:0;right:0;text-align:center;font-weight:900;text-transform:uppercase;line-height:1}}
.sh{{text-shadow:0 6px 30px rgba(0,0,0,.6)}}
.ouro{{color:{AMARELO}}}
.logo{{left:64px;top:150px;width:210px}}
.selo{{right:64px;top:160px;display:flex;height:58px;font-weight:800;font-size:27px;letter-spacing:.14em;text-transform:uppercase;line-height:58px}}
.selo span{{background:{M.AZUL};padding:0 22px}} .selo b{{background:#fff;color:{M.AZUL};padding:0 18px}}
.vc{{inset:0}} .vc img{{position:absolute;left:0;top:120px;width:1080px;height:1500px}}
.vc .grad{{position:absolute;inset:0;background:linear-gradient(rgba(8,21,52,.85),rgba(8,21,52,0) 22%,rgba(8,21,52,0) 55%,#081534 82%)}}
.vc .wk{{position:absolute;left:64px;top:1390px;font-weight:800;font-size:40px;letter-spacing:.16em;text-transform:uppercase;color:{AMARELO}}}
.vc .wn{{position:absolute;left:64px;right:64px;top:1460px;font-weight:900;font-size:110px;text-transform:uppercase;line-height:1.1}}
.vc .wn span{{background:{M.TARJA};padding:0 18px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.grade{{left:40px;right:40px;top:520px;display:flex;flex-wrap:wrap;justify-content:center;gap:24px}}
.gi{{width:310px;text-align:center}} .gi img{{width:310px;height:395px;object-fit:cover;border:4px solid #fff;display:block}}
.gi b{{display:inline-block;margin-top:-26px;position:relative;background:{M.AZUL};padding:2px 12px;font-size:28px;font-weight:800;text-transform:uppercase;white-space:nowrap}}
.du{{inset:0}}
.du .dk{{position:absolute;left:0;right:0;top:420px;text-align:center;font-weight:800;font-size:40px;letter-spacing:.2em;text-transform:uppercase;color:{AMARELO}}}
.du .dl,.du .dr{{position:absolute;top:520px;width:500px}} .du .dl{{left:30px}} .du .dr{{right:30px}}
.du img{{width:500px;height:680px;object-fit:cover;border:4px solid #fff;display:block;box-shadow:0 18px 40px rgba(0,0,0,.55)}}
.du span{{display:block;margin:-30px auto 0;position:relative;width:fit-content;max-width:480px;text-align:center;background:{M.AZUL};padding:4px 14px;font-size:34px;font-weight:800;text-transform:uppercase;line-height:1.15}}
.du .dx{{position:absolute;left:50%;top:790px;margin-left:-70px;width:140px;height:140px;border-radius:70px;background:{AMARELO};color:#0a1a44;font-weight:900;font-size:80px;line-height:140px;text-align:center;box-shadow:0 0 0 8px rgba(8,20,52,.9)}}
.arte{{left:120px;top:290px;width:840px;box-shadow:0 30px 80px rgba(0,0,0,.6);border:4px solid #fff}}
.ver{{inset:0}}
.ver img{{position:absolute;left:50%;bottom:520px;height:1080px;transform:translateX(-50%);filter:drop-shadow(0 20px 40px rgba(0,0,0,.6));-webkit-mask-image:linear-gradient(#000 80%,transparent 99%)}}
.ver .vn{{position:absolute;left:64px;right:64px;top:1420px;font-weight:900;font-size:104px;text-transform:uppercase;line-height:1.1}}
.ver .vn span{{background:{M.TARJA};padding:0 18px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.ver .vk{{position:absolute;left:64px;top:1330px;font-weight:700;font-size:32px;letter-spacing:.16em;text-transform:uppercase;color:{AMARELO}}}
.chao{{position:absolute;left:0;right:0;top:1150px;height:300px;background:linear-gradient(rgba(8,21,52,0),rgba(8,21,52,.95))}}
.base7{{position:absolute;left:0;right:0;top:1400px;bottom:0;background:rgba(8,21,52,.95)}}
.sto{{left:60px;right:60px;top:800px;display:flex;justify-content:center;gap:20px}}
.sto img{{width:225px;height:400px;border:3px solid #fff;box-shadow:0 14px 30px rgba(0,0,0,.5)}}
.siga{{left:0;right:0;display:flex;justify-content:center;align-items:center;gap:18px;font-size:44px;font-style:italic}}
.siga svg{{width:52px;height:52px}} .siga b{{font-weight:800}}
.flash{{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}}
</style></head><body>
<div class="full cam a" id="cam"></div>
<div class="full navy a" id="navy"></div>

<div class="a k" id="k1" style="top:700px">Melhores do Ano · Preliminar</div>
<div class="a t" id="t1" style="top:800px;font-size:150px">{S("Fim do 1º dia")}</div>
<div class="a c sh ouro" id="t1b" style="top:1180px;font-size:96px">Os vencedores</div>
{venc}
<div class="a k" id="kg" style="top:400px">Classificados para as oitavas</div>
<div class="a grade" id="grade">{grade}</div>
<div class="a k" id="k2" style="top:720px">Hoje · 2º dia</div>
<div class="a t" id="t2" style="top:825px;font-size:140px">{S("Fase preliminar")}</div>
<div class="a c sh ouro" id="t2b" style="top:1200px;font-size:100px">4 duelos</div>
{duelos}
<div class="a c sh" id="q1" style="top:620px;font-size:130px">Cadê o<br>Telminho?</div>
<div class="a c sh" id="q2" style="top:960px;font-size:130px">Cadê a<br>Regina?</div>
<div class="a t" id="calma" style="top:1340px;font-size:170px;text-align:center">{S("Calma!")}</div>
<img class="a arte" id="arte" src="{arte7}">
<div class="a" id="chao7" style="inset:0"><div class="chao"></div><div class="base7"></div></div>
{cab}
<div class="a k" id="k3" style="top:640px">Vencedores da preliminar</div>
<div class="a t" id="t3" style="top:745px;font-size:118px">{S("+ 7 cabeças de chave")}</div>
<div class="a c sh" id="t3b" style="top:1120px;font-size:96px">= Oitavas</div>
<div class="a c sh ouro" id="t3c" style="top:1250px;font-size:80px">Começam amanhã · 3/12</div>
<div class="a k" id="k4" style="top:430px">Vote agora</div>
<div class="a t" id="t4" style="top:520px;font-size:96px">{S("Duelos de hoje nos stories")}</div>
<div class="a sto" id="sto">{stories}</div>
<div class="a c sh ouro" id="t4b" style="top:1270px;font-size:64px">Enquete aberta por 24 horas</div>
<img class="a" id="logoG" style="left:50%;top:620px;width:520px;margin-left:-260px" src="{logo}">
<div class="a c" id="e1" style="top:930px;font-size:92px">Melhores do Ano</div>
<div class="a c ouro" id="e2" style="top:1040px;font-size:140px">2026</div>
<div class="a siga" id="e3" style="top:1260px">{M.IG}<span>Siga <b>@folhadebel</b></span></div>

<img class="a logo" id="logo" src="{logo}">
<div class="a selo" id="selo"><span>Melhores do Ano</span><b>2026</b></div>
<div class="flash" id="flash"></div>
<script>
const T={json.dumps(t, ensure_ascii=False)}, TV={json.dumps(tv)}, TD={json.dumps(td)}, TC={json.dumps(tc)};
const $=id=>document.getElementById(id);
const cl=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-x,3), back=x=>{{const c=1.7;x=x-1;return 1+(c+1)*x*x*x+c*x*x}};
function show(id,t,a,b,tipo='up',din=.35,dout=.22){{
  const e=$(id); if(t<a||t>b){{e.style.opacity=0;return}}
  const p=cl((t-a)/din), q=cl((b-t)/dout), o=Math.min(ease(p),q); e.style.opacity=o;
  let tr='';
  if(tipo==='up') tr=`translateY(${{(1-ease(p))*90}}px)`;
  if(tipo==='left') tr=`translateX(${{-(1-ease(p))*160}}px)`;
  if(tipo==='pop') tr=`scale(${{.55+.45*back(p)}})`;
  if(tipo==='zoom') tr=`scale(${{1.3-.3*ease(p)+.02*(t-a)}})`;
  if(tipo==='kb') tr=`scale(${{1+.025*(t-a)}})`;
  e.style.transform=tr;
}}
const FIM=T.fim, END=T["Vote e siga"];
const CUTS=[T["os vencedores da primeira noite são"]+1.9, T["Os cinco estão nas oitavas"], T["E hoje tem o segundo dia"], TD[0], T["E se você está perguntando"], T["Na primeira etapa"], TC[0], T["Quem vence a fase preliminar"], T["Os duelos de hoje"], END];
function render(t){{
  show('logo',t,0,END,'none',.3); show('selo',t,.2,END,'left');
  show('cam',t,0,TV[0]-.02,'none',.01,.01); $('cam').style.transform=`scale(${{1+.015*t}})`;
  show('k1',t,.1,TV[0]-.05,'left'); show('t1',t,.25,TV[0]-.05,'pop',.3); show('t1b',t,T["os vencedores da primeira noite são"],TV[0]-.05,'up');
  TV.forEach((a,i)=>{{const b=i<4?TV[i+1]:T["Os cinco estão nas oitavas"]; const e=$('w'+i);
    if(t<a-.02||t>=b){{e.style.opacity=0;return}} const p=cl((t-a)/.22); e.style.opacity=1;
    e.querySelector('img').style.transform=`scale(${{1.06-.06*ease(p)+.012*(t-a)}})`;
    e.querySelector('.wn').style.transform=`translateX(${{-(1-ease(cl((t-a-.05)/.22)))*220}}px)`;
    e.querySelector('.wk').style.opacity=ease(cl((t-a)/.25));}});
  const NV=T["Os cinco estão nas oitavas"], H2=T["E hoje tem o segundo dia"];
  show('navy',t,NV,FIM,'none',.01,.01);
  show('kg',t,NV,H2-.05,'left'); show('grade',t,NV,H2-.05,'pop',.3);
  show('k2',t,H2,TD[0]-.05,'left'); show('t2',t,H2+.1,TD[0]-.05,'up'); show('t2b',t,H2+1.2,TD[0]-.05,'pop',.3);
  const PQ=T["E se você está perguntando"];
  TD.forEach((a,i)=>{{const b=i<3?TD[i+1]:PQ; show('d'+i,t,a,b-.03,'pop',.25,.12);}});
  const CA=T["Calma"], PE=T["Na primeira etapa"];
  show('q1',t,PQ+.2,PE-.05,'pop',.3); show('q2',t,PQ+2.0,PE-.05,'pop',.3); show('calma',t,CA,PE-.05,'pop',.25);
  show('arte',t,PE,TC[0]-.05,'kb',.3);
  const QV=T["Quem vence a fase preliminar"];
  show('chao7',t,TC[0],QV-.02,'none',.01,.01);
  TC.forEach((a,i)=>{{const b=i<6?TC[i+1]:QV; const e=$('c'+i);
    if(t<a-.02||t>=b){{e.style.opacity=0;return}} const p=cl((t-a)/.22); e.style.opacity=1;
    e.querySelector('img').style.transform=`translateX(-50%) translateY(${{(1-ease(p))*140}}px) scale(${{1+.03*(t-a)}})`;
    e.querySelector('.vn').style.transform=`translateX(${{-(1-ease(cl((t-a-.05)/.2)))*200}}px)`;}});
  const DH=T["Os duelos de hoje"];
  show('k3',t,QV,DH-.05,'left'); show('t3',t,QV+.1,DH-.05,'up'); show('t3b',t,QV+1.3,DH-.05,'pop',.3); show('t3c',t,QV+2.4,DH-.05,'up');
  show('k4',t,DH,END-.05,'left'); show('t4',t,DH+.1,END-.05,'up'); show('sto',t,DH+.6,END-.05,'up'); show('t4b',t,DH+2.0,END-.05,'pop',.3);
  show('logoG',t,END,99,'pop',.4); show('e1',t,END+.3,99,'up'); show('e2',t,END+.5,99,'up'); show('e3',t,END+1.0,99,'up');
  let f=0; CUTS.forEach(c=>{{f=Math.max(f,1-Math.abs(t-c)/.1)}}); $('flash').style.opacity=f*.6;
}}
document.body.dataset.ok=1;
</script></body></html>"""


def render(pasta, out, trilha):
    from playwright.sync_api import sync_playwright
    narr = pasta / "narracao.wav"
    fala = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(narr)]))
    dur = round(fala + 0.2 + 1.8, 2)
    T = tempos(pasta, dur)
    tmp = pathlib.Path(tempfile.mkdtemp())
    doc = tmp / "resultado.html"; doc.write_text(pagina(T), encoding="utf-8")
    n = round(dur * FPS)
    mudo = tmp / "video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(mudo)],
                          stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = M._abrir(p); pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(doc.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
        for i in range(n):
            pg.evaluate(f"render({(i / FPS) - 0.2})")  # a voz entra 0,2 s depois
            ff.stdin.write(pg.screenshot(type="jpeg", quality=95))
            if i % 300 == 0: print(f"  quadro {i}/{n}", flush=True)
        b.close()
    ff.stdin.close(); ff.wait()
    fc = (f"[1:a]adelay=200|200,volume=1.6,aformat=channel_layouts=stereo,asplit=2[voz][sc];"
          f"[2:a]atrim=0:{dur},volume=0.5,afade=t=out:st={dur - 2.5}:d=2.5[mus];"
          f"[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[musd];"
          f"[voz][musd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mudo), "-i", str(narr), "-i", str(trilha),
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-t", f"{dur}", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", required=True)
    ap.add_argument("--trilha", default="videos/melhores-do-ano/trilha.mp3")
    ap.add_argument("--out", default=None)
    ap.add_argument("--quadro", type=float, nargs="*", help="só salva quadros nesses segundos (prévia)")
    a = ap.parse_args()
    pasta = pathlib.Path(a.pasta).resolve()
    if a.quadro:
        from playwright.sync_api import sync_playwright
        T = tempos(pasta, 60)
        doc = pasta / "_previa.html"; doc.write_text(pagina(T), encoding="utf-8")
        with sync_playwright() as p:
            b = M._abrir(p); pg = b.new_page(viewport={"width": W, "height": H})
            pg.goto(doc.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
            for s in a.quadro:
                pg.evaluate(f"render({s})"); pg.screenshot(path=str(pasta / f"_q{s:05.1f}.jpg"), type="jpeg", quality=80)
            b.close()
        doc.unlink()
    else:
        print(render(pasta, pathlib.Path(a.out or pasta / "reels-resultado.mp4"), a.trilha))
