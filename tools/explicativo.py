#!/usr/bin/env python3
"""Folha de Bel — cenas explicativas ilustradas para reels (1080x1920).

Estilo: fundo de papel bege com pontinhos, círculo claro no centro, ícone em vetor chapado com contorno preto,
rótulo em fita preta com letra condensada (Anton), placa de ano, fio vermelho com alfinete e papeizinhos nas bordas.
Use quando a matéria não tem foto boa (ou só tem foto horizontal).

Cada cena é um dicionário com uma lista de elementos; cada elemento tem um tempo de entrada `t0` (segundos):
  {"tipo": "icone", "nome": "camara", "x": 540, "y": 820, "esc": 1.0, "t0": 0}
  {"tipo": "fita", "texto": "CÂMARA", "x": 540, "y": 1180, "t0": 0.3}
  {"tipo": "placa", "texto": "2024", "x": 300, "y": 420, "t0": 0.5}
  {"tipo": "carimbo", "texto": "BARRADA", "x": 540, "y": 800, "t0": 2}
  {"tipo": "fio", "de": [x, y], "ate": [x, y], "t0": 1}
  {"tipo": "pinos", "itens": [{"texto": "GRAMA", "x": 300, "y": 700, "t0": 1, "cinza": false}, ...]}
  {"tipo": "pessoas", "n": 25, "colunas": 5, "x": 540, "y": 800, "t0": 0, "destaques": [{"de": 0, "ate": 4, "cor": "#1967f7", "t0": 3}]}
  {"tipo": "celular", "x": 540, "y": 820, "t0": 0, "baloes": [{"texto": "...", "lado": "dir", "t0": 0.5, "hora": "09:46", "unica": true}]}
  {"tipo": "texto", "texto": "R$ 190 MIL", "x": 540, "y": 1300, "tam": 120, "cor": "#e2232d", "t0": 2}
  Qualquer elemento aceita "t1": o momento em que sai de cena.

  with Explicativo() as ex:
      img = ex.quadro(cena, t)   # PIL.Image RGB
"""
import io, json, pathlib

BASE = pathlib.Path(__file__).parent
W, H = 1080, 1920

ICONES = {
    # contorno preto grosso, cores chapadas
    "camara": """<g stroke="#161616" stroke-width="7" stroke-linejoin="round">
      <polygon points="-230,-150 0,-260 230,-150" fill="#f1ead8"/>
      <rect x="-250" y="-150" width="500" height="40" fill="#e6dcc3"/>
      <g fill="#f8f4ea">
        <rect x="-215" y="-110" width="38" height="250"/><rect x="-135" y="-110" width="38" height="250"/>
        <rect x="-55" y="-110" width="38" height="250"/><rect x="17" y="-110" width="38" height="250"/>
        <rect x="97" y="-110" width="38" height="250"/><rect x="177" y="-110" width="38" height="250"/>
      </g>
      <rect x="-250" y="140" width="500" height="34" fill="#e6dcc3"/>
      <rect x="-275" y="174" width="550" height="34" fill="#d9cdb0"/></g>""",
    "urna": """<g stroke="#161616" stroke-width="7" stroke-linejoin="round">
      <rect x="-260" y="-150" width="520" height="300" rx="26" fill="#d8d3c4"/>
      <rect x="-225" y="-115" width="250" height="190" rx="10" fill="#e9eef6"/>
      <rect x="55" y="-115" width="175" height="230" rx="12" fill="#2a2d33"/>
      <g fill="#f3efe4" stroke-width="0">
        <rect x="75" y="-95" width="36" height="30" rx="5"/><rect x="125" y="-95" width="36" height="30" rx="5"/><rect x="175" y="-95" width="36" height="30" rx="5"/>
        <rect x="75" y="-52" width="36" height="30" rx="5"/><rect x="125" y="-52" width="36" height="30" rx="5"/><rect x="175" y="-52" width="36" height="30" rx="5"/>
        <rect x="75" y="-9" width="36" height="30" rx="5"/><rect x="125" y="-9" width="36" height="30" rx="5"/><rect x="175" y="-9" width="36" height="30" rx="5"/>
      </g>
      <rect x="75" y="40" width="40" height="26" rx="5" fill="#f3efe4" stroke-width="0"/>
      <rect x="125" y="40" width="40" height="26" rx="5" fill="#e8742a" stroke-width="0"/>
      <rect x="175" y="40" width="40" height="26" rx="5" fill="#2ea043" stroke-width="0"/>
      <rect x="-200" y="-90" width="190" height="16" rx="8" fill="#a3a7ae" stroke-width="0"/>
      <rect x="-200" y="-60" width="90" height="60" rx="6" fill="#cfd5de" stroke-width="0"/></g>""",
    "dinheiro": """<g stroke="#161616" stroke-width="6" stroke-linejoin="round">
      <g transform="translate(-150,0) rotate(-6)">
        <rect x="-110" y="10" width="220" height="70" rx="8" fill="#5fa85a"/><rect x="-110" y="-20" width="220" height="70" rx="8" fill="#72bd6b"/>
        <rect x="-110" y="-50" width="220" height="70" rx="8" fill="#86cf7d"/><circle cx="0" cy="-15" r="18" fill="#5fa85a"/></g>
      <g transform="translate(150,0) rotate(5)">
        <rect x="-110" y="10" width="220" height="70" rx="8" fill="#5fa85a"/><rect x="-110" y="-20" width="220" height="70" rx="8" fill="#72bd6b"/>
        <rect x="-110" y="-50" width="220" height="70" rx="8" fill="#86cf7d"/><circle cx="0" cy="-15" r="18" fill="#5fa85a"/></g></g>""",
    "grupo": """<g fill="#1b1b1b">
      <circle cx="-170" cy="-60" r="52"/><path d="M-260 80 Q-260 -5 -170 -5 Q-80 -5 -80 80 Z"/>
      <circle cx="170" cy="-60" r="52"/><path d="M80 80 Q80 -5 170 -5 Q260 -5 260 80 Z"/>
      <circle cx="0" cy="-90" r="62"/><path d="M-110 90 Q-110 -15 0 -15 Q110 -15 110 90 Z"/></g>""",
}


