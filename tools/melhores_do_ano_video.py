#!/usr/bin/env python3
"""Folha de Bel: reels de abertura do Melhores do Ano (Vereador do Ano), 1080x1920 a 30 fps.

Monta a base com trechos de drone da cidade (ffmpeg), desenha os textos animados quadro a
quadro numa página HTML (Playwright, fundo transparente) e mistura narração + trilha.

Uso:
  python3 tools/melhores_do_ano_video.py --vista vista.mp4 --heliopolis heliopolis.mp4 \
      --narracao videos/melhores-do-ano/narracao-Fenrir.wav --trilha videos/melhores-do-ano/trilha.mp3 \
      --out videos/melhores-do-ano/reels-melhores-do-ano.mp4
"""
import argparse, html, json, pathlib, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import melhores_do_ano as M  # noqa: E402

BASE = M.BASE
W, H, FPS = 1080, 1920, 30
DUR = 53.0

# cortes da base: (início no reels, fonte, início na fonte em s, pan x de 0..1 → 0..1)
CORTES = [
    (0.00, "vista", 6.0, (0.20, 0.45)),
    (4.15, "heliopolis", 46.0, (0.35, 0.60)),
    (7.58, "heliopolis", 58.0, (0.55, 0.35)),
    (11.80, None, 0, None),                      # Câmara (página)
    (17.60, "vista", 52.0, (0.30, 0.55)),
    (23.95, None, 0, None),                      # os 7 (página)
    (31.40, "vista", 151.0, (0.15, 0.50)),
    (39.00, "vista", 80.0, (0.60, 0.35)),
    (43.75, "heliopolis", 2.0, (0.30, 0.55)),
    (47.90, "heliopolis", 200.0, (0.45, 0.55)),
]
CUTS = [c[0] for c in CORTES[1:]] + [1.5]

# momento em que a narração fala cada nome (narração Fenrir)
NOMES_T = [24.04, 24.72, 25.75, 26.43, 27.65, 28.83, 29.82]


