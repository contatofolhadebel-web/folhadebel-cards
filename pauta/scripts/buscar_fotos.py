#!/usr/bin/env python3
"""Folha de Bel: busca fotos recentes de pessoas em notícias, via Google (Gemini + Google Search).

Para cada nome, o Gemini pesquisa no Google notícias recentes; o script abre cada
matéria, pega a foto principal (og:image), descarta logos, imagens pequenas e
matérias que não citam a pessoa, e monta um painel numerado para escolher.

Uso:
  python3 tools/buscar_fotos.py "Eduardo Paes" "Douglas Ruas"
  python3 tools/buscar_fotos.py "Eduardo Paes" --n 10 --out fotos/busca

Saída (por pessoa): <out>/<nome>/01.jpg, 02.jpg..., painel.jpg e fontes.json
(data, URL da matéria e veículo de cada foto, para crédito). Mais recentes primeiro;
matérias com data mais velha que --dias (padrão 180) ficam de fora.

A chave do Gemini vem do segredo de rede do ambiente (header x-goog-api-key em
generativelanguage.googleapis.com); se GEMINI_API_KEY estiver definida, é usada.
"""
import argparse, datetime, hashlib, io, json, os, re, sys, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = Path(__file__).parent
MODELO = os.environ.get("GEMINI_TEXT_MODEL", "gemini-3.8-flash")
API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36",
      "Accept-Language": "pt-BR,pt;q=0.9"}
LADO_MIN = 500
BLOQUEADOS = ("youtube.com", "youtu.be", "instagram.com", "facebook.com", "x.com",
              "twitter.com", "tiktok.com", "wikipedia.org", "wikimedia.org", "gettyimages",
              "shutterstock", "alamy", "istockphoto")
PAGINA_TEMA = re.compile(r"/(noticias-sobre|tudo-sobre|folha-topicos|topicos?|tags?|temas?|assunto|fotos|autor)/", re.I)
LIXO_IMG = re.compile(r"logo|facebook|default|placeholder|share|avatar|icon|sprite|"
                      r"img_facebook|og-image-padrao|brand", re.I)
CONSULTAS = [
    "notícias mais recentes sobre {nome} (últimas semanas), matérias com foto dele(a)",
    "{nome} agenda, evento ou entrevista recente: notícias com foto",
    "{nome} hoje: últimas notícias",
    "{nome} declarações desta semana: notícias de jornais do Rio de Janeiro",
    "fotos recentes de {nome} em jornais e portais de notícias",
]


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", sem_acento(s)).strip("-")


def baixar(url, limite=None, timeout=20):
    resp = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)
    return resp.geturl(), resp.read(limite) if limite else resp.read()


def gemini_fontes(consulta):
    corpo = {"contents": [{"parts": [{"text": consulta}]}], "tools": [{"google_search": {}}]}
    cab = {"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "proxy")}
    req = urllib.request.Request(API.format(MODELO), data=json.dumps(corpo).encode(), headers=cab)
    r = json.load(urllib.request.urlopen(req, timeout=180))
    chunks = r.get("candidates", [{}])[0].get("groundingMetadata", {}).get("groundingChunks", [])
    return [c["web"]["uri"] for c in chunks if c.get("web", {}).get("uri")]


def meta(html, *props):
    for p in props:
        for pad in (rf'<meta[^>]+(?:property|name)=["\']{p}["\'][^>]*content=["\']([^"\']+)',
                    rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\']{p}["\']'):
            m = re.search(pad, html, re.I)
            if m:
                return unescape(m.group(1)).strip()
    return None


def candidato(uri, nome):
    """Abre a matéria e devolve a foto principal, se servir."""
    try:
        final, html = baixar(uri, 600_000)
    except Exception:
        return None
    dominio = urllib.parse.urlparse(final).netloc.removeprefix("www.")
    if any(b in dominio for b in BLOQUEADOS) or PAGINA_TEMA.search(urllib.parse.urlparse(final).path):
        return None
    html = html.decode("utf-8", "ignore")
    titulo = meta(html, "og:title", "twitter:title") or ""
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    texto_ref = sem_acento(titulo + " " + (m.group(1) if m else "") + " " + final)
    sobrenome = sem_acento(nome.split()[-1])
    if sobrenome not in texto_ref:
        return None
    img = meta(html, "og:image", "og:image:url", "twitter:image", "twitter:image:src")
    if not img or LIXO_IMG.search(img):
        return None
    img = urllib.parse.urljoin(final, img)
    try:
        _, dados = baixar(img, 15_000_000)
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(dados))).convert("RGB")
    except Exception:
        return None
    if min(im.size) < LADO_MIN or parece_logo(im):
        return None
    data = (meta(html, "article:published_time", "og:published_time", "datePublished", "pubdate")
            or (re.search(r'"datePublished"\s*:\s*"([^"]+)"', html) or [None, None])[1] or "")[:10]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", data):
        m = re.search(r"/(20\d\d)/(\d\d)/(\d\d)/", final)
        data = "-".join(m.groups()) if m else ""
    return {"imagem": im, "hash": hashlib.md5(im.resize((16, 16)).tobytes()).hexdigest(),
            "materia": final, "veiculo": dominio, "titulo": unescape(titulo)[:160],
            "foto_url": img, "tamanho": f"{im.width}x{im.height}", "data": data}


