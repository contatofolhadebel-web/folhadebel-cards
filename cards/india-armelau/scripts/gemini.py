#!/usr/bin/env python3
"""Chamadas ao Google Gemini usadas no fluxo da Folha de Bel.

  transcrever  extrai o áudio do vídeo (ffmpeg) e devolve a transcrição em português, com tempos
  imagem       completa/recupera uma foto ruim ou deitada para 1080x1350 (4:5)
  compor       gera do zero uma arte 1080x1350 a partir de um tema e fotos de referência

A chave fica salva como segredo de rede do ambiente (host generativelanguage.googleapis.com,
header x-goog-api-key): o proxy injeta a chave real. Por isso o script manda um valor fictício.
Para usar fora desse ambiente, defina GEMINI_API_KEY.

Modelos (troque por variável de ambiente se o Google lançar outro):
  GEMINI_TEXT_MODEL   padrão gemini-3.8-flash
  GEMINI_IMAGE_MODEL  padrão gemini-3-pro-image
"""
import argparse, base64, io, json, os, pathlib, subprocess, sys, tempfile, urllib.request, urllib.error

API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
CHAVE = os.environ.get("GEMINI_API_KEY", "chave-injetada-pelo-proxy")
TEXTO = os.environ.get("GEMINI_TEXT_MODEL", "gemini-3.8-flash")
IMAGEM = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-3-pro-image")

PROMPT_TRANSCRICAO = (
    "Transcreva integralmente o áudio em português do Brasil. Marque o tempo [mm:ss] no início de cada fala "
    "e identifique quem fala quando der para perceber (Falante 1, Falante 2...). Não resuma, não corrija o que "
    "foi dito e não invente trechos inaudíveis: marque [inaudível]. Ao final, liste em 'Nomes citados:' os nomes "
    "próprios de pessoas, lugares e instituições que aparecem, do jeito que você entendeu."
)

PROMPT_IMAGEM = (
    "Use esta foto jornalística como base e devolva a MESMA cena no formato vertical 4:5. "
    "Expanda o cenário nas bordas que faltarem (outpainting) de forma natural e coerente com a foto, "
    "e melhore nitidez e definição sem mudar rostos, pessoas, roupas, textos, objetos ou o que aconteceu. "
    "Não adicione pessoas, logotipos, legendas, marcas d'água ou elementos novos. Mantenha o realismo fotográfico."
)


def chamar(modelo, partes, config=None):
    corpo = {"contents": [{"parts": partes}]}
    if config:
        corpo["generationConfig"] = config
    req = urllib.request.Request(API.format(modelo), data=json.dumps(corpo).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": CHAVE})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Gemini respondeu {e.code}: {e.read().decode()[:800]}")


def transcrever(video):
    with tempfile.TemporaryDirectory() as t:
        mp3 = pathlib.Path(t) / "audio.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000",
                        "-b:a", "48k", str(mp3)], check=True)
        dados = mp3.read_bytes()
    if len(dados) > 18 * 1024 * 1024:
        sys.exit("Áudio grande demais para envio direto (mais de ~50 min). Corte o vídeo e transcreva em partes.")
    r = chamar(TEXTO, [{"text": PROMPT_TRANSCRICAO},
                       {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(dados).decode()}}])
    print("".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"]))


def imagem(foto, saida, extra=""):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=95)
    prompt = PROMPT_IMAGEM + (" " + extra if extra else "")
    r = chamar(IMAGEM, [{"text": prompt},
                        {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}}],
               {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:5"}})
    for p in r["candidates"][0]["content"]["parts"]:
        dado = p.get("inlineData") or p.get("inline_data")
        if dado:
            out = Image.open(io.BytesIO(base64.b64decode(dado["data"]))).convert("RGB")
            out = ImageOps.fit(out, (1080, 1350), Image.LANCZOS, centering=(0.5, 0.4))
            out.save(saida, quality=95)
            print(saida); return
    sys.exit("O Gemini não devolveu imagem: " + json.dumps(r)[:600])


PROMPT_COMPOR = (
    "Crie uma imagem editorial jornalística vertical 4:5 (capa de post de portal de notícias), fotorrealista, "
    "com acabamento de capa de revista: luz dramática, contraste alto, cores vivas e nitidez. "
    "Tema e cena: {tema}. "
    "Se houver fotos de referência de pessoas, mantenha os rostos fiéis e reconhecíveis, sem mudar idade, traços ou "
    "expressão de forma ofensiva. Composição: pessoas em primeiro plano, cenário ligado ao tema ao fundo e, se fizer "
    "sentido, um elemento simbólico (ex.: divisão em papel rasgado entre dois lados, peça de xadrez). "
    "Deixe o terço de baixo mais escuro e limpo, porque o título entra ali, e o canto superior esquerdo livre para a logo. "
    "As fotos de referência servem só para rostos, roupas e lugares: IGNORE e NÃO reproduza nenhum texto, título, "
    "legenda, logo, faixa ou marca d'água que apareça nelas. A imagem final não pode ter NENHUM texto escrito, "
    "nenhuma placa ou letreiro com palavras (a menos que o tema peça um letreiro específico), nenhum logotipo e nenhuma marca d'água."
)


def compor(tema, refs, saida):
    from PIL import Image, ImageOps
    partes = [{"text": PROMPT_COMPOR.format(tema=tema)}]
    for r in refs:
        im = ImageOps.exif_transpose(Image.open(r)).convert("RGB")
        im.thumbnail((1600, 1600))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=92)
        partes.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}})
    r = chamar(IMAGEM, partes, {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:5"}})
    for p in r["candidates"][0]["content"]["parts"]:
        dado = p.get("inlineData") or p.get("inline_data")
        if dado:
            out = Image.open(io.BytesIO(base64.b64decode(dado["data"]))).convert("RGB")
            ImageOps.fit(out, (1080, 1350), Image.LANCZOS).save(saida, quality=95)
            print(saida); return
    sys.exit("O Gemini não devolveu imagem: " + json.dumps(r)[:600])


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("transcrever"); t.add_argument("video")
    i = sub.add_parser("imagem"); i.add_argument("foto"); i.add_argument("--out", default="foto-1080x1350.jpg")
    i.add_argument("--extra", default="", help="instrução a mais para o Gemini")
    c = sub.add_parser("compor", help="gera imagem do zero a partir de um tema e fotos de referência")
    c.add_argument("--tema", required=True, help="descrição da cena, em português")
    c.add_argument("--ref", nargs="*", default=[], help="fotos de referência (pessoas, lugares)")
    c.add_argument("--out", default="arte-1080x1350.jpg")
    a = ap.parse_args()
    if a.cmd == "transcrever":
        transcrever(a.video)
    elif a.cmd == "imagem":
        imagem(a.foto, a.out, a.extra)
    else:
        compor(a.tema, a.ref, a.out)


if __name__ == "__main__":
    main()
