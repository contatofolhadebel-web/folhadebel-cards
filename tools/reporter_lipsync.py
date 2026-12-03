#!/usr/bin/env python3
"""Repórter virtual da Folha de Bel: sincroniza a boca da repórter com uma narração (lip sync).

Usa o MuseTalk 1.5 (MIT, Tencent Music) rodando em CPU, numa versão enxuta:
- rosto achado pelo detector Haar do OpenCV (no lugar do mmpose/DWPose);
- máscara suave de boca e queixo (no lugar do modelo de face parsing).

O vídeo base (a repórter olhando para a câmera) é repetido em vai-e-volta até cobrir a narração.

Precisa de:
  - código do MuseTalk:  git clone https://github.com/TMElyralab/musetalk  (MUSETALK_DIR)
  - pesos em MUSETALK_MODELS: musetalkV15/{musetalk.json,unet.pth}, sd-vae/, whisper/ (whisper-tiny)
  - venv com torch (CPU), diffusers, transformers, einops, librosa, soundfile, opencv-python-headless<5

  python tools/reporter_lipsync.py --video base.mp4 --audio narracao.wav --out saida.mp4
"""
import argparse, os, subprocess, sys, time
import numpy as np
import cv2
import torch

MUSETALK_DIR = os.environ.get("MUSETALK_DIR", "/home/user/tmelyralab/musetalk")
MODELS = os.environ.get("MUSETALK_MODELS", "models")


def ler_frames(video):
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    return frames, fps


def caixas_rosto(frames):
    """Caixa no formato do MuseTalk: do meio do nariz para cima na mesma distância até o queixo."""
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    brutas, ultima = [], None
    for f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        fs = det.detectMultiScale(g, 1.1, 5, minSize=(80, 80))
        if len(fs):
            ultima = max(fs, key=lambda r: r[2] * r[3])
        if ultima is None:
            raise SystemExit("nenhum rosto encontrado no vídeo base")
        brutas.append(ultima)
    b = np.array(brutas, dtype=float)
    # suaviza a caixa ao longo do tempo para a boca não tremer
    k = 7
    pad = np.pad(b, ((k // 2, k // 2), (0, 0)), mode="edge")
    b = np.stack([pad[i:i + k].mean(0) for i in range(len(brutas))])
    caixas = []
    H = frames[0].shape[0]
    for x, y, w, h in b:
        nariz, queixo = y + 0.62 * h, y + 1.08 * h
        y1 = max(0, int(nariz - (queixo - nariz)))
        y2 = min(H, int(queixo) + 10)
        caixas.append((int(x), y1, int(x + w), y2))
    return caixas


def mascara_boca(w, h):
    """Máscara suave cobrindo a metade de baixo do rosto (boca, bochechas e queixo)."""
    m = np.zeros((h, w), np.float32)
    cv2.ellipse(m, (w // 2, int(h * 0.70)), (int(w * 0.40), int(h * 0.33)), 0, 0, 360, 1.0, -1)
    m[: int(h * 0.45)] = 0
    m = cv2.GaussianBlur(m, (0, 0), sigmaX=w * 0.05)
    return m[..., None]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--video", required=True, help="vídeo base da repórter")
    a.add_argument("--audio", required=True, help="narração (wav)")
    a.add_argument("--out", required=True)
    a.add_argument("--batch", type=int, default=8)
    x = a.parse_args()

    sys.path.insert(0, MUSETALK_DIR)
    from musetalk.utils.utils import load_all_model, datagen
    from musetalk.utils.audio_processor import AudioProcessor
    from transformers import WhisperModel

    torch.set_num_threads(os.cpu_count())
    dev = torch.device("cpu")
    t0 = time.time()
    vae, unet, pe = load_all_model(
        unet_model_path=os.path.join(MODELS, "musetalkV15", "unet.pth"),
        vae_type=os.path.abspath(os.path.join(MODELS, "sd-vae")), unet_config=os.path.join(MODELS, "musetalkV15", "musetalk.json"), device=dev)
    unet.model = unet.model.to(dev).eval()
    pe = pe.to(dev)
    ap = AudioProcessor(feature_extractor_path=os.path.join(MODELS, "whisper"))
    whisper = WhisperModel.from_pretrained(os.path.join(MODELS, "whisper")).to(dev).eval()

    frames, fps = ler_frames(x.video)
    caixas = caixas_rosto(frames)
    print(f"{len(frames)} quadros a {fps:.0f} fps, modelos em {time.time()-t0:.0f}s", flush=True)

    with torch.no_grad():
        feats, lib_len = ap.get_audio_feature(x.audio)
        chunks = ap.get_whisper_chunk(feats, dev, unet.model.dtype, whisper, lib_len, fps=fps,
                                      audio_padding_length_left=2, audio_padding_length_right=2)
        latentes = []
        for (x1, y1, x2, y2), f in zip(caixas, frames):
            crop = cv2.resize(f[y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)
            latentes.append(vae.get_latents_for_unet(crop))
        # vai-e-volta para cobrir narrações maiores que o vídeo base
        frames_c, caixas_c, lat_c = frames + frames[::-1], caixas + caixas[::-1], latentes + latentes[::-1]

        Hh, Ww = frames[0].shape[:2]
        tmp = x.out + ".semaudio.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                               "-s", f"{Ww}x{Hh}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "17",
                               "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        t = torch.tensor([0], device=dev)
        i, total = 0, len(chunks)
        for wb, lb in datagen(chunks, lat_c, batch_size=x.batch, delay_frame=0, device=dev):
            pred = unet.model(lb.to(dev), t, encoder_hidden_states=pe(wb.to(dev))).sample
            for rosto in vae.decode_latents(pred):
                x1, y1, x2, y2 = caixas_c[i % len(caixas_c)]
                base = frames_c[i % len(frames_c)].copy()
                r = cv2.resize(rosto.astype(np.uint8), (x2 - x1, y2 - y1))
                m = mascara_boca(x2 - x1, y2 - y1)
                reg = base[y1:y2, x1:x2].astype(np.float32)
                base[y1:y2, x1:x2] = (r * m + reg * (1 - m)).astype(np.uint8)
                ff.stdin.write(base.tobytes())
                i += 1
            print(f"  {i}/{total} quadros ({time.time()-t0:.0f}s)", flush=True)
        ff.stdin.close(); ff.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", x.audio, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", x.out], check=True)
    os.remove(tmp)
    print(f"pronto: {x.out} em {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
