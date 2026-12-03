"""Monta o reels do caso Vaguinho Neguinho: narração + cenas (print, foto, letreiros) + legenda palavra a palavra.
Depois aplica as camadas da Folha (intro de 5 s e assinatura fixa) com tools/reels.py.

  python3 reporter/vaguinho/montar.py
"""
import json, math, pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

RAIZ = pathlib.Path(__file__).resolve().parents[2]
D = RAIZ / "reporter/vaguinho"
FONTES = RAIZ / "tools/fonts"
W, H, FPS = 1080, 1920, 30
GAP = 0.25  # respiro entre trechos da narração
AZUL, AZUL_ESC, VERM, BRANCO = (25, 103, 247), (14, 26, 72), (226, 35, 45), (255, 255, 255)

PRINT = Image.open(RAIZ / "fotos/busca/vaguinho-neguinho/02.jpg").convert("RGB")
FOTO = Image.open(RAIZ / "fotos/busca/vaguinho-neguinho/01.jpg").convert("RGB")


def fonte(peso, tam):
    return ImageFont.truetype(str(FONTES / f"Saira-{peso}.ttf"), tam)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def cobrir(img, w, h, zoom=1.0, foco=(0.5, 0.5)):
    """Redimensiona para cobrir w x h, com zoom e ponto de foco (0-1)."""
    s = max(w / img.width, h / img.height) * zoom
    r = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x = int((r.width - w) * foco[0]); y = int((r.height - h) * foco[1])
    return r.crop((x, y, x + w, y + h))


def fundo_desfocado(img):
    f = cobrir(img, W, H).filter(ImageFilter.GaussianBlur(40))
    return Image.blend(f, Image.new("RGB", (W, H), AZUL_ESC), 0.55)


FUNDO_PRINT = fundo_desfocado(PRINT)
MSG_COBRAR = PRINT.crop((712, 15, 1527, 315))    # "Tô até meio bolado..." + "Coloca pra cobrar desarmado"
MSG_ABERTA = PRINT.crop((712, 375, 1527, 645))   # "Mensagem aberta" (visualização única)
FOTO_RUA = PRINT.crop((0, 0, 700, 676))         # vereador na rua (lado esquerdo da montagem)
FUNDO_FOTO = fundo_desfocado(FOTO)


def tarja(d, xy, txt, f, cor_fundo, cor_txt=BRANCO, pad=(22, 10)):
    x, y = xy
    b = d.textbbox((0, 0), txt, font=f)
    w, h = b[2] - b[0], b[3] - b[1]
    d.rectangle((x, y, x + w + 2 * pad[0], y + h + 2 * pad[1] + 8), fill=cor_fundo)
    d.text((x + pad[0] - b[0], y + pad[1] - b[1] + 4), txt, font=f, fill=cor_txt)
    return y + h + 2 * pad[1] + 8


def entra(t, t0, dur=0.35):
    return ease((t - t0) / dur)


def credito(d, txt):
    d.text((W - 40, 1238), txt, font=fonte("Regular", 26), fill=(255, 255, 255, 200), anchor="rs")


# ---------- cenas: função(t_local, dur, marcas) -> Image RGB ----------
# marcas: tempo (s, local ao trecho) em que cada palavra começa, para sincronizar letreiros

