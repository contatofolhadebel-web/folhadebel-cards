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


def quebra(d, txt, f, largura):
    linhas, cur = [], ""
    for p in txt.split():
        tst = (cur + " " + p).strip()
        if d.textlength(tst, font=f) <= largura or not cur:
            cur = tst
        else:
            linhas.append(cur); cur = p
    return linhas + [cur]


# degradê escuro embaixo (e leve em cima) para o texto ler bem sobre a foto
_g = Image.new("L", (1, H))
for y in range(H):
    a = 0.0
    if y > 760:
        a = min(1.0, (y - 760) / 700) * 215
    if y < 300:
        a = max(a, (300 - y) / 300 * 90)
    _g.putpixel((0, y), int(a))
DEGRADE = Image.merge("RGBA", (Image.new("L", (W, H), 6), Image.new("L", (W, H), 10), Image.new("L", (W, H), 30), _g.resize((W, H))))


def tela_cheia(foto, t, dur, foco=(0.5, 0.3), pb=False, escurece=0.0):
    z = 1.04 + 0.08 * (t / dur)
    f = cobrir(foto, W, H, zoom=z, foco=foco).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    if pb:
        f = ImageOps.grayscale(f).convert("RGB")
    f = f.convert("RGBA")
    if escurece:
        f.alpha_composite(Image.new("RGBA", (W, H), (8, 14, 40, int(255 * escurece))))
    f.alpha_composite(DEGRADE)
    return f


def credito(d, txt, y=330):
    d.text((W - 36, y), txt, font=fonte("Regular", 26), fill=(255, 255, 255, 210), anchor="rs")


def bloco(d, t, itens, y=1030):
    """Texto de manchete no terço de baixo. itens: (texto, t0, tipo) com tipo tag | tit | alerta | sub."""
    for txt, t0, tipo in itens:
        if t < t0:
            continue
        a = entra(t, t0)
        yy = int(y + 26 * (1 - a))
        if tipo == "tag":
            y = tarja(d, (44, yy), txt, fonte("ExtraBold", 38), VERM) + 18
        elif tipo == "alerta":
            y = tarja(d, (44, yy), txt, fonte("Black", 62), VERM) + 16
        elif tipo == "tit":
            f = fonte("Black", 76)
            for ln in quebra(d, txt.upper(), f, W - 100):
                d.text((44, yy), ln, font=f, fill=BRANCO)
                yy += 84
            y = yy + 12
        else:
            f = fonte("SemiBold", 42)
            for ln in quebra(d, txt, f, W - 100):
                d.text((46, yy), ln, font=f, fill=(225, 232, 255))
                yy += 54
            y = yy + 10
    return y


def balao(img, d, txt, y, verde=True, hora=None, icone=False, t=0, t0=0):
    """Balão de WhatsApp (reconstituição) — verde = enviada pelo celular apreendido."""
    if t < t0:
        return y
    a = entra(t, t0, 0.3)
    f = fonte("Medium", 50)
    larg = 860
    linhas = quebra(d, txt, f, larg - 80)
    h = 40 + 64 * len(linhas) + (30 if hora else 0)
    x1 = W - 70 - larg if verde else 70
    yy = int(y + 30 * (1 - a))
    cor = (217, 253, 211) if verde else (255, 255, 255)
    d.rounded_rectangle((x1, yy, x1 + larg, yy + h), radius=26, fill=cor + (int(255 * a),))
    tx = x1 + 34
    if icone:
        cx, cy, r = tx + 22, yy + 20 + 32, 20
        for k in range(0, 360, 45):
            d.arc((cx - r, cy - r, cx + r, cy + r), k, k + 28, fill=(80, 90, 95), width=5)
        tx += 64
    for i, ln in enumerate(linhas):
        d.text((tx, yy + 20 + 64 * i), ln, font=f, fill=(17, 27, 33))
    if hora:
        d.text((x1 + larg - 30, yy + h - 14), hora, font=fonte("Regular", 30), fill=(100, 110, 115), anchor="rs")
    return yy + h + 26