def parece_logo(im):
    """Logos e artes chapadas têm poucas cores; foto de gente tem muitas."""
    peq = im.resize((64, 64)).quantize(64)
    usadas = sorted(peq.getcolors(), reverse=True)
    return sum(c for c, _ in usadas[:4]) / 4096 > 0.7


def fonte(tam):
    for f in sorted((BASE / "fonts").glob("*Bold*.ttf")) + sorted((BASE / "fonts").glob("*700*.ttf")) + sorted((BASE / "fonts").glob("*.ttf")):
        return ImageFont.truetype(str(f), tam)
    return ImageFont.load_default()


def painel(itens, nome, saida):
    col, cw, ch, topo = 4, 360, 450, 80
    lin = (len(itens) + col - 1) // col
    tela = Image.new("RGB", (col * cw, topo + lin * ch), (18, 18, 18))
    d = ImageDraw.Draw(tela)
    d.text((20, 20), nome.upper(), font=fonte(40), fill="white")
    fn, fv = fonte(44), fonte(20)
    for i, it in enumerate(itens):
        x, y = (i % col) * cw, topo + (i // col) * ch
        im = ImageOps.fit(it["imagem"], (cw - 12, ch - 52), centering=(0.5, 0.35))
        tela.paste(im, (x + 6, y + 6))
        d.rectangle((x + 6, y + 6, x + 76, y + 64), fill=(200, 16, 30))
        d.text((x + 16, y + 8), f"{i + 1:02d}", font=fn, fill="white")
        d.text((x + 8, y + ch - 42), f"{it['veiculo'][:24]}  {it['data'] or 's/ data'}", font=fv, fill=(200, 200, 200))
    tela.save(saida, quality=88)


def buscar(nome, n, pasta, dias=180):
    uris = []
    for c in CONSULTAS:
        try:
            for u in gemini_fontes(c.format(nome=nome)):
                if u not in uris:
                    uris.append(u)
        except Exception as e:
            print(f"  aviso: busca falhou ({e})", file=sys.stderr)
        if len(uris) >= n * 5:
            break
    with ThreadPoolExecutor(8) as ex:
        achados = [c for c in ex.map(lambda u: candidato(u, nome), uris) if c]
    hoje = datetime.date.today()
    def idade(c):
        try:
            return (hoje - datetime.date.fromisoformat(c["data"])).days
        except ValueError:
            return 9999
    achados = [c for c in achados if idade(c) <= dias or not c["data"]]
    achados.sort(key=idade)
    vistos, itens = set(), []
    for c in achados:
        if c["hash"] in vistos or c["foto_url"] in vistos:
            continue
        vistos |= {c["hash"], c["foto_url"]}
        itens.append(c)
        if len(itens) >= n:
            break
    pasta.mkdir(parents=True, exist_ok=True)
    fontes = []
    for i, it in enumerate(itens, 1):
        arq = pasta / f"{i:02d}.jpg"
        it["imagem"].save(arq, quality=95)
        fontes.append({"n": i, "arquivo": str(arq), **{k: it[k] for k in
                       ("data", "veiculo", "titulo", "materia", "foto_url", "tamanho")}})
    (pasta / "fontes.json").write_text(json.dumps(fontes, ensure_ascii=False, indent=2))
    if itens:
        painel(itens, nome, pasta / "painel.jpg")
    print(f"{nome}: {len(itens)} foto(s) de {len(uris)} matéria(s) -> {pasta}")
    for f in fontes:
        print(f"  {f['n']:02d}  {f['data'] or 's/ data':>10}  {f['tamanho']:>9}  {f['veiculo']}  {f['materia']}")
    return fontes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nomes", nargs="+", help='nomes das pessoas, ex.: "Eduardo Paes"')
    ap.add_argument("--n", type=int, default=8, help="fotos por pessoa (padrão 8)")
    ap.add_argument("--dias", type=int, default=180, help="descarta matérias mais velhas que isso (padrão 180)")
    ap.add_argument("--out", default="fotos/busca", help="pasta de saída (padrão fotos/busca)")
    a = ap.parse_args()
    with ThreadPoolExecutor(len(a.nomes)) as ex:
        list(ex.map(lambda nome: buscar(nome, a.n, Path(a.out) / slug(nome), a.dias), a.nomes))


if __name__ == "__main__":
    main()
