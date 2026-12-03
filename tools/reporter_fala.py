#!/usr/bin/env python3
"""Repórter virtual da Folha de Bel: gera um trecho de vídeo da repórter falando um texto.

Usa o Gemini Omni pela Interactions API (foto da repórter + texto -> vídeo com fala e boca sincronizada).
Para manter a mesma voz entre trechos, passe um vídeo anterior em --ref-voz.

  python3 tools/reporter_fala.py --foto reporter/camila.png --texto "Boa tarde..." --out saida.mp4 [--ref-voz trecho1.mp4]
"""
import argparse, base64, json, pathlib, time, urllib.request, urllib.error

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
MODELO = "gemini-omni-1.2-flash"

PROMPT = ("Gere um vídeo vertical 9:16 com a mulher desta foto, no mesmo cenário, "
 "olhando para a câmera como repórter de rua gravando com celular, câmera levemente na mão, gestos naturais e discretos. "
 "Ela fala em português do Brasil, com sotaque carioca, tom firme, sério e próximo, ritmo de reportagem, sem exagero. "
 "Fala exatamente, palavra por palavra, sem acrescentar nada: \"{texto}\" "
 "Lábios sincronizados com a fala, som ambiente de rua baixo, sem música, sem texto na tela, sem legendas. "
 "A duração do vídeo deve ser a necessária para a fala inteira, com meio segundo de folga no fim.")
REF = (" O vídeo anexo é um trecho anterior desta mesma repórter: use exatamente a mesma voz, timbre, sotaque, "
 "roupa, cabelo e cenário dele.")


def gerar(foto, texto, out, ref_voz=None, extra=""):
    inp = [{"type": "image", "data": base64.b64encode(pathlib.Path(foto).read_bytes()).decode(), "mime_type": "image/png"}]
    p = PROMPT.format(texto=texto) + extra
    if ref_voz:
        inp.append({"type": "video", "data": base64.b64encode(pathlib.Path(ref_voz).read_bytes()).decode(), "mime_type": "video/mp4"})
        p += REF
    inp.append({"type": "text", "text": p})
    body = {"model": MODELO, "input": inp, "response_modalities": ["video"]}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": "dummy"})
    t = time.time()
    try:
        d = json.load(urllib.request.urlopen(req, timeout=900))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{e.code} {e.read()[:800].decode()}")
    for s in d.get("steps", []):
        for c in s.get("content", []) or []:
            if isinstance(c, dict) and str(c.get("mime_type", "")).startswith("video"):
                pathlib.Path(out).write_bytes(base64.b64decode(c["data"]))
                u = d.get("usage", {})
                print(f"{out}: {round(time.time()-t)}s, tokens de vídeo {u.get('total_output_tokens')}")
                return out
    raise SystemExit("sem vídeo na resposta: " + json.dumps(d)[:500])


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--foto", required=True); a.add_argument("--texto", required=True)
    a.add_argument("--out", required=True); a.add_argument("--ref-voz")
    x = a.parse_args(); gerar(x.foto, x.texto, x.out, x.ref_voz)
