"""Gera a narração do roteiro com o TTS do Gemini, trecho por trecho, e confere cada trecho por transcrição."""
import json, base64, urllib.request, subprocess, sys, concurrent.futures as cf
TTS = sys.argv[1] if len(sys.argv) > 1 else "gemini-3.1-flash-tts-preview"
VOZ = sys.argv[2] if len(sys.argv) > 2 else "Kore"
DIR = "reporter/vaguinho/narracao"
API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
H = {"Content-Type": "application/json", "x-goog-api-key": "dummy"}
R = json.load(open("reporter/vaguinho/roteiro.json"))

def post(model, body):
    return json.load(urllib.request.urlopen(urllib.request.Request(API.format(model), json.dumps(body).encode(), H), timeout=300))

def gera(s):
    d = post(TTS, {"contents": [{"parts": [{"text": "Say in Brazilian Portuguese, in a firm, serious, fast-paced TV news reporter tone: " + s["texto"]}]}],
                   "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ}}}}})
    pcm = f"{DIR}/{s['id']}.pcm"; wav = f"{DIR}/{s['id']}.wav"
    open(pcm, "wb").write(base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", pcm, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    "-ar", "44100", wav], check=True)
    subprocess.run(["rm", pcm])
    a = base64.b64encode(open(wav, "rb").read()).decode()
    t = post("gemini-3.8-flash", {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": a}},
              {"text": "Transcreva exatamente o que é falado, sem comentários."}]}]})["candidates"][0]["content"]["parts"][0]["text"].strip()
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
    return s["id"], round(dur, 2), t

with cf.ThreadPoolExecutor(4) as ex:
    for i, dur, t in ex.map(gera, R):
        print(f"{i} {dur}s | {t}")
