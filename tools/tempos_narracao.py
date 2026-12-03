#!/usr/bin/env python3
"""Folha de Bel: confere uma narração (Gemini TTS) e marca em que segundo começa cada trecho.

Manda o áudio ao Gemini e pede: o início de cada trecho, a transcrição e os problemas
(palavras trocadas ou mal pronunciadas em relação ao texto). Com --ipa, transcreve em IPA
os trechos indicados (para pegar "Dudinho" no lugar de "Dudino", por exemplo).

Uso:
  python3 tools/tempos_narracao.py narracao.wav narracao.txt --trechos "Acabou" "Nuna" ... \
      --out tempos.json [--ipa 40:47]
"""
import argparse, base64, json, os, subprocess, tempfile, urllib.request

MODELO = os.environ.get("GEMINI_TEXT_MODEL", "gemini-3.8-flash")
API = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"


def gemini(partes, json_out=True):
    cfg = {"temperature": 0}
    if json_out: cfg["responseMimeType"] = "application/json"
    req = urllib.request.Request(API, json.dumps({"contents": [{"parts": partes}], "generationConfig": cfg}).encode(),
                                 {"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "via-proxy")})
    txt = json.load(urllib.request.urlopen(req, timeout=300))["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(txt) if json_out else txt


def mp3(wav, ini=None, dur=None):
    out = tempfile.mktemp(suffix=".mp3")
    cmd = ["ffmpeg", "-v", "error", "-y"] + (["-ss", str(ini), "-t", str(dur)] if ini is not None else []) + \
          ["-i", wav, "-ac", "1", "-b:a", "64k", out]
    subprocess.run(cmd, check=True)
    return {"inlineData": {"mimeType": "audio/mpeg", "data": base64.b64encode(open(out, "rb").read()).decode()}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("wav"); ap.add_argument("texto")
    ap.add_argument("--trechos", nargs="+", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--ipa", nargs="*", default=[], help="janelas ini:fim em segundos para transcrever em IPA")
    a = ap.parse_args()
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.wav]))
    p = (f"Ouça a narração (duração total {dur:.1f} s) e diga em que segundo COMEÇA cada trecho abaixo (centésimos). "
         "Se um trecho aparece mais de uma vez, use a ocorrência indicada entre parênteses; sem indicação, a primeira. "
         'Responda só JSON: {"tempos": {trecho: segundos}, "transcricao": texto exato falado, '
         '"problemas": [palavras trocadas, faltando ou mal pronunciadas comparando com o texto original]}.\n'
         f"Texto original:\n{open(a.texto, encoding='utf-8').read()}\nTrechos:\n" + "\n".join(a.trechos))
    r = gemini([{"text": p}, mp3(a.wav)])
    r["duracao"] = dur
    ipa = {}
    for jan in a.ipa:
        i, f = map(float, jan.split(":"))
        ipa[jan] = gemini([{"text": "Transcreva em IPA, sílaba por sílaba, exatamente o som falado. Não corrija nomes. Só a linha IPA."},
                           mp3(a.wav, i, f - i)], json_out=False).strip()
    if ipa: r["ipa"] = ipa
    s = json.dumps(r, ensure_ascii=False, indent=1)
    if a.out: open(a.out, "w", encoding="utf-8").write(s)
    print(s)
