#!/usr/bin/env python3
"""Reels AUTORAL da Folha de Bel: narração própria (ElevenLabs), legenda na tela palavra por palavra,
trilha de fundo, trechos com áudio original, print de outra página por cima e intro no fim.

Uso:
  python3 autoral.py roteiro.json --out-dir saida            # monta tudo
  python3 autoral.py roteiro.json --out-dir saida --so-vozes # só gera prévias de voz (vozes/*.mp3)

roteiro.json (exemplo completo em autoral-exemplo.json):
{
  "nome": "tiroteio-miguel-couto",
  "titulo": "INTENSO TIROTEIO EM/MIGUEL COUTO (NOVA IGUAÇU)/*DEIXA 3 MORTOS",
  "voz": "jyRzzBWbHll8EUfOjmhe",            # Fernando (carioca). Opcional.
  "pronuncia": {"Michael": "Máicol"},        # só muda o que a voz lê; a legenda mostra a palavra original
  "musica": "prompt da trilha" ou "arquivo.mp3",  # opcional; padrão: trilha tensa de notícia
  "musica_volume": 0.22,
  "intro_no_fim": true,
  "cenas": [
    {"tipo": "video", "arquivo": "tiros.mp4", "de": 0, "ate": 3},                     # só áudio original
    {"tipo": "video", "arquivo": "tiros.mp4", "de": 3, "fala": "Moradores de ..."},  # narração, original baixo
    {"tipo": "foto",  "arquivo": "carro.jpg", "fala": "Um carro ficou ..."},
    {"tipo": "video", "arquivo": "flagrante.mp4", "de": 0, "ate": 6, "crop": "620:790:48:105", "volume": 1.3},
    {"tipo": "video", "arquivo": "tiros.mp4", "de": 11.3, "fala": "Três pessoas morreram ...",
     "print": {"arquivo": "print.jpg", "recorte": [0, 300, 1290, 1722],
               "credito": "Reprodução: Instagram @pagina", "de_palavra": "identificado", "ate_palavra": "crime."}}
  ]
}

Regras da cena:
- "fala" presente: a cena dura o tempo da fala + 0,35 s. O áudio original fica em "fundo" (padrão 0.18).
  Se o vídeo acabar antes, congela o último quadro. Cena de foto aproxima devagar.
- sem "fala": usa de/ate e o áudio original em "volume" (padrão 1.0). Sem legenda na tela.
- "crop" (w:h:x:y) recorta antes de encher a tela (tirar borda e marca d'água de outra página).
- "cobrir" (vídeo de outro veículo): {"logo": [x, y, w, h], "baixo": y, "ate_fonte": seg} em pixels da tela
  final (1080x1920). Apaga a logo (delogo), borra tudo abaixo de y e põe degradê escuro por cima (onde
  entra a nossa legenda). O degradê é azul-marinho da Folha; "cor": [r, g, b] troca. Use o mesmo "cobrir"
  (com "baixo") em todas as cenas do vídeo para o degradê não aparecer e sumir no meio. "ate_fonte" = segundo do vídeo original em que as marcas deles somem.
- "print": aparece por cima, com fundo escurecido e crédito, de "de_palavra" até "ate_palavra" + 1,6 s.

Depois da base, chama reels.py (título, topo FOLHA, faixa FOLHADEBEL, assinatura) e cola a intro no fim.
Chaves: ElevenLabs entra pelo proxy do ambiente (não precisa de chave no código).
"""
import argparse, base64, json, re, subprocess, sys, unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FONTES = AQUI / "fonts"
INTRO = AQUI / "assets" / "intro.mp4"
API = "https://api.elevenlabs.io/v1"

VOZ_PADRAO = "jyRzzBWbHll8EUfOjmhe"   # Fernando, carioca (biblioteca pública do ElevenLabs)
MODELO_VOZ = "eleven_v3"              # o mais natural; o multilingual_v2 soa robótico
VOZES_PREVIA = {                      # para --so-vozes
    "fernando": "jyRzzBWbHll8EUfOjmhe", "augusto": "a1ijbt2xmlhzaGXHewzV", "lecio": "hhrmk2WJxNWyi9iMaMFt",
    "prof-jean": "LRqZeuT89zwnPVtYEdAn", "ara": "F29zjlh5Wug425uW3MAD", "dani": "PznTnBc8X6pvixs9UkQm",
}
MUSICA_PADRAO = ("Tense, dark instrumental news background music for a breaking crime report. Low pulsing synth bass, "
                 "ticking hi-hat, subtle cinematic drones and soft percussion hits, steady 90 BPM, suspenseful but "
                 "restrained so a voice-over sits clearly on top. No vocals, no melody lead.")