def cena_msgs(t, dur, baloes, itens, rotulo, y0=560):
    img = FUNDO_PRINT.copy().convert("RGBA")
    img.alpha_composite(DEGRADE)
    d = ImageDraw.Draw(img, "RGBA")
    if t >= 0.1:
        tarja(d, (70, y0 - 84), rotulo, fonte("ExtraBold", 34), VERM)
    y = y0
    for b in baloes:
        y = balao(img, d, t=t, y=y, **b)
    bloco(d, t, itens, y=max(y + 30, 1030))
    credito(d, "Reprodução das mensagens citadas na denúncia do MPRJ", y=y0 - 100)
    return img.convert("RGB")


def cena_foto(t, dur, foto, itens, foco=(0.5, 0.3), pb=False, cred="Foto: reprodução/Folha de S.Paulo", y=1030):
    img = tela_cheia(foto, t, dur, foco=foco, pb=pb)
    d = ImageDraw.Draw(img, "RGBA")
    credito(d, cred)
    bloco(d, t, itens, y=y)
    return img.convert("RGB")


def cena_lista(t, dur, foto, tag, grupos, foco):
    img = tela_cheia(foto, t, dur, foco=foco, escurece=0.55)
    d = ImageDraw.Draw(img, "RGBA")
    tarja(d, (44, 440), tag, fonte("ExtraBold", 40), VERM)
    y = 560
    for cab, itens in grupos:
        if t >= itens[0][1] - 0.4:
            d.text((48, y), cab, font=fonte("SemiBold", 40), fill=(200, 212, 255)); y += 64
            for nome, t0 in itens:
                if t >= t0:
                    a = entra(t, t0, 0.25)
                    d.text((int(48 - 40 * (1 - a)), y), nome.upper(), font=fonte("Black", 90), fill=BRANCO)
                y += 104
            y += 36
    credito(d, "Imagem: reprodução/Tempo Real RJ")
    return img.convert("RGB")


def cena_numeros(t, dur, linhas):
    img = tela_cheia(FOTO, t, dur, pb=True, escurece=0.7)
    d = ImageDraw.Draw(img, "RGBA")
    y = 430
    for txt, t0, tam, cor in linhas:
        if t < t0:
            continue
        a = entra(t, t0)
        yy = int(y + 26 * (1 - a))
        if cor:
            y = tarja(d, (44, yy), txt, fonte("Black", tam), cor) + 22
        else:
            d.text((40, yy), txt, font=fonte("Black", tam), fill=BRANCO)
            y = d.textbbox((40, yy), txt, font=fonte("Black", tam))[3] + 24
    credito(d, "Foto: reprodução/Folha de S.Paulo")
    return img.convert("RGB")