def html():
    fonts = "".join(
        f"@font-face{{font-family:Saira;src:url('{(BASE/'fonts'/f'Saira-{n}.ttf').as_uri()}');font-weight:{w}}}"
        for n, w in [("SemiBold", 600), ("Bold", 700), ("Black", 900)])
    fonts += "".join(f"@font-face{{font-family:Anton;src:url('{(BASE/'fonts'/f).as_uri()}')}}"
                     for f in ["Anton-latin.woff2", "Anton-latin-ext.woff2"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#e9e2d0}}
#c{{position:absolute;inset:0}}
.fita{{position:absolute;font-family:Anton;color:#fff;background:#141414;padding:8px 30px 6px;letter-spacing:.01em;
  clip-path:polygon(0 8%,4% 0,30% 6%,60% 0,96% 5%,100% 0,99% 92%,70% 100%,40% 94%,8% 100%,1% 93%);white-space:nowrap}}
.placa{{position:absolute;font-family:Anton;color:#e2232d;background:#26292f;border:6px solid #141414;border-radius:18px;
  padding:6px 34px 2px;box-shadow:0 10px 0 rgba(0,0,0,.18)}}
.placa:after{{content:"";position:absolute;left:0;right:0;top:50%;height:4px;background:#141414;opacity:.8}}
.carimbo{{position:absolute;font-family:Anton;color:#e2232d;border:10px solid #e2232d;border-radius:14px;padding:4px 30px 0;
  background:rgba(255,255,255,.35);white-space:nowrap}}
.txt{{position:absolute;font-family:Anton;white-space:nowrap;text-align:center}}
.balao{{position:absolute;font-family:Saira;font-weight:600;color:#111b21;border-radius:22px;padding:18px 26px 26px;font-size:40px;
  line-height:1.15;box-shadow:0 3px 0 rgba(0,0,0,.15)}}
.hora{{position:absolute;right:18px;bottom:6px;font-size:22px;font-weight:600;color:#667781}}
.pino-t{{position:absolute;font-family:Anton;font-size:46px;color:#fff;background:#141414;padding:2px 16px 0;white-space:nowrap}}
</style></head><body><div id="c"></div>
<div style="position:absolute;opacity:0;font-family:Anton">ÁÇÃ<span style="font-family:Saira;font-weight:600">a</span></div><script>
const W={W},H={H};
const ICONES={json.dumps(ICONES)};
function cl(x){{return Math.max(0,Math.min(1,x))}}
function back(x){{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}}
function out(x){{x=cl(x);return 1-Math.pow(1-x,3)}}
function papeis(){{
  // papeizinhos fixos nas bordas (sempre os mesmos)
  const P=[[960,1290,-12,'#fbf8ef'],[985,1365,8,'#f6f1e3'],[1040,1250,20,'#c9d6e3'],[700,1460,-4,'#c9d6e3'],
           [70,1640,15,'#fbf8ef'],[130,1560,-9,'#ddd5bf'],[30,1720,4,'#c9d6e3'],[900,120,10,'#ddd5bf'],[60,260,-14,'#fbf8ef']];
  return P.map(([x,y,r,c])=>`<rect x="${{x-60}}" y="${{y-28}}" width="120" height="56" fill="${{c}}" transform="rotate(${{r}} ${{x}} ${{y}})" opacity=".9"/>`).join('');
}}
function fundo(){{
  let pts='';for(let y=40;y<H;y+=58)for(let x=30;x<W;x+=58)pts+=`<circle cx="${{x}}" cy="${{y}}" r="3" fill="#cfc6ae"/>`;
  return `<svg width="${{W}}" height="${{H}}" style="position:absolute;inset:0">${{pts}}
    <circle cx="${{W/2}}" cy="830" r="560" fill="#f4eedc"/>${{papeis()}}</svg>`;
}}
function pessoa(x,y,s,cor){{return `<g transform="translate(${{x}},${{y}}) scale(${{s}})" fill="${{cor}}"><circle cx="0" cy="-34" r="26"/><path d="M-46 40 Q-46 -6 0 -6 Q46 -6 46 40 Z"/></g>`}}
function render(cena,t){{
  let svg='',dom='';
  for(const e of cena.elementos){{
    if(e.t1!==undefined && t>=e.t1) continue;  // t1: momento em que o elemento sai de cena
    const k=t-(e.t0||0); if(k<0 && e.tipo!=='pinos' && e.tipo!=='pessoas' && e.tipo!=='celular') continue;
    const a=back(k/0.45), o=out(k/0.3);
    if(e.tipo==='icone'){{
      const s=(e.esc||1)*a, fl=Math.sin(t*1.6)*6;
      svg+=`<g transform="translate(${{e.x}},${{e.y+fl}}) scale(${{s}})"><ellipse cx="0" cy="${{230}}" rx="250" ry="26" fill="rgba(0,0,0,.10)"/>${{ICONES[e.nome]}}</g>`;
    }} else if(e.tipo==='fita'){{
      dom+=`<div class="fita" style="left:${{e.x}}px;top:${{e.y}}px;font-size:${{e.tam||74}}px;opacity:${{o}};transform:translate(-50%,-50%) rotate(${{e.rot||-2}}deg) scale(${{0.8+0.2*a}})">${{e.texto}}</div>`;
    }} else if(e.tipo==='placa'){{
      dom+=`<div class="placa" style="left:${{e.x}}px;top:${{e.y}}px;font-size:${{e.tam||130}}px;opacity:${{o}};transform:translate(-50%,-50%) rotate(${{e.rot||-3}}deg) scale(${{a}})">${{e.texto}}</div>`;
    }} else if(e.tipo==='carimbo'){{
      const s=1.6-0.6*out(k/0.25);
      dom+=`<div class="carimbo" style="left:${{e.x}}px;top:${{e.y}}px;font-size:${{e.tam||96}}px;opacity:${{o}};transform:translate(-50%,-50%) rotate(${{e.rot||-12}}deg) scale(${{s}})">${{e.texto}}</div>`;
    }} else if(e.tipo==='texto'){{
      dom+=`<div class="txt" style="left:${{e.x}}px;top:${{e.y}}px;font-size:${{e.tam||100}}px;color:${{e.cor||'#141414'}};opacity:${{o}};transform:translate(-50%,-50%) scale(${{0.85+0.15*a}})">${{e.texto}}</div>`;
    }} else if(e.tipo==='fio'){{
      const [x1,y1]=e.de,[x2,y2]=e.ate,p=out(k/0.6),mx=(x1+x2)/2,my=Math.max(y1,y2)+90;
      const L=2000;
      svg+=`<path d="M${{x1}} ${{y1}} Q${{mx}} ${{my}} ${{x2}} ${{y2}}" fill="none" stroke="#d1202b" stroke-width="7" stroke-dasharray="${{L}}" stroke-dashoffset="${{L*(1-p)}}"/>
            <circle cx="${{x1}}" cy="${{y1}}" r="13" fill="#d1202b" stroke="#7a0d14" stroke-width="4"/>`+(p>0.98?`<circle cx="${{x2}}" cy="${{y2}}" r="13" fill="#d1202b" stroke="#7a0d14" stroke-width="4"/>`:'');
    }} else if(e.tipo==='pinos'){{
      // "mapa": mancha de território + estradas
      svg+=`<path d="M190 520 Q330 380 560 430 Q820 400 900 600 Q960 820 860 1030 Q700 1210 470 1170 Q250 1150 180 950 Q110 720 190 520Z" fill="#dbe7c9" stroke="#161616" stroke-width="7"/>
            <path d="M200 760 Q520 640 900 820 M420 450 Q470 800 560 1160 M260 1040 Q600 900 850 980" fill="none" stroke="#f8f4ea" stroke-width="16"/>`;
      for(const p of e.itens){{
        const kp=t-p.t0; if(kp<0) continue; const ap=back(kp/0.4), cor=p.cinza?'#8d8a80':'#d1202b';
        svg+=`<g transform="translate(${{p.x}},${{p.y}}) scale(${{ap}})"><path d="M0 0 C-30 -40 -34 -58 -34 -76 A34 34 0 1 1 34 -76 C34 -58 30 -40 0 0Z" fill="${{cor}}" stroke="#161616" stroke-width="5"/><circle cx="0" cy="-76" r="12" fill="#fff"/></g>`;
        dom+=`<div class="pino-t" style="left:${{p.x}}px;top:${{p.y+14}}px;opacity:${{out(kp/0.3)}};transform:translateX(-50%) rotate(${{p.rot||-2}}deg);background:${{p.cinza?'#5b5850':'#141414'}}">${{p.texto}}</div>`;
      }}
    }} else if(e.tipo==='pessoas'){{
      const n=e.n,c=e.colunas,esp=e.esp||118,s=e.esc||1,x0=e.x-(c-1)*esp/2;
      for(let i=0;i<n;i++){{
        const ti=(e.t0||0)+i*(e.passo||0.05),ki=t-ti; if(ki<0) continue;
        let cor='#1b1b1b';
        for(const d of (e.destaques||[])) if(i>=d.de && i<d.ate && t>=d.t0) cor=d.cor;
        svg+=pessoa(x0+(i%c)*esp, e.y+Math.floor(i/c)*(esp*1.05), s*back(ki/0.35), cor);
      }}
    }} else if(e.tipo==='celular'){{
      if(k<0) continue;
      const s=back(k/0.45);
      svg+=`<g transform="translate(${{e.x}},${{e.y}}) scale(${{s}})"><rect x="-300" y="-470" width="600" height="940" rx="70" fill="#1d1f24" stroke="#111" stroke-width="8"/>
            <rect x="-268" y="-420" width="536" height="840" rx="34" fill="#efe7dc"/><rect x="-268" y="-420" width="536" height="96" rx="34" fill="#1f6f5c"/>
            <rect x="-268" y="-360" width="536" height="36" fill="#1f6f5c"/><circle cx="-210" cy="-372" r="26" fill="#cfd8dc"/>
            <rect x="-170" y="-390" width="170" height="20" rx="10" fill="#e8f3ef"/><rect x="-170" y="-362" width="110" height="14" rx="7" fill="#a7d3c6"/></g>`;
      let y=e.y-290;
      for(const b of e.baloes){{
        const kb=t-b.t0; if(kb<0) continue; const ob=out(kb/0.3);
        const dir=b.lado!=='esq', larg=b.larg||430;
        const x=dir? e.x+250-larg : e.x-250;
        const ico=b.unica?`<span style="display:inline-block;width:34px;height:34px;border:5px dotted #54656f;border-radius:50%;vertical-align:-6px;margin-right:12px"></span>`:'';
        dom+=`<div class="balao" style="left:${{x}}px;top:${{y+20*(1-ob)}}px;width:${{larg}}px;opacity:${{ob}};background:${{dir?'#d9fdd3':'#fff'}}">${{ico}}${{b.texto}}${{b.hora?`<span class="hora">${{b.hora}}</span>`:''}}</div>`;
        y+=b.alt||150;
      }}
    }}
  }}
  document.getElementById('c').innerHTML=fundo()+`<svg width="${{W}}" height="${{H}}" style="position:absolute;inset:0">${{svg}}</svg>`+dom;
}}
document.body.dataset.ok=1;
</script></body></html>"""


class Explicativo:
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        self._b = self._pw.chromium.launch()
        self.pg = self._b.new_page(viewport={"width": W, "height": H})
        tmp = BASE / "_explicativo.html"
        tmp.write_text(html(), encoding="utf-8")
        self.pg.goto(tmp.as_uri()); self.pg.wait_for_selector("body[data-ok]")
        self.pg.evaluate("document.fonts.ready")
        tmp.unlink()
        return self

    def quadro(self, cena, t):
        from PIL import Image
        self.pg.evaluate("([c,t])=>render(c,t)", [cena, t])
        return Image.open(io.BytesIO(self.pg.screenshot(type="jpeg", quality=92))).convert("RGB")

    def __exit__(self, *a):
        self._b.close(); self._pw.stop()
