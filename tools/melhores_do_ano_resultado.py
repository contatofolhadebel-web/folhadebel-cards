#!/usr/bin/env python3
"""Folha de Bel: reels de resultado do dia do Melhores do Ano, 1080x1920 a 30 fps.

Narração (Gemini TTS) + trilha + quadros desenhados numa página HTML (Playwright).
Cada dia tem uma pasta com:
  narracao.txt / narracao.wav  texto e áudio da narração (tools/narrar.py)
  tempos.json                  início de cada trecho (tools/tempos_narracao.py)
  roteiro.json                 lista de cenas, cada uma presa a um trecho da narração

Tempos no roteiro: nome de um trecho de tempos.json, opcionalmente com deslocamento
("E agora entram na disputa+3.5"). Uma cena vai do seu "de" até o "de" da próxima.

Tipos de cena:
  titulo    {fundo: camara|navy, kicker, titulo, sub?, sub_em?}
  retratos  {itens: [{nome, rotulo, em}]}     retrato IA em tela cheia, um por vez
  recortes  {itens: [{nome, rotulo, em}]}     recorte sem fundo (fotos/melhores-do-ano/recorte)
  grade     {kicker, nomes: [...]}            retratos IA pequenos em grade
  duelos    {itens: [{cod, em}]}              dois retratos com X (DUELOS do gerador de stories)
  arte      {src}                             imagem do repositório com moldura
  textos    {itens: [{texto, em, tarja?}]}    frases grandes que vão aparecendo
  lista     {kicker, titulo, itens: [...]}    linhas tipo calendário (ex.: duelos de amanhã)
  stories   {kicker, titulo, sub, codigos}    miniaturas dos stories do dia
  fim       {}                                logo, Melhores do Ano 2026, Siga @folhadebel

Uso:
  python3 tools/melhores_do_ano_resultado.py --pasta videos/melhores-do-ano/resultado-2-12
  python3 tools/melhores_do_ano_resultado.py --pasta ... --quadro 2 13 40   # só prévias
"""
import argparse, html, json, pathlib, re, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import melhores_do_ano as M  # noqa: E402
import melhores_do_ano_duelos as D  # noqa: E402

BASE = M.BASE
RAIZ = BASE.parent
W, H, FPS = 1080, 1920, 30
AMARELO = "#f5b800"
ATRASO = 0.2  # a voz entra 0,2 s depois do início do vídeo
RECORTE = {"Telminho": "telminho", "Sidney Canella": "sidney-canella", "Ribeiro": "ribeiro",
           "Regina do Valtinho": "regina-do-valtinho", "Dudino Meneses": "dudinho-menezes",
           "André Feijão": "andre-feijao", "Igo Menezes": "igo-menezes"}
e = html.escape


def carregar(pasta):
    t = json.loads((pasta / "tempos.json").read_text())["tempos"]
    T = {re.sub(r"\s*\(.*\)$", "", k): v for k, v in reversed(list(t.items()))}  # 1ª ocorrência ganha
    T.update({k: v for k, v in t.items()})
    roteiro = json.loads((pasta / "roteiro.json").read_text())
    return T, roteiro


def tempo(T, ref):
    m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)?$", ref)
    return round(T[m.group(1)] + float(m.group(2) or 0), 2)


def retr(n, w, h):
    return M.b64(D.retrato_ia(n, w=w, h=h, rosto_frac=0.36 if h > 1000 else 0.42), "JPEG")


def S(s):
    return f"<span>{e(s)}</span>"


