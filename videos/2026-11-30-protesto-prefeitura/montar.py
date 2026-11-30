#!/usr/bin/env python3
"""Monta o vídeo base do reels do protesto (1080x1920, 30 fps) no tempo da narração."""
import pathlib, subprocess
B = pathlib.Path("../brutos/2026-11-30-protesto-prefeitura")
T = pathlib.Path("_tmp"); T.mkdir(exist_ok=True)
# (arquivo, início no bruto, duração, tipo) | tipo: cam = vídeo do ato; tela = print cheio; zoom = comentários ampliados
CORTES = [
    # P1 0,0-9,6  "Na manhã desta segunda-feira... correção dos salários de novembro"
    ("IMG_5929.MOV", 0.0, 3.6, "cam"), ("IMG_5931.MOV", 0.3, 3.7, "cam"), ("IMG_5932.MOV", 45.0, 2.3, "cam"),
    # P2 9,6-15,1 "No entanto... teve baixa adesão"
    ("IMG_5934.MOV", 0.0, 4.0, "cam"), ("IMG_5933.MOV", 41.8, 1.5, "cam"),
    # P3a 15,1-19,9 "O motivo do esvaziamento ainda é incerto, e há duas hipóteses"
    ("IMG_5934.MOV", 4.0, 4.8, "cam"),
    # P3b 19,9-27,05 "Um servidor exonerado avaliou..."
    # sem pessoas identificáveis: a fonte é anônima e não pode ser confundida com quem discursou
    ("IMG_5930.MOV", 0.0, 3.6, "cam"), ("IMG_5929.MOV", 3.5, 3.55, "cam"),
    # P3c 27,05-37,5 "Já apoiadores da manifestação atribuíram..."
    ("IMG_5932.MOV", 15.0, 4.0, "cam"), ("IMG_5933.MOV", 8.0, 3.5, "cam"), ("IMG_5930.MOV", 6.0, 2.95, "cam"),
    # P4 37,5-47,7 "Nas redes sociais, a prefeita Mariana Canella..."
    ("_tmp/insta-p3-perfil.mp4", 0, 2.2, "arte"), ("_tmp/insta-p4-resposta1.mp4", 0, 4.6, "arte"),
    ("_tmp/insta-p4-resposta2.mp4", 0, 3.4, "arte"),
    # P5 47,7-52,1 "A Folha de Bel seguirá acompanhando..."
    ("IMG_5929.MOV", 0.0, 4.6, "cam"),
]
VF = {
    "arte": "null",  # já sai pronto do tools/insta_tv.py (celular + comentário saindo da tela)
    "cam": "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
    "tela": "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
    # comentários: recorta a metade de baixo da tela (painel de comentários) e amplia com zoom lento
    "zoom": "crop=560:1216:80:300,scale=1080:2346,zoompan=z='1+0.0008*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30",
    "zoomr": "crop=560:1216:80:300,scale=1080:2346,zoompan=z='1.06+0.0008*on':x='iw/2-(iw/zoom/2)':y='ih*0.62-(ih/zoom/2)':d=1:s=1080x1920:fps=30",
}
partes = []
for k, (arq, ss, dur, tipo) in enumerate(CORTES):
    out = T / f"c{k:02d}.mp4"
    amb = "volume=0.10" if tipo == "cam" else "volume=0"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", str(arq if tipo == "arte" else B / arq),
                    "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
                    "-filter_complex", f"[0:v]{VF[tipo]},fps=30,setsar=1,format=yuv420p[v];"
                    f"[0:a]aresample=48000,aformat=channel_layouts=stereo,{amb}[a0];[a0][1:a]amix=inputs=2:duration=longest[a]",
                    "-map", "[v]", "-map", "[a]", "-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-c:a", "aac", "-b:a", "160k", str(out)], check=True)
    partes.append(out)
lista = T / "lista.txt"; lista.write_text("".join(f"file '{p.name}'\n" for p in partes))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(T / "imagens.mp4")], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(T / "imagens.mp4"), "-i", "narracao-v3-kore.m4a",
                "-filter_complex", "[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[n];[0:a][n]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "protesto-prefeitura-base.mp4"], check=True)
print("ok")
