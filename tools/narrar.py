#!/usr/bin/env python3
"""Folha de Bel: narração (voz em off) com o TTS do Gemini.

Uso:
  python3 tools/narrar.py texto.txt --voz Fenrir --out narracao.wav [--estilo "..."]

A chave vem do segredo de rede do ambiente (header x-goog-api-key em
generativelanguage.googleapis.com). Saída: WAV mono 24 kHz.
"""
import argparse, base64, json, os, urllib.request, wave

MODELO = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
API = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"
ESTILO = ("Leia em português do Brasil, com sotaque carioca, como locutor de abertura de premiação: "
          "voz animada, empolgante e confiante, ritmo dinâmico de reels, com pausas curtas entre as frases")


def narrar(texto, voz, out, estilo=ESTILO):
    corpo = {"contents": [{"parts": [{"text": f"{estilo}:\n\n{texto}"}]}],
             "generationConfig": {"responseModalities": ["AUDIO"],
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
    req = urllib.request.Request(API, json.dumps(corpo).encode(), {
        "Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "via-proxy")})
    d = json.load(urllib.request.urlopen(req, timeout=300))
    pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("texto"); ap.add_argument("--voz", default="Fenrir")
    ap.add_argument("--out", default="narracao.wav"); ap.add_argument("--estilo", default=ESTILO)
    a = ap.parse_args()
    print(narrar(open(a.texto, encoding="utf-8").read(), a.voz, a.out, a.estilo))