def cena_html(i, c, T):
    """Devolve (html, js) da cena; js é o corpo que roda com t, A (início) e B (fim)."""
    tp, p = c["tipo"], f"s{i}"
    if tp == "titulo":
        h = (f'<div class="a k" id="{p}k" style="top:720px">{e(c["kicker"])}</div>'
             f'<div class="a t" id="{p}t" style="top:825px;font-size:140px">{S(c["titulo"])}</div>')
        js = f"show('{p}k',t,A+.05,B-.05,'left'); show('{p}t',t,A+.15,B-.05,'pop',.3);"
        if c.get("sub"):
            h += f'<div class="a c sh ouro" id="{p}s" style="top:1200px;font-size:96px">{e(c["sub"])}</div>'
            js += f"show('{p}s',t,{tempo(T, c['sub_em']) if c.get('sub_em') else 'A+1.2'},B-.05,'up');"
        return h, js
    if tp in ("retratos", "recortes"):
        h, ts = "", []
        for j, it in enumerate(c["itens"]):
            ts.append(tempo(T, it["em"]))
            if tp == "retratos":
                h += (f'<div class="vc" id="{p}_{j}"><img src="{retr(it["nome"], 1080, 1500)}"><div class="grad"></div>'
                      f'<div class="wk">{e(it["rotulo"])}</div><div class="wn"><span>{e(it["nome"])}</span></div></div>')
            else:
                src = M.b64(RAIZ / "fotos" / "melhores-do-ano" / "recorte" / (RECORTE[it["nome"]] + ".png"))
                h += (f'<div class="ver" id="{p}_{j}"><img src="{src}"><div class="vk">{e(it["rotulo"])}</div>'
                      f'<div class="vn"><span>{e(it["nome"])}</span></div></div>')
        if tp == "recortes":
            h = f'<div class="a" id="{p}chao" style="inset:0"><div class="chao"></div><div class="base7"></div></div>' + h
        js = (("show('%schao',t,A,B,'none',.01,.01);" % p) if tp == "recortes" else "") + \
             f"seq('{p}',{json.dumps(ts)},B,t,'{tp}');"
        return h, js
    if tp == "grade":
        n = len(c["nomes"]); w = 310 if n <= 6 else 300; hh = 395 if n <= 6 else 330
        g = "".join(f'<div class="gi" style="width:{w}px"><img src="{retr(x, w, hh)}" style="width:{w}px;height:{hh}px"><b>{e(x)}</b></div>'
                    for x in c["nomes"])
        h = (f'<div class="a k" id="{p}k" style="top:{400 if n <= 6 else 330}px">{e(c["kicker"])}</div>'
             f'<div class="a grade" id="{p}g" style="top:{520 if n <= 6 else 430}px">{g}</div>')
        return h, f"show('{p}k',t,A,B-.05,'left'); show('{p}g',t,A,B-.05,'pop',.3);"
    if tp == "duelos":
        h, ts = "", []
        for j, it in enumerate(c["itens"]):
            cod = it["cod"]; _, a, b, _ = D.DUELOS[cod]; ts.append(tempo(T, it["em"]))
            h += (f'<div class="du" id="{p}_{j}"><div class="dk">{cod} · {e(D.FASE[cod[0]][0])}</div>'
                  f'<div class="dl"><img src="{retr(a, 500, 680)}"><span>{e(a)}</span></div>'
                  f'<div class="dr"><img src="{retr(b, 500, 680)}"><span>{e(b)}</span></div><div class="dx">X</div></div>')
        return h, f"seq('{p}',{json.dumps(ts)},B,t,'duelos');"
    if tp == "arte":
        return (f'<img class="a arte" id="{p}" src="{M.b64(RAIZ / c["src"], "JPEG")}">',
                f"show('{p}',t,A,B-.05,'kb',.3);")
    if tp == "textos":
        h, js, y = "", "", 620
        for j, it in enumerate(c["itens"]):
            cls = "a t" if it.get("tarja") else "a c sh"
            txt = S(it["texto"]) if it.get("tarja") else e(it["texto"]).replace("\n", "<br>")
            style = f"top:{y}px;font-size:{it.get('tam', 130)}px" + (";text-align:center" if it.get("tarja") else "")
            h += f'<div class="{cls}" id="{p}_{j}" style="{style}">{txt}</div>'
            js += f"show('{p}_{j}',t,{tempo(T, it['em'])},B-.05,'pop',.3);"
            y += it.get("altura", 340)
        return h, js
    if tp == "lista":
        h = (f'<div class="a k" id="{p}k" style="top:560px">{e(c["kicker"])}</div>'
             f'<div class="a t" id="{p}t" style="top:650px;font-size:96px">{S(c["titulo"])}</div>')
        js = f"show('{p}k',t,A,B-.05,'left'); show('{p}t',t,A+.1,B-.05,'up');"
        for j, it in enumerate(c["itens"]):
            h += f'<div class="a fase" id="{p}_{j}" style="top:{940 + j * 130}px">{e(it)}</div>'
            js += f"show('{p}_{j}',t,A+.5+{j}*.25,B-.05,'left');"
        return h, js
    if tp == "stories":
        imgs = "".join(f'<img src="{M.b64(M.Image.open(RAIZ / "stories" / "melhores-do-ano" / "duelos" / f"{x.lower()}-ia.jpg").convert("RGB").resize((400, 711)), "JPEG")}">'
                       for x in c["codigos"])
        h = (f'<div class="a k" id="{p}k" style="top:430px">{e(c["kicker"])}</div>'
             f'<div class="a t" id="{p}t" style="top:520px;font-size:96px">{S(c["titulo"])}</div>'
             f'<div class="a sto" id="{p}i">{imgs}</div>'
             f'<div class="a c sh ouro" id="{p}s" style="top:1270px;font-size:64px">{e(c["sub"])}</div>')
        return h, (f"show('{p}k',t,A,B-.05,'left'); show('{p}t',t,A+.1,B-.05,'up');"
                   f"show('{p}i',t,A+.6,B-.05,'up'); show('{p}s',t,A+2,B-.05,'pop',.3);")
    if tp == "fim":
        logo = M.b64(BASE / "assets" / "logo-folha-belford-roxo.png")
        h = (f'<img class="a" id="{p}l" style="left:50%;top:620px;width:520px;margin-left:-260px" src="{logo}">'
             f'<div class="a c" id="{p}a" style="top:930px;font-size:92px">Melhores do Ano</div>'
             f'<div class="a c ouro" id="{p}b" style="top:1040px;font-size:140px">2026</div>'
             f'<div class="a siga" id="{p}c" style="top:1260px">{M.IG}<span>Siga <b>@folhadebel</b></span></div>')
        return h, (f"show('{p}l',t,A,99,'pop',.4); show('{p}a',t,A+.3,99,'up');"
                   f"show('{p}b',t,A+.5,99,'up'); show('{p}c',t,A+1,99,'up');")
    raise ValueError(f"tipo de cena desconhecido: {tp}")


