#!/usr/bin/env python3
"""Monta o vídeo-base (1080x1920) do reels sobre Vinícius Drumond: fotos com fundo desfocado,
zoom lento, crédito e letreiros, sobre a narração aprovada. Depois o scripts/reels.py aplica o modelo da Folha."""
import pathlib, subprocess, json
from PIL import Image, ImageDraw, ImageFont

AQUI = pathlib.Path(__file__).resolve().parent
FOTOS = AQUI.parents[1] / "fotos" / "drumond"
V = FOTOS / "ate2025" / "vinicius-drumond"
TMP = AQUI / "tmp"; TMP.mkdir(exist_ok=True)
FONTE = str(AQUI / "scripts" / "fonts" / "Saira-ExtraBold.ttf")
FONTE_R = str(AQUI / "scripts" / "fonts" / "Saira-Bold.ttf")
W, H, FPS = 1080, 1920, 30
AZUL = (36, 104, 236, 255)
PAUSA = 0.35
FG_CENTRO_Y = 640      # foto acima da faixa do meio e do título da abertura
FG_MAX_H = 1000
LETREIRO_Y = 1420      # entre o título (só 0-5 s) e a assinatura (1690)

def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)

AUD = [AQUI / "audio" / f"b{i}.wav" for i in range(5)]
D = [dur(a) + PAUSA for a in AUD]

# (bloco, foto, crédito, fração do bloco)
CENAS = [
    (0, V / "01.jpg", "Reprodução / Folha de S.Paulo", 1.0),
    (1, FOTOS / "vogue-square" / "03.jpg", "Reprodução / Invexo", 1.0),
    (2, V / "03.jpg", "Reprodução / Veja", 0.5),
    (2, V / "04.jpg", "Reprodução / Metrópoles", 0.5),
    (3, V / "09.jpg", "Reprodução / O Dia", 0.5),
    (3, V / "05.jpg", "Reprodução / TMC", 0.5),
    (4, V / "08.jpg", "Reprodução / g1", 0.55),
    (4, V / "01.jpg", "Reprodução / Folha de S.Paulo", 0.45),
]
LETREIROS = {1: ["VOGUE SQUARE", "BARRA DA TIJUCA"],
             2: ["FILHO DE LUIZINHO DRUMOND", "EX-VICE DA IMPERATRIZ"],
             3: ["JULHO DE 2025", "MAIS DE 30 TIROS"],
             4: ["DHC INVESTIGA DISPUTA", "NA CONTRAVENÇÃO"]}


def png_letreiro(linhas, out):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = LETREIRO_Y
    for i, t in enumerate(linhas):
        f = ImageFont.truetype(FONTE, 54 if i == 0 else 46)
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
        pad_x, pad_y = 22, 12
        bw, bh = x1 - x0 + 2 * pad_x, y1 - y0 + 2 * pad_y
        fundo, cor = (AZUL, (255, 255, 255, 255)) if i == 0 else ((255, 255, 255, 255), AZUL)
        d.rectangle([80, y, 80 + bw, y + bh], fill=fundo)
        d.text((80 + pad_x - x0, y + pad_y - y0), t, font=f, fill=cor)
        y += bh + 7
    im.save(out)


def png_credito(txt, fg_h, out):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONTE_R, 24)
    x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=f)
    y = FG_CENTRO_Y + fg_h // 2 + 10
    x = W - 40 - (x1 - x0)
    d.text((x + 2, y + 2), txt, font=f, fill=(0, 0, 0, 160))
    d.text((x, y), txt, font=f, fill=(255, 255, 255, 220))
    im.save(out)


def fg_tamanho(foto):
    w, h = Image.open(foto).size
    fw = W if w >= h else 820
    fh = round(fw * h / w)
    if fh > FG_MAX_H:
        fh = FG_MAX_H; fw = round(fh * w / h)
    return fw - fw % 2, fh - fh % 2


clips = []
for n, (b, foto, cred, frac) in enumerate(CENAS):
    t = D[b] * frac
    frames = round(t * FPS)
    fw, fh = fg_tamanho(foto)
    cred_png = TMP / f"cred{n}.png"; png_credito(cred, fh, cred_png)
    entradas = ["-loop", "1", "-framerate", str(FPS), "-i", str(foto), "-i", str(cred_png)]
    zoom_in = n % 2 == 0
    z = f"1+0.10*on/{frames}" if zoom_in else f"1.10-0.10*on/{frames}"
    filtro = (
        f"[0:v]split[a][b];"
        f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.18:saturation=0.8[bg];"
        f"[b]scale={fw*2}:{fh*2},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={fw}x{fh}:fps={FPS}[fg];"
        f"[bg][fg]overlay=(W-w)/2:{FG_CENTRO_Y}-h/2[v1];[v1][1:v]overlay=0:0"
    )
    rotulo = LETREIROS.get(b)
    primeira_do_bloco = all(c[0] != b for c in CENAS[:n])
    if rotulo and primeira_do_bloco:
        lp = TMP / f"let{b}.png"; png_letreiro(rotulo, lp)
        entradas += ["-loop", "1", "-framerate", str(FPS), "-i", str(lp)]
        fim = min(t, 5.0)
        filtro += (f"[v2];[2:v]format=rgba,fade=in:st=0.4:d=0.35:alpha=1,fade=out:st={fim-0.35:.2f}:d=0.35:alpha=1[l];"
                   f"[v2][l]overlay=0:0:shortest=1")
    filtro += ",format=yuv420p[v]"
    out = TMP / f"cena{n}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", filtro, "-map", "[v]",
                    "-frames:v", str(frames), "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "18", str(out)],
                   check=True)
    clips.append(out); print("cena", n, f"{t:.2f}s", foto.name)

# narração com as pausas
lista_a = TMP / "audio.txt"
pausa = TMP / "pausa.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", str(PAUSA), "-i", "anullsrc=r=24000:cl=mono", str(pausa)], check=True)
lista_a.write_text("".join(f"file '{a}'\nfile '{pausa}'\n" for a in AUD))
lista_v = TMP / "video.txt"
lista_v.write_text("".join(f"file '{c}'\n" for c in clips))
saida = AQUI / "base-drumond.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista_v),
                "-f", "concat", "-safe", "0", "-i", str(lista_a),
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k",
                "-shortest", str(saida)], check=True)
print("ok", saida, dur(saida))