# legenda na tela (modelo aprovado em 06/12/2026)
LEG_FONTE, LEG_TAM, LEG_ESPACO = "Montserrat", 82, -3
LEG_Y = 1470            # centro do bloco: entre a faixa FOLHADEBEL (960) e a assinatura (1690)
LEG_MAX_CHARS = 20      # por linha; no máximo 2 linhas por vez
LEG_FADE_MS = 160       # cada palavra entra com fade enquanto é falada

W, H, FPS = 1080, 1920, 30
COBRIR = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p"
AF = "aformat=sample_rates=44100:channel_layouts=stereo"


def sh(*cmd, entrada=None):
    r = subprocess.run([str(c) for c in cmd], input=entrada, capture_output=True)
    if r.returncode:
        sys.exit(r.stderr.decode()[-2000:])
    return r.stdout


def duracao(arq):
    return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq))


def tem_audio(arq):
    return bool(sh("ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", arq).strip())


def tts(texto, voz, saida, com_tempos=True):
    corpo = json.dumps({"text": texto, "model_id": MODELO_VOZ,
                        "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    url = f"{API}/text-to-speech/{voz}{'/with-timestamps' if com_tempos else ''}?output_format=mp3_44100_128"
    out = sh("curl", "-sf", "-m", "240", "-X", "POST", url, "-H", "xi-api-key: proxy", "-H",
             "Content-Type: application/json", "--data-binary", "@-", entrada=corpo)
    if not com_tempos:
        Path(saida).write_bytes(out); return None
    d = json.loads(out)
    Path(saida).write_bytes(base64.b64decode(d["audio_base64"]))
    return d["alignment"]


def musica(prompt, ms, saida):
    corpo = json.dumps({"prompt": prompt, "music_length_ms": int(ms), "force_instrumental": True}).encode()
    Path(saida).write_bytes(sh("curl", "-sf", "-m", "300", "-X", "POST", f"{API}/music?output_format=mp3_44100_128",
                               "-H", "xi-api-key: proxy", "-H", "Content-Type: application/json", "--data-binary", "@-",
                               entrada=corpo))


def normal(s):
    return unicodedata.normalize("NFC", s)


def narrar(cenas, voz, pronuncia, pasta):
    """Uma chamada só (voz uniforme). Devolve, por cena com fala: corte no áudio e palavras com tempos."""
    falas = [normal(c["fala"]) for c in cenas if c.get("fala")]
    ditas = []
    for f in falas:
        for orig, lida in pronuncia.items():
            f = re.sub(rf"\b{re.escape(orig)}\b", lida, f)
        ditas.append(f)
    al = tts(" ".join(ditas), voz, pasta / "narracao.mp3")
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    full = normal("".join(ch))
    volta = {lida: orig for orig, lida in pronuncia.items()}
    pos, faixas = 0, []
    for dita in ditas:
        i = full.find(dita, pos); j = i + len(dita) - 1; pos = j
        if i < 0:
            sys.exit("Não achei a fala no alinhamento: " + dita[:40])
        palavras = []
        for m in re.finditer(r"\S+", dita):
            a, b = i + m.start(), i + m.end() - 1
            p = m.group()
            for lida, orig in volta.items():
                p = p.replace(lida, orig)
            palavras.append((p, st[a], en[b]))
        faixas.append({"ini": st[i], "fim": en[j], "palavras": palavras})
    # corta no meio das pausas
    for n, f in enumerate(faixas):
        f["c0"] = max(0, f["ini"] - 0.02) if n == 0 else (faixas[n - 1]["fim"] + f["ini"]) / 2
        f["c1"] = (f["fim"] + faixas[n + 1]["ini"]) / 2 if n + 1 < len(faixas) else f["fim"] + 0.3
    return faixas


def montar_print(p, pasta, n):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    im = Image.open(p["arquivo"]).convert("RGB")
    if p.get("recorte"):
        im = im.crop(tuple(p["recorte"]))
    w = 920; h = round(im.height * w / im.width)
    if h > 1080:
        h = 1080; w = round(im.width * h / im.height)
    im = im.resize((w, h), Image.LANCZOS)
    x, y = (W - w) // 2, 220
    c = Image.new("RGBA", (W, H), (0, 0, 0, 170))
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((x, y + 10, x + w, y + h + 10), fill=(0, 0, 0, 200))
    c = Image.alpha_composite(c, sombra.filter(ImageFilter.GaussianBlur(18)))
    c.paste(im, (x, y))
    if p.get("credito"):
        d = ImageDraw.Draw(c); f = ImageFont.truetype(str(FONTES / "Montserrat-600.ttf"), 30)
        d.text(((W - d.textlength(p["credito"], font=f)) / 2, y + h + 18), p["credito"], font=f, fill=(255, 255, 255, 230))
    saida = pasta / f"print{n}.png"; c.save(saida); return saida


DEGRADE_COR = (8, 30, 90)   # azul-marinho da Folha (padrão; combina com o topo azul e a intro)
DEGRADE_MAX = 0.9


def degrade(y0, pasta, cor=DEGRADE_COR, amax=DEGRADE_MAX):
    """PNG com degradê na cor da Folha que começa 220 px acima de y0 e fica em `amax` até o pé da tela."""
    cor = tuple(cor)
    saida = pasta / f"degrade-{y0}-{'-'.join(map(str, cor))}.png"
    if not saida.exists():
        from PIL import Image
        import numpy as np
        a = np.clip((np.arange(H) - (y0 - 220)) / 260.0, 0, 1) * amax * 255
        rgba = np.zeros((H, W, 4), np.uint8); rgba[..., :3] = cor; rgba[..., 3] = a.astype(np.uint8)[:, None]
        Image.fromarray(rgba, "RGBA").save(saida)
    return saida


def legenda_ass(palavras, saida):
    """palavras: (texto, inicio, fim) já no tempo do vídeo."""
    paginas, cur, linhas = [], [], [[]]
    def fecha():
        nonlocal cur, linhas
        if cur: paginas.append((linhas, cur))
        cur, linhas = [], [[]]
    for k, (t, s, e) in enumerate(palavras):
        ln = linhas[-1]
        if ln and len(" ".join([x[0] for x in ln] + [t])) > LEG_MAX_CHARS:
            if len(linhas) == 2: fecha()
            else: linhas.append([])
        linhas[-1].append((t, s, e)); cur.append((t, s, e))
        pausa = k + 1 < len(palavras) and palavras[k + 1][1] - e > 0.6
        if t.endswith((".", "?", "!")) or pausa: fecha()
    fecha()
    ts = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
    out = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           f"Style: L,{LEG_FONTE},{LEG_TAM},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,{LEG_ESPACO},0,1,0,3,5,60,60,0,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for k, (linhas, ws) in enumerate(paginas):
        ini, fim = ws[0][1] - 0.05, ws[-1][2] + 0.35
        if k + 1 < len(paginas): fim = min(fim, paginas[k + 1][1][0][1] - 0.06)
        txt = []
        for ln in linhas:
            txt.append(" ".join("{\\alpha&HFF&\\t(%d,%d,\\alpha&H00&)}%s" % (int((s - ini) * 1000), int((s - ini) * 1000) + LEG_FADE_MS, t)
                                for t, s, e in ln))
        out.append(f"Dialogue: 0,{ts(ini)},{ts(fim)},L,,0,0,0,,{{\\pos({W // 2},{LEG_Y})\\blur1}}" + "\\N".join(txt))
    Path(saida).write_text("\n".join(out) + "\n")


def main():
    ap = argparse.ArgumentParser(description="Reels autoral da Folha de Bel")
    ap.add_argument("roteiro"); ap.add_argument("--out-dir", default="saida")
    ap.add_argument("--so-vozes", action="store_true", help="gera só prévias de voz com a 1ª fala")
    a = ap.parse_args()
    R = json.loads(Path(a.roteiro).read_text())
    base_dir = Path(a.roteiro).resolve().parent
    for c in R["cenas"]:
        c["arquivo"] = str((base_dir / c["arquivo"]).resolve())
        if c.get("print"): c["print"]["arquivo"] = str((base_dir / c["print"]["arquivo"]).resolve())
    out = Path(a.out_dir); tmp = out / "trabalho"; tmp.mkdir(parents=True, exist_ok=True)
    nome = R.get("nome", "autoral")

    if a.so_vozes:
        fala = " ".join(c["fala"] for c in R["cenas"] if c.get("fala"))[:400]
        (out / "vozes").mkdir(exist_ok=True)
        for n, v in VOZES_PREVIA.items():
            tts(fala, v, out / "vozes" / f"{n}.mp3", com_tempos=False)
        print(json.dumps({"vozes": sorted(str(p) for p in (out / "vozes").glob("*.mp3"))}, ensure_ascii=False)); return

    faixas = narrar(R["cenas"], R.get("voz", VOZ_PADRAO), R.get("pronuncia", {}), tmp)

    # linha do tempo
    t, fi, filtros, entradas, cenas_v, cenas_a, falas_pos, prints, palavras = 0.0, 0, [], [], [], [], [], [], []
    for n, c in enumerate(R["cenas"]):
        fala = faixas[fi] if c.get("fala") else None
        if fala:
            dur = fala["c1"] - fala["c0"] + 0.35
        else:
            dur = float(c["ate"]) - float(c.get("de", 0))
        idx = sum(1 for x in entradas if x == "-i")
        if c["tipo"] == "foto":
            entradas += ["-loop", "1", "-t", f"{dur:.3f}", "-i", c["arquivo"]]
            z0 = 1 + 0.05 * (n % 2)
            filtros.append(f"[{idx}:v]scale=1188:-2,zoompan=z='{z0}+0.0012*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1440:fps={FPS},{COBRIR},trim=0:{dur:.3f}[v{n}]")
            filtros.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{dur:.3f}[o{n}]")
        else:
            de = float(c.get("de", 0)); fonte_dur = duracao(c["arquivo"]) - de
            entradas += ["-i", c["arquivo"]]
            crop = f"crop={c['crop']}," if c.get("crop") else ""
            pad = f",tpad=stop_mode=clone:stop_duration={dur - fonte_dur + 0.1:.3f}" if fonte_dur < dur else ""
            cob = c.get("cobrir")
            saida_v = f"b{n}" if cob else f"v{n}"
            filtros.append(f"[{idx}:v]trim=start={de}:duration={min(dur, fonte_dur):.3f},setpts=PTS-STARTPTS,{crop}{COBRIR}{pad},trim=0:{dur:.3f}[{saida_v}]")
            if cob:
                # tapa marca de outro veículo: logo (delogo) e tarja de título embaixo (borrão + degradê escuro)
                ate = cob.get("ate_fonte")
                en = f":enable='lt(t,{float(ate) - de:.2f})'" if ate is not None else ""
                cur = f"b{n}"
                if cob.get("logo"):
                    x, y, w, h = cob["logo"]
                    filtros.append(f"[{cur}]delogo=x={x}:y={y}:w={w}:h={h}{en}[l{n}]"); cur = f"l{n}"
                if cob.get("baixo"):
                    y0 = int(cob["baixo"])
                    filtros.append(f"[{cur}]split[s{n}a][s{n}b];[s{n}b]crop={W}:{H - y0}:0:{y0},boxblur=28:3[s{n}c];"
                                   f"[s{n}a][s{n}c]overlay=0:{y0}{en}[k{n}]"); cur = f"k{n}"
                    entradas += ["-loop", "1", "-t", f"{dur:.3f}", "-i", degrade(y0, tmp, cob.get("cor", DEGRADE_COR))]
                    i_g = sum(1 for x in entradas if x == "-i") - 1
                    filtros.append(f"[{cur}][{i_g}:v]overlay=0:0,format=yuv420p[v{n}]")
                else:
                    filtros.append(f"[{cur}]null[v{n}]")
            vol = c.get("fundo", 0.18) if fala else c.get("volume", 1.0)
            if tem_audio(c["arquivo"]):
                filtros.append(f"[{idx}:a]atrim=start={de}:duration={min(dur, fonte_dur):.3f},asetpts=PTS-STARTPTS,{AF},volume={vol},apad,atrim=0:{dur:.3f}[o{n}]")
            else:
                filtros.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{dur:.3f}[o{n}]")
        cenas_v.append(f"[v{n}][o{n}]")
        if fala:
            lugar = t + 0.1
            falas_pos.append((fala, lugar))
            for p, s, e in fala["palavras"]:
                palavras.append((p, s - fala["c0"] + lugar, e - fala["c0"] + lugar))
            if c.get("print"):
                pr = c["print"]; ws = [(p, s - fala["c0"] + lugar, e - fala["c0"] + lugar) for p, s, e in fala["palavras"]]
                ini = next((s for p, s, e in ws if p.startswith(pr.get("de_palavra", ws[0][0]))), ws[0][1]) - 0.1
                fim = next((e for p, s, e in ws if p.startswith(pr.get("ate_palavra", "\0"))), ws[-1][2]) + 1.6
                prints.append((montar_print(pr, tmp, n), ini, fim))
            fi += 1
        t += dur
    total = t
    nc = len(R["cenas"])
    filtros.append("".join(cenas_v) + f"concat=n={nc}:v=1:a=1[vb][orig]")
    ult = "vb"
    for k, (png, ini, fim) in enumerate(prints):
        entradas += ["-loop", "1", "-t", f"{total:.3f}", "-i", png]
        i_png = sum(1 for x in entradas if x == "-i") - 1
        filtros.append(f"[{ult}][{i_png}:v]overlay=0:0:enable='between(t,{ini:.2f},{fim:.2f})'[vp{k}]"); ult = f"vp{k}"
    entradas += ["-i", tmp / "narracao.mp3"]; i_n = sum(1 for x in entradas if x == "-i") - 1
    filtros.append(f"[{i_n}:a]{AF},asplit={len(falas_pos)}" + "".join(f"[n{k}]" for k in range(len(falas_pos))) if len(falas_pos) > 1
                   else f"[{i_n}:a]{AF}[n0]")
    for k, (f, lugar) in enumerate(falas_pos):
        ms = int(lugar * 1000)
        filtros.append(f"[n{k}]atrim={f['c0']:.3f}:{f['c1']:.3f},asetpts=PTS-STARTPTS,adelay={ms}|{ms}[x{k}]")
    filtros.append("[orig]" + "".join(f"[x{k}]" for k in range(len(falas_pos))) +
                   f"amix=inputs={len(falas_pos) + 1}:normalize=0:duration=first,alimiter=limit=0.95[au]")
    base = tmp / "base.mp4"
    sh("ffmpeg", "-loglevel", "error", "-y", *entradas, "-filter_complex", ";".join(filtros), "-map", f"[{ult}]", "-map", "[au]",
       "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", base)

    # legenda + trilha
    legenda_ass(palavras, tmp / "legenda.ass")
    m = R.get("musica", MUSICA_PADRAO)
    trilha = Path(base_dir / m) if m.lower().endswith((".mp3", ".wav", ".m4a")) else tmp / "trilha.mp3"
    if not trilha.exists():
        musica(m, min(max(total, 10) * 1000 + 2000, 120000), trilha)
    vol = R.get("musica_volume", 0.22)
    pre = tmp / f"{nome}.mp4"
    sh("ffmpeg", "-loglevel", "error", "-y", "-i", base, "-stream_loop", "-1", "-i", trilha, "-filter_complex",
       f"[0:v]ass={tmp / 'legenda.ass'}:fontsdir={FONTES}[v];[1:a]{AF},volume={vol},afade=t=in:d=0.5,afade=t=out:st={total - 1.7:.2f}:d=1.7[m];"
       "[0:a][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]",
       "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", pre)

    # modelo Folha (título 5 s, faixa, assinatura) + intro no fim
    info = json.loads(sh(sys.executable, AQUI / "reels.py", "--video", pre, "--titulo", R["titulo"], "--layout", "pe", "--out-dir", out).decode().strip().splitlines()[-1])
    final = out / f"{nome}-final.mp4"
    if R.get("intro_no_fim", True) and INTRO.exists():
        A48 = "aformat=sample_rates=48000:channel_layouts=stereo"
        sh("ffmpeg", "-loglevel", "error", "-y", "-i", info["video"], "-i", INTRO, "-filter_complex",
           f"[0:v]fps={FPS},setsar=1,format=yuv420p[v0];[0:a]{A48}[a0];[1:v]{COBRIR}[v1];[1:a]{A48}[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", final)
        Path(info["video"]).unlink()
    else:
        Path(info["video"]).rename(final)
    print(json.dumps({"video": str(final), "capa": info["capa"], "site": info["site"], "duracao": round(duracao(final), 1),
                      "falas": [round(l, 2) for _, l in falas_pos]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