def pagina(T, roteiro, dur):
    fonts = M.css().split("\n*{")[0]
    camara = M.b64(M.tratar(M.fundo_camara(topo=-120), escuro=0.35), "JPEG")
    logo = M.b64(BASE / "assets" / "logo-folha-belford-roxo.png")
    cenas = roteiro["cenas"]
    inicios = [tempo(T, c["de"]) if c.get("de") else 0.0 for c in cenas]
    fins = inicios[1:] + [99.0]
    corpo, render = "", ""
    for i, c in enumerate(cenas):
        h, js = cena_html(i, c, T)
        corpo += h
        render += f"{{const A={inicios[i]},B={fins[i]};{js}}}\n"
    # fundo: Câmara nas cenas com fundo camara, azul nas demais
    cam = [[inicios[i], fins[i]] for i, c in enumerate(cenas) if c.get("fundo") == "camara"]
    fim_marca = next((inicios[i] for i, c in enumerate(cenas) if c["tipo"] == "fim"), 99)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#081534;font-family:Saira,sans-serif;color:#fff}}
.a,.vc,.du,.ver{{position:absolute;opacity:0;will-change:transform,opacity}}
.full{{position:absolute;inset:0}}
.cam{{background:url('{camara}') center/cover}}
.navy{{background:radial-gradient(circle at 50% 35%,#16337a,#081534 70%)}}
.t{{left:64px;right:64px;font-weight:900;text-transform:uppercase;line-height:1.24}}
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
.vc .wn{{position:absolute;left:64px;right:64px;top:1460px;font-weight:900;font-size:110px;text-transform:uppercase;line-height:1.2}}
.vc .wn span{{background:{M.TARJA};padding:0 18px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.grade{{left:30px;right:30px;display:flex;flex-wrap:wrap;justify-content:center;gap:24px 20px}}
.gi{{text-align:center}} .gi img{{object-fit:cover;border:4px solid #fff;display:block}}
.gi b{{display:inline-block;margin-top:-26px;position:relative;background:{M.AZUL};padding:2px 12px;font-size:26px;font-weight:800;text-transform:uppercase;white-space:nowrap;max-width:100%;overflow:hidden}}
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
.fase{{left:64px;right:64px;display:flex;align-items:center;background:rgba(8,21,52,.7);border-left:12px solid {AMARELO};padding:18px 26px;font-weight:800;font-size:40px;text-transform:uppercase;line-height:1.1}}
.sto{{left:60px;right:60px;top:800px;display:flex;justify-content:center;gap:20px}}
.sto img{{width:225px;height:400px;border:3px solid #fff;box-shadow:0 14px 30px rgba(0,0,0,.5)}}
.siga{{left:0;right:0;display:flex;justify-content:center;align-items:center;gap:18px;font-size:44px;font-style:italic}}
.siga svg{{width:52px;height:52px}} .siga b{{font-weight:800}}
.flash{{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}}
</style></head><body>
<div class="full navy"></div>
<div class="full cam a" id="cam"></div>
{corpo}
<img class="a logo" id="logo" src="{logo}">
<div class="a selo" id="selo"><span>Melhores do Ano</span><b>2026</b></div>
<div class="flash" id="flash"></div>
<script>
const CAM={json.dumps(cam)}, CUTS={json.dumps(inicios[1:])}, FIMM={fim_marca};
const $=id=>document.getElementById(id);
const cl=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-x,3), back=x=>{{const c=1.7;x=x-1;return 1+(c+1)*x*x*x+c*x*x}};
function show(id,t,a,b,tipo='up',din=.35,dout=.22){{
  const e=$(id); if(t<a||t>b){{e.style.opacity=0;return}}
  const p=cl((t-a)/din), q=cl((b-t)/dout), o=Math.min(ease(p),q); e.style.opacity=o;
  let tr='';
  if(tipo==='up') tr=`translateY(${{(1-ease(p))*90}}px)`;
  if(tipo==='left') tr=`translateX(${{-(1-ease(p))*160}}px)`;
  if(tipo==='pop') tr=`scale(${{.55+.45*back(p)}})`;
  if(tipo==='kb') tr=`scale(${{1+.025*(t-a)}})`;
  e.style.transform=tr;
}}
function seq(p,TS,B,t,tipo){{
  TS.forEach((a,i)=>{{const b=i<TS.length-1?TS[i+1]:B; const e=$(p+'_'+i);
    if(tipo==='duelos'){{show(p+'_'+i,t,a,b-.03,'pop',.25,.12);return}}
    if(t<a-.02||t>=b){{e.style.opacity=0;return}} const q=cl((t-a)/.22); e.style.opacity=1;
    const img=e.querySelector('img');
    if(tipo==='retratos'){{img.style.transform=`scale(${{1.06-.06*ease(q)+.012*(t-a)}})`;
      e.querySelector('.wn').style.transform=`translateX(${{-(1-ease(cl((t-a-.05)/.22)))*220}}px)`;
      e.querySelector('.wk').style.opacity=ease(cl((t-a)/.25));}}
    else{{img.style.transform=`translateX(-50%) translateY(${{(1-ease(q))*140}}px) scale(${{1+.03*(t-a)}})`;
      e.querySelector('.vn').style.transform=`translateX(${{-(1-ease(cl((t-a-.05)/.2)))*200}}px)`;}}
  }});
}}
function render(t){{
  show('logo',t,0,FIMM,'none',.3); show('selo',t,.2,FIMM,'left');
  let c=0; CAM.forEach(([a,b])=>{{if(t>=a&&t<b)c=1}}); $('cam').style.opacity=c; $('cam').style.transform=`scale(${{1+.015*t}})`;
{render}
  let f=0; CUTS.forEach(x=>{{f=Math.max(f,1-Math.abs(t-x)/.1)}}); $('flash').style.opacity=f*.6;
}}
document.body.dataset.ok=1;
</script></body></html>"""


def _abrir_pagina(p, doc):
    b = M._abrir(p); pg = b.new_page(viewport={"width": W, "height": H})
    pg.goto(doc.as_uri()); pg.wait_for_selector("body[data-ok]"); pg.evaluate("document.fonts.ready")
    return b, pg


def render(pasta, out, trilha):
    from playwright.sync_api import sync_playwright
    narr = pasta / "narracao.wav"
    fala = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(narr)]))
    dur = round(fala + ATRASO + 1.8, 2)
    T, roteiro = carregar(pasta)
    tmp = pathlib.Path(tempfile.mkdtemp())
    doc = tmp / "resultado.html"; doc.write_text(pagina(T, roteiro, dur), encoding="utf-8")
    n = round(dur * FPS)
    mudo = tmp / "video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(mudo)],
                          stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg = _abrir_pagina(p, doc)
        for i in range(n):
            pg.evaluate(f"render({(i / FPS) - ATRASO})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=95))
            if i % 300 == 0: print(f"  quadro {i}/{n}", flush=True)
        b.close()
    ff.stdin.close(); ff.wait()
    fc = (f"[1:a]adelay={int(ATRASO * 1000)}|{int(ATRASO * 1000)},volume=1.6,aformat=channel_layouts=stereo,asplit=2[voz][sc];"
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
    ap.add_argument("--quadro", type=float, nargs="*", help="só salva quadros nesses segundos da narração (prévia)")
    a = ap.parse_args()
    pasta = pathlib.Path(a.pasta).resolve()
    if a.quadro:
        from playwright.sync_api import sync_playwright
        T, roteiro = carregar(pasta)
        doc = pasta / "_previa.html"; doc.write_text(pagina(T, roteiro, 99), encoding="utf-8")
        with sync_playwright() as p:
            b, pg = _abrir_pagina(p, doc)
            for s in a.quadro:
                pg.evaluate(f"render({s})"); pg.screenshot(path=str(pasta / f"_q{s:05.1f}.jpg"), type="jpeg", quality=80)
            b.close()
        doc.unlink()
    else:
        print(render(pasta, pathlib.Path(a.out or pasta / "reels-resultado.mp4"), a.trilha))