def cena_final(t, dur, linhas, pergunta, t_perg):
    img = tela_cheia(FOTO, t, dur, pb=True, escurece=0.6)
    d = ImageDraw.Draw(img, "RGBA")
    credito(d, "Foto: reprodução/Folha de S.Paulo")
    y = 500
    for txt, t0 in linhas:
        if t >= t0:
            y = tarja(d, (44, y), txt, fonte("ExtraBold", 46), AZUL) + 18
    if t >= t_perg:
        a = entra(t, t_perg, 0.4)
        f = fonte("Black", 92)
        yy = int(820 + 40 * (1 - a))
        for ln in pergunta:
            d.text((W // 2, yy), ln, font=f, fill=BRANCO, anchor="mt")
            yy += 104
        tarja(d, (W // 2 - 190, yy + 24), "COMENTA AQUI", fonte("Black", 56), VERM)
    return img.convert("RGB")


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


RUA = (0.33, 0.25)


def cenas(P):
    MSG1 = dict(txt="Tô até meio bolado de botar os mlk pra cobrar.", t0=0.15)
    MSG2 = dict(txt="Coloca pra cobrar desarmado", t0=0.9)
    return {
        # gancho: fica entre o logo e o título da intro de 5 s
        "s1": lambda t, d: cena_msgs(t, d, [MSG1, MSG2], [], "MENSAGENS NA DENÚNCIA DO MPRJ", y0=600),
        "s2": lambda t, d: cena_foto(t, d, FOTO, [
            ("VAGUINHO NEGUINHO (PRD)", 0.0, "tag"),
            ("13.587 votos em 2024", marca(P["s2"], "treze"), "tit"),
            ("PRESO EM FORTALEZA", marca(P["s2"], "preso"), "alerta")]),
        "s3": lambda t, d: cena_foto(t, d, FOTO_RUA, [
            ("SEGUNDO O MPRJ", 0.0, "tag"),
            ("Braço político da milícia", marca(P["s3"], "braço"), "tit"),
            ("de Juninho Varão, que segue foragido", marca(P["s3"], "Juninho"), "sub")],
            foco=RUA, cred="Imagem: reprodução/Tempo Real RJ"),
        "s4": lambda t, d: cena_lista(t, d, FOTO_RUA, "COBRANÇA DE TAXA", [
            ("Comércio, mototáxi e vans em:", [("Grama", marca(P["s4"], "Grama")),
                                               ("Miguel Couto", marca(P["s4"], "Miguel")),
                                               ("Figueira", marca(P["s4"], "Figueira"))]),
            ("E queria chegar em:", [("Vila de Cava", marca(P["s4"], "Vila")),
                                     ("Posse", marca(P["s4"], "Posse")),
                                     ("Cerâmica", marca(P["s4"], "Cerâmica"))])], foco=RUA),
        "s5": lambda t, d: cena_msgs(t, d, [
            dict(txt="Mensagem aberta", verde=False, hora="09:46", icone=True, t0=0.2),
            dict(txt="Mensagem aberta", verde=False, hora="09:47", icone=True, t0=0.6)],
            [("SEGUNDO O MPRJ", marca(P["s5"], "vereador"), "tag"),
             ("O vereador respondia com visualização única", marca(P["s5"], "vereador"), "tit")],
            "RESPOSTAS AO CHEFE LOCAL DO GRUPO", y0=600),
        "s6": lambda t, d: cena_numeros(t, d, [
            ("25", 0.0, 260, None),
            ("DENUNCIADOS", 0.2, 80, VERM),
            ("4 PMs", marca(P["s6"], "quatro"), 72, AZUL),
            ("1 policial civil", marca(P["s6"], "um"), 72, AZUL),
            ("2 policiais penais", marca(P["s6"], "dois"), 72, AZUL),
            ("R$ 190 MIL APREENDIDOS", marca(P["s6"], "cento"), 66, VERM)]),
        "s7": lambda t, d: cena_foto(t, d, FOTO, [
            ("SETEMBRO DE 2026", 0.0, "tag"),
            ("TRE-RJ barrou a candidatura", marca(P["s7"], "barrado"), "tit"),
            ("por indícios de ligação com o crime organizado", marca(P["s7"], "indícios"), "sub")], pb=True),
        "s8": lambda t, d: cena_final(t, d, [
            ("Defesa não se manifestou", 0.0), ("Câmara não vai comentar", marca(P["s8"], "Câmara"))],
            ["A CÂMARA TEM", "QUE AFASTAR O", "VEREADOR?"], marca(P["s8"], "aí")),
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
              "Style: L,Saira ExtraBold,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,250,1",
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
        for k, b in enumerate(blocos):
            prox = blocos[k + 1][0]["s"] if k + 1 < len(blocos) else None
            for i, p in enumerate(b):
                ini = t0 + p["s"]
                if i + 1 < len(b):
                    fim = t0 + b[i + 1]["s"]
                else:
                    fim = t0 + (min(p["e"] + 0.15, prox) if prox is not None else p["e"] + 0.15)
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
    sys.path.insert(0, str(RAIZ / "tools")); sys.path.insert(0, str(D))
    from explicativo import Explicativo
    import cenas_explicativas as CE
    EXP = {sid: f(P[sid]) for sid, f in CE.CENAS.items()}
    ex = Explicativo().__enter__()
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
        quadro = ex.quadro(EXP[atual], max(0.0, tl)) if atual in EXP else C[atual](max(0.0, tl), dur)
        ff.stdin.write(quadro.tobytes())
        if i % (FPS * 10) == 0:
            print(f"  {tt:.0f}s / {total:.0f}s", flush=True)
    ff.stdin.close(); ff.wait()
    ex.__exit__(None, None, None)

    import reels
    camadas = D / "camadas"
    final = D / "reels_vaguinho.mp4"
    reels.aplicar_no_video(bruto, camadas / "reels-1-intro-5s.png", camadas / "reels-2-fixo.png", final)
    print("pronto:", final, f"{total:.1f}s")


if __name__ == "__main__":
    main()