def cena_print(t, dur, m, recorte, rotulo, sub=None):
    img = FUNDO_PRINT.copy()
    z = 1.0 + 0.06 * (t / dur)
    w = int(1020 * z); h = int(recorte.height * w / recorte.width)
    card = ImageOps.expand(recorte.resize((w, h), Image.LANCZOS), border=6, fill=BRANCO)
    img.paste(card, ((W - card.width) // 2, 820 - card.height // 2))
    d = ImageDraw.Draw(img, "RGBA")
    a = entra(t, 0.2)
    if a > 0:
        tarja(d, (30, int(820 - card.height // 2 - 90 - 20 * (1 - a))), rotulo, fonte("ExtraBold", 40), VERM)
    if sub and t > sub[1]:
        tarja(d, (30, 820 + card.height // 2 + 24), sub[0], fonte("Bold", 38), AZUL)
    credito(d, "Imagem: reprodução/Tempo Real RJ")
    return img


def cena_foto(t, dur, m, textos, pb=False, foto=None, cred="Foto: reprodução/Folha de S.Paulo"):
    foto = foto or FOTO
    img = FUNDO_FOTO.copy()
    z = 1.05 + 0.08 * (t / dur)
    f = cobrir(foto, W, 760, zoom=z, foco=(0.5, 0.35))
    if pb:
        f = ImageOps.grayscale(f).convert("RGB")
    img.paste(f, (0, 380))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 1140, W, 1142), fill=VERM)
    credito(d, cred)
    y = 1180
    for (txt, t0, peso, tam, cor) in textos:
        if t >= t0:
            a = entra(t, t0)
            yy = int(y + 30 * (1 - a))
            y = tarja(d, (40, yy), txt, fonte(peso, tam), cor) + 14
    return img


def cena_lista(t, dur, m, titulo, grupos):
    img = FUNDO_FOTO.copy()
    d = ImageDraw.Draw(img, "RGBA")
    tarja(d, (40, 470), titulo, fonte("ExtraBold", 46), VERM)
    y = 610
    for (cab, itens) in grupos:
        if t >= itens[0][1] - 0.3:
            d.text((44, y), cab, font=fonte("Bold", 34), fill=(190, 205, 255))
            y += 56
            for nome, t0 in itens:
                if t >= t0:
                    a = entra(t, t0, 0.25)
                    x = int(44 - 40 * (1 - a))
                    d.rectangle((x, y + 18, x + 18, y + 36), fill=VERM)
                    d.text((x + 40, y), nome.upper(), font=fonte("ExtraBold", 64), fill=BRANCO)
                y += 86
            y += 30
    return img


def cena_numeros(t, dur, m, linhas):
    img = FUNDO_FOTO.copy()
    d = ImageDraw.Draw(img, "RGBA")
    y = 480
    for (txt, t0, peso, tam, cor) in linhas:
        if t >= t0:
            a = entra(t, t0)
            yy = int(y + 30 * (1 - a))
            if cor:
                y = tarja(d, (40, yy), txt, fonte(peso, tam), cor) + 26
            else:
                d.text((44, yy), txt, font=fonte(peso, tam), fill=BRANCO)
                b = d.textbbox((44, yy), txt, font=fonte(peso, tam))
                y = b[3] + 26
    return img


def cena_final(t, dur, m, linhas, pergunta, t_perg):
    img = cena_foto(t, dur, m, [], pb=True)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 380, W, 1140), fill=(14, 26, 72, 150))
    y = 1180
    for txt, t0 in linhas:
        if t >= t0:
            y = tarja(d, (40, y), txt, fonte("Bold", 38), AZUL) + 14
    if t >= t_perg:
        a = entra(t, t_perg, 0.4)
        f = fonte("Black", 78)
        yy = int(560 + 40 * (1 - a))
        for ln in pergunta:
            d.text((W // 2, yy), ln, font=f, fill=BRANCO, anchor="mt", stroke_width=2, stroke_fill=AZUL_ESC)
            yy += 92
        d.text((W // 2, yy + 20), "COMENTA AQUI", font=fonte("ExtraBold", 50), fill=(255, 210, 60), anchor="mt")
    return img


# ---------- roteiro visual ----------

def marca(pal, alvo, n=1):
    """Tempo de início da n-ésima palavra que começa com `alvo` (sem acento/pontuação)."""
    import unicodedata
    def norm(s):
        return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalnum())
    k = 0
    for p in pal:
        if norm(p["w"]).startswith(norm(alvo)):
            k += 1
            if k == n:
                return p["s"]
    raise SystemExit(f"palavra não achada: {alvo}")


def cenas(P):
    return {
        "s1": lambda t, d: cena_print(t, d, P["s1"], MSG_COBRAR, "MENSAGEM NA DENÚNCIA DO MPRJ"),
        "s2": lambda t, d: cena_foto(t, d, P["s2"], [
            ("VAGUINHO NEGUINHO (PRD)", 0.0, "ExtraBold", 50, AZUL),
            ("13.587 VOTOS EM 2024", marca(P["s2"], "treze"), "Black", 64, AZUL_ESC),
            ("PRESO EM FORTALEZA", marca(P["s2"], "preso"), "Black", 64, VERM)]),
        "s3": lambda t, d: cena_foto(t, d, P["s3"], [
            ("SEGUNDO O MPRJ:", 0.0, "Bold", 40, AZUL),
            ("BRAÇO POLÍTICO DA MILÍCIA", marca(P["s3"], "braço"), "Black", 56, VERM),
            ("DE JUNINHO VARÃO, FORAGIDO", marca(P["s3"], "Juninho"), "ExtraBold", 44, AZUL_ESC)],
            foto=FOTO_RUA, cred="Imagem: reprodução/Tempo Real RJ"),
        "s4": lambda t, d: cena_lista(t, d, P["s4"], "COBRANÇA DE TAXA", [
            ("Comerciantes, mototaxistas e vans em:", [("Grama", marca(P["s4"], "Grama")),
                                                       ("Miguel Couto", marca(P["s4"], "Miguel")),
                                                       ("Figueira", marca(P["s4"], "Figueira"))]),
            ("E queria chegar em:", [("Vila de Cava", marca(P["s4"], "Vila")),
                                     ("Posse", marca(P["s4"], "Posse")),
                                     ("Cerâmica", marca(P["s4"], "Cerâmica"))])]),
        "s5": lambda t, d: cena_print(t, d, P["s5"], MSG_ABERTA, "RESPOSTAS DE VISUALIZAÇÃO ÚNICA",
                                      sub=("Segundo o MPRJ, do vereador ao chefe local", marca(P["s5"], "vereador"))),
        "s6": lambda t, d: cena_numeros(t, d, P["s6"], [
            ("25", 0.0, "Black", 220, None),
            ("DENUNCIADOS", 0.2, "Black", 72, VERM),
            ("4 PMs", marca(P["s6"], "quatro"), "ExtraBold", 64, AZUL),
            ("1 policial civil", marca(P["s6"], "um"), "ExtraBold", 64, AZUL),
            ("2 policiais penais", marca(P["s6"], "dois"), "ExtraBold", 64, AZUL),
            ("R$ 190 MIL APREENDIDOS", marca(P["s6"], "cento"), "Black", 64, VERM)]),
        "s7": lambda t, d: cena_foto(t, d, P["s7"], [
            ("SETEMBRO DE 2026", 0.0, "Bold", 40, AZUL),
            ("TRE-RJ BARROU A CANDIDATURA", marca(P["s7"], "barrado"), "Black", 52, VERM),
            ("indícios de ligação com o crime organizado", marca(P["s7"], "indícios"), "Bold", 38, AZUL_ESC)], pb=True),
        "s8": lambda t, d: cena_final(t, d, P["s8"], [
            ("Defesa não se manifestou", 0.0), ("Câmara não vai comentar", marca(P["s8"], "Câmara"))],
            ["A CÂMARA TEM QUE", "AFASTAR O", "VEREADOR?"], marca(P["s8"], "aí")),
    }


# ---------- legenda (ASS) ----------

def ass_tempo(s):
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"


def legenda(P, inicios, caminho):
    linhas = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "",
              "[V4+ Styles]",
              "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
              "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
              "Style: L,Saira ExtraBold,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,330,1",
              "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for sid, t0 in inicios.items():
        pal = P[sid]
        # blocos de até 3 palavras; a palavra falada fica amarela
        blocos, cur = [], []
        for p in pal:
            cur.append(p)
            if len(cur) == 3 or p["w"].endswith((".", ",", "?", ":")):
                blocos.append(cur); cur = []
        if cur:
            blocos.append(cur)
        for b in blocos:
            for i, p in enumerate(b):
                ini = t0 + p["s"]
                fim = t0 + (b[i + 1]["s"] if i + 1 < len(b) else p["e"] + 0.15)
                txt = " ".join(("{\\c&H3CD2FF&}" + q["w"].upper() + "{\\c&HFFFFFF&}") if j == i else q["w"].upper()
                               for j, q in enumerate(b))
                linhas.append(f"Dialogue: 0,{ass_tempo(ini)},{ass_tempo(fim)},L,,0,0,0,,{txt}")
    pathlib.Path(caminho).write_text("\n".join(linhas), encoding="utf-8")


def main():
    R = json.load(open(D / "roteiro.json"))
    P = json.load(open(D / "narracao/palavras.json"))
    durs = {s["id"]: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                     "-of", "csv=p=0", str(D / f"narracao/{s['id']}.wav")])) for s in R}
    inicios, t = {}, 0.4  # 0,4 s de silêncio no começo para o "plim" da notificação
    for s in R:
        inicios[s["id"]] = t; t += durs[s["id"]] + GAP
    total = t + 0.6
    C = cenas(P)

    # áudio: plim + trechos nas posições certas
    tmp = D / "tmp"; tmp.mkdir(exist_ok=True)
    entradas, filtros = ["-f", "lavfi", "-t", "0.35", "-i", "sine=frequency=1320:sample_rate=44100"], ["[0:a]volume=0.25,afade=t=out:st=0.05:d=0.3[p]"]
    mix = ["[p]"]
    for k, s in enumerate(R, start=1):
        entradas += ["-i", str(D / f"narracao/{s['id']}.wav")]
        ms = int(inicios[s["id"]] * 1000)
        filtros.append(f"[{k}:a]adelay={ms}|{ms}[a{k}]"); mix.append(f"[a{k}]")
    filtros.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,apad=whole_dur={total}[out]")
    audio = tmp / "audio.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex", ";".join(filtros),
                    "-map", "[out]", "-t", f"{total}", str(audio)], check=True)

    ass = tmp / "legenda.ass"; legenda(P, inicios, ass)

    # vídeo: quadros das cenas
    bruto = tmp / "bruto.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(audio),
                           "-vf", f"subtitles={ass}:fontsdir={FONTES}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(bruto)], stdin=subprocess.PIPE)
    ordem = [s["id"] for s in R]
    n = int(total * FPS)
    for i in range(n):
        tt = i / FPS
        atual = ordem[0]
        for sid in ordem:
            if tt >= inicios[sid] - (0.4 if sid == ordem[0] else GAP):
                atual = sid
        tl = tt - inicios[atual]
        dur = durs[atual]
        ff.stdin.write(C[atual](max(0.0, tl), dur).tobytes())
        if i % (FPS * 10) == 0:
            print(f"  {tt:.0f}s / {total:.0f}s", flush=True)
    ff.stdin.close(); ff.wait()

    sys.path.insert(0, str(RAIZ / "tools"))
    import reels
    camadas = D / "camadas"
    final = D / "reels_vaguinho.mp4"
    reels.aplicar_no_video(bruto, camadas / "reels-1-intro-5s.png", camadas / "reels-2-fixo.png", final)
    print("pronto:", final, f"{total:.1f}s")


if __name__ == "__main__":
    main()