def base_video(fontes, out, tmp):
    partes = []
    for i, (t0, src, s0, pan) in enumerate(CORTES):
        t1 = CORTES[i + 1][0] if i + 1 < len(CORTES) else DUR
        d = t1 - t0
        p = tmp / f"b{i:02d}.mp4"
        if src is None:
            cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0a0a0a:s={W}x{H}:r={FPS}:d={d:.3f}"]
        else:
            a, b = pan
            xexp = f"(iw-{W})*({a}+({b}-{a})*t/{d:.3f})"
            vf = (f"scale=-2:{H}:flags=lanczos,crop={W}:{H}:{xexp}:0,"
                  f"eq=contrast=1.08:saturation=1.08:brightness=-0.02,fps={FPS}")
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s0}", "-t", f"{d:.3f}", "-i", str(fontes[src]), "-an", "-vf", vf]
        subprocess.run(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                              "-frames:v", str(round(d * FPS)), str(p)], check=True)
        partes.append(p)
    lst = tmp / "lista.txt"; lst.write_text("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)


def camara_cheia():
    """Fachada da Câmara cobrindo o quadro todo, em tom azul escuro, mais escura embaixo."""
    ph = M.ImageOps.exif_transpose(M.Image.open(M.CAMARA)).convert("RGB")
    ph = M.ImageOps.fit(ph, (W, H), M.Image.LANCZOS, centering=(0.5, 0.5))
    a = M.np.asarray(M.ImageEnhance.Color(ph).enhance(0.8)).astype(M.np.float32)
    g = M.np.linspace(0.62, 0.30, H, dtype=M.np.float32)[:, None, None]
    a = a * g + M.np.array([12, 32, 78], M.np.float32) * 0.28
    return M.tratar(M.Image.fromarray(a.clip(0, 255).astype(M.np.uint8)), escuro=0.0, grao=12)


def pagina(fotos):
    camara = M.b64(camara_cheia(), "JPEG")
    fundo7 = M.b64(M.tratar(M.fundo_camara(topo=-120).filter(M.ImageFilter.GaussianBlur(14)), escuro=0.25), "JPEG")
    recortes = [M.b64(fotos / "recorte" / f.replace(".jpg", ".png")) for _, f in M.CLASSIFICADOS]
    nomes = [n for n, _ in M.CLASSIFICADOS]
    vereadores = "".join(
        f'<div class="ver" id="v{i}"><img src="{src}"><div class="vn"><span>{html.escape(n)}</span></div>'
        f'<div class="vk">Classificado direto · {i + 1}/7</div></div>'
        for i, (src, n) in enumerate(zip(recortes, nomes)))
    T = lambda s: f'<span>{html.escape(s)}</span>'
    fonts = M.css().split("\n*{")[0]
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:transparent;font-family:Saira,sans-serif;color:#fff}}
.a{{position:absolute;opacity:0;will-change:transform,opacity}}
.full{{position:absolute;inset:0}}
.cam{{background:url('{camara}') center/cover}}
.f7{{background:url('{fundo7}') center/cover}}
.veu{{position:absolute;inset:0;background:linear-gradient(rgba(10,10,10,.45),rgba(10,10,10,.15) 30%,rgba(10,10,10,.25) 55%,rgba(10,10,10,.85))}}
.logo{{left:64px;top:150px;width:210px}}
.selo{{right:64px;top:160px;display:flex;height:58px;font-weight:800;font-size:27px;letter-spacing:.14em;text-transform:uppercase;line-height:58px}}
.selo span{{background:{M.AZUL};padding:0 22px}} .selo b{{background:#fff;color:{M.AZUL};padding:0 18px}}
.t{{left:64px;right:64px;font-weight:900;text-transform:uppercase;line-height:1.16;letter-spacing:-.005em}}
.t span{{background:{M.TARJA};padding:0 16px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.k{{left:64px;right:64px;display:flex;align-items:center;gap:22px;font-weight:700;font-size:34px;letter-spacing:.16em;text-transform:uppercase}}
.k::after{{content:"";width:80px;height:4px;background:#fff;flex:none}}
.c{{left:0;right:0;text-align:center;font-weight:900;text-transform:uppercase;line-height:.9}}
.sh{{text-shadow:0 6px 30px rgba(0,0,0,.55)}}
.ouro{{color:#f5b800}}
.ver{{position:absolute;inset:0;opacity:0}}
.ver img{{position:absolute;left:50%;bottom:520px;height:1080px;transform:translateX(-50%);filter:drop-shadow(0 20px 40px rgba(0,0,0,.6))}}
.ver .vn{{position:absolute;left:64px;right:64px;top:1420px;font-weight:900;font-size:104px;text-transform:uppercase;line-height:1.1}}
.ver .vn span{{background:{M.TARJA};padding:0 18px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.ver .vk{{position:absolute;left:64px;top:1330px;font-weight:700;font-size:32px;letter-spacing:.16em;text-transform:uppercase}}
.chao{{position:absolute;left:0;right:0;top:1150px;height:300px;background:linear-gradient(rgba(10,10,10,0),rgba(10,10,10,.92))}}
.base7{{position:absolute;left:0;right:0;top:1400px;bottom:0;background:rgba(10,10,10,.92)}}
.fase{{left:64px;right:64px;display:flex;align-items:center;gap:28px;background:rgba(10,10,10,.62);padding:12px 24px 12px 12px;font-weight:900;font-size:78px;text-transform:uppercase;line-height:1}}
.fase i{{font-style:normal;flex:none;width:96px;height:96px;background:{M.AZUL};display:flex;align-items:center;justify-content:center;font-size:52px}}
.fase.fim i{{background:#f5b800;color:#0a0a0a}}
.flash{{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}}
.fimc{{background:linear-gradient(rgba(10,10,10,.55),rgba(10,10,10,.8))}}
.siga{{left:0;right:0;display:flex;justify-content:center;align-items:center;gap:18px;font-size:44px;font-style:italic}}
.siga svg{{width:52px;height:52px}} .siga b{{font-weight:800}}
.bar{{left:64px;height:10px;background:{M.AZUL}}}
</style></head><body>
<div class="full cam a" id="cam"></div>
<div class="full f7 a" id="f7"><div class="veu"></div></div>
<div class="a" id="chao7" style="inset:0"><div class="chao"></div><div class="base7"></div></div>
{vereadores}
<div class="full a fimc" id="fimbg"></div>

<div class="a k" id="k1" style="top:715px">Hoje é o</div>
<div class="a t" id="t1" style="top:820px;font-size:150px">{T("grande dia")}</div>
<div class="a c sh" id="m1" style="top:700px;font-size:170px">Melhores</div>
<div class="a c sh" id="m2" style="top:850px;font-size:170px">do Ano</div>
<div class="a c sh ouro" id="m3" style="top:1010px;font-size:220px;letter-spacing:.04em">2026</div>
<div class="a k" id="k2" style="top:1035px">Votação popular</div>
<div class="a t" id="t2" style="top:1140px;font-size:120px">{T("Quem decide é você")}</div>
<div class="a k" id="k3" style="top:955px">O vereador mais atuante</div>
<div class="a t" id="t3" style="top:1060px;font-size:118px">{T("de Belford Roxo em 2026")}</div>
<div class="a c sh" id="n25" style="top:820px;font-size:420px">25</div>
<div class="a c sh" id="n25b" style="top:1215px;font-size:96px">vereadores</div>
<div class="a t" id="t4" style="top:1390px;font-size:128px;text-align:center">{T("1 campeão")}</div>
<div class="a k" id="k5" style="top:935px">1ª etapa · votação no feed</div>
<div class="a t" id="t5" style="top:1040px;font-size:124px">{T("7 já estão nas oitavas")}</div>
<div class="a c sh" id="mm" style="top:760px;font-size:190px">Mata-mata</div>
<div class="a k" id="k6" style="top:975px">Fase preliminar</div>
<div class="a t" id="t6" style="top:1080px;font-size:112px">{T("18 vereadores, 9 duelos")}</div>
<div class="a t" id="t6b" style="top:1360px;font-size:72px">{T("Quem vence, avança")}</div>
<div class="a fase" id="f1" style="top:700px"><i>1</i>Oitavas</div>
<div class="a fase" id="f2" style="top:840px"><i>2</i>Quartas</div>
<div class="a fase" id="f3" style="top:980px"><i>3</i>Semifinal</div>
<div class="a fase fim" id="f4" style="top:1120px"><i>★</i>Grande final</div>
<div class="a k" id="k8" style="top:855px">Quem vai ser o</div>
<div class="a t" id="t8" style="top:960px;font-size:132px">{T("Vereador do Ano?")}</div>
<div class="a t" id="t9" style="top:1300px;font-size:76px">{T("A decisão está nas suas mãos")}</div>
<img class="a" id="logoG" style="left:50%;top:620px;width:520px;margin-left:-260px" src="{M.b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="a c" id="e1" style="top:930px;font-size:92px">Melhores do Ano</div>
<div class="a c ouro" id="e2" style="top:1040px;font-size:140px">2026</div>
<div class="a siga" id="e3" style="top:1260px">{M.IG.replace('<svg ', '<svg ')}<span>Siga <b>@folhadebel</b></span></div>

<img class="a logo" id="logo" src="{M.b64(BASE/'assets'/'logo-folha-belford-roxo.png')}">
<div class="a selo" id="selo"><span>Melhores do Ano</span><b>2026</b></div>
<div class="flash" id="flash"></div>
<script>
const NOMES_T={json.dumps(NOMES_T)}, CUTS={json.dumps(CUTS)};
const $=id=>document.getElementById(id);
const cl=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-x,3), back=x=>{{const c=1.7;x=x-1;return 1+(c+1)*x*x*x+c*x*x}};
function show(id,t,a,b,tipo='up',din=.35,dout=.22){{
  const e=$(id); if(t<a||t>b){{e.style.opacity=0;return}}
  const p=cl((t-a)/din), q=cl((b-t)/dout), o=Math.min(ease(p),q); e.style.opacity=o;
  let tr='';
  if(tipo==='up') tr=`translateY(${{(1-ease(p))*90}}px)`;
  if(tipo==='left') tr=`translateX(${{-(1-ease(p))*160}}px)`;
  if(tipo==='pop') tr=`scale(${{.55+.45*back(p)}})`;
  if(tipo==='zoom') tr=`scale(${{1.35-.35*ease(p)+.04*(t-a)}})`;
  if(tipo==='none') tr='';
  e.style.transform=tr+(e.dataset.base||'');
}}
function render(t){{
  show('logo',t,0,47.75,'none',.4); show('selo',t,4.15,47.75,'left');
  show('k1',t,.05,1.45,'left'); show('t1',t,.15,1.45,'pop',.3);
  show('m1',t,1.5,4.05,'zoom',.3); show('m2',t,1.62,4.05,'zoom',.3); show('m3',t,1.9,4.05,'pop',.35);
  show('k2',t,4.3,7.45,'left'); show('t2',t,4.4,7.45,'up');
  show('k3',t,7.7,11.7,'left'); show('t3',t,7.85,11.7,'up');
  // Câmara
  show('cam',t,11.8,17.6,'none',.01,.01); $('cam').style.transform=`scale(${{1.0+.022*(t-11.8)}})`;
  show('n25',t,12.0,17.5,'pop',.3); $('n25').textContent=Math.max(1,Math.round(25*ease(cl((t-12.0)/1.3))));
  show('n25b',t,12.3,17.5,'up'); show('t4',t,14.55,17.5,'pop',.3);
  show('k5',t,17.8,23.85,'left'); show('t5',t,20.9,23.85,'pop',.3);
  // os 7
  show('f7',t,23.95,31.4,'none',.01,.01); show('chao7',t,23.95,31.4,'none',.01,.01);
  NOMES_T.forEach((a,i)=>{{const b=i<6?NOMES_T[i+1]:31.4; const e=$('v'+i);
    if(t<a-.02||t>=b){{e.style.opacity=0;return}} const p=cl((t-a)/.22); e.style.opacity=1;
    const img=e.querySelector('img'); img.style.transform=`translateX(-50%) translateY(${{(1-ease(p))*140}}px) scale(${{1+.03*(t-a)}})`;
    const n=e.querySelector('.vn'); n.style.transform=`translateX(${{-(1-ease(cl((t-a-.05)/.2)))*200}}px)`;
  }});
  show('mm',t,31.45,35.9,'zoom',.3); show('k6',t,33.3,38.9,'left'); show('t6',t,33.4,38.9,'up');
  show('t6b',t,36.45,38.9,'pop',.3);
  if(t>=33.3) $('mm').style.opacity=0;
  show('f1',t,39.05,43.7,'left'); show('f2',t,40.35,43.7,'left'); show('f3',t,41.35,43.7,'left'); show('f4',t,42.3,43.7,'pop',.3);
  show('k8',t,43.85,47.8,'left'); show('t8',t,43.95,47.8,'up'); show('t9',t,46.15,47.8,'pop',.3);
  show('fimbg',t,47.9,60,'none',.35); show('logoG',t,48.0,60,'pop',.4); show('e1',t,48.3,60,'up'); show('e2',t,48.5,60,'up'); show('e3',t,49.0,60,'up');
  let f=0; CUTS.forEach(c=>{{f=Math.max(f,1-Math.abs(t-c)/.11)}}); $('flash').style.opacity=f*.75;
}}
document.body.dataset.ok=1;
</script></body></html>"""


def overlay(fotos, out, tmp):
    from playwright.sync_api import sync_playwright
    doc = tmp / "reels.html"; doc.write_text(pagina(fotos), encoding="utf-8")
    n = round(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                           "-c:v", "qtrle", str(out)], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = M._abrir(p); pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(doc.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
        for i in range(n):
            pg.evaluate(f"render({i / FPS})")
            ff.stdin.write(pg.screenshot(type="png", omit_background=True))
            if i % 150 == 0: print(f"  quadro {i}/{n}", flush=True)
        b.close()
    ff.stdin.close(); ff.wait()


def mixar(base, ov, narracao, trilha, out):
    fc = (f"[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v];"
          f"[2:a]adelay=200|200,volume=1.6,aformat=channel_layouts=stereo,asplit=2[voz][sc];"
          f"[3:a]atrim=0:{DUR},volume=0.55,afade=t=out:st={DUR - 2.5}:d=2.5[mus];"
          f"[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[musd];"
          f"[voz][musd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(base), "-i", str(ov), "-i", str(narracao), "-i", str(trilha),
                    "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{DUR}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--vista", required=True); ap.add_argument("--heliopolis", required=True)
    ap.add_argument("--narracao", required=True); ap.add_argument("--trilha", required=True)
    ap.add_argument("--fotos", default="fotos/melhores-do-ano")
    ap.add_argument("--out", default="videos/melhores-do-ano/reels-melhores-do-ano.mp4")
    ap.add_argument("--tmp", default=None)
    a = ap.parse_args()
    tmp = pathlib.Path(a.tmp or tempfile.mkdtemp()).resolve(); tmp.mkdir(parents=True, exist_ok=True)
    fontes = {"vista": pathlib.Path(a.vista), "heliopolis": pathlib.Path(a.heliopolis)}
    print("base..."); base_video(fontes, tmp / "base.mp4", tmp)
    print("textos..."); overlay(pathlib.Path(a.fotos).resolve(), tmp / "overlay.mov", tmp)
    print("mixagem..."); mixar(tmp / "base.mp4", tmp / "overlay.mov", a.narracao, a.trilha, a.out)
    print(a.out)
