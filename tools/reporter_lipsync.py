#!/usr/bin/env python3
"""Repórter virtual da Folha de Bel: sincroniza a boca da repórter com uma narração (lip sync).

Usa o MuseTalk 1.5 (MIT, Tencent Music) rodando em CPU, numa versão enxuta:
- 68 pontos do rosto pelo face-alignment (no lugar do mmpose/DWPose), mesmo recorte do MuseTalk;
- máscara suave dentro do contorno da mandíbula (no lugar do modelo de face parsing).

O vídeo base (a repórter olhando para a câmera) é repetido em vai-e-volta até cobrir a narração.

Precisa de:
  - código do MuseTalk:  git clone https://github.com/TMElyralab/musetalk  (MUSETALK_DIR)
  - pesos em MUSETALK_MODELS: musetalkV15/{musetalk.json,unet.pth}, sd-vae/, whisper/ (whisper-tiny)
  - venv com torch (CPU), diffusers, transformers, einops, librosa, soundfile, opencv-python-headless<5, face-alignment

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


def pontos_rosto(frames):
    """68 pontos do rosto (padrão iBUG) em cada quadro, suavizados no tempo para a boca não tremer."""
    import face_alignment
    fa = face_alignment.FaceAlignment(face_alignment.LandmarksType.TWO_D, device="cpu")
    pts, ultimo = [], None
    for f in frames:
        r = fa.get_landmarks(f[:, :, ::-1])
        if r:
            ultimo = max(r, key=lambda p: np.ptp(p[:, 0]) * np.ptp(p[:, 1]))
        if ultimo is None:
            raise SystemExit("nenhum rosto encontrado no vídeo base")
        pts.append(ultimo)
    p = np.array(pts, dtype=float)
    k = 5
    pad = np.pad(p, ((k // 2, k // 2), (0, 0), (0, 0)), mode="edge")
    return np.stack([pad[i:i + k].mean(0) for i in range(len(pts))])


def caixa_musetalk(lm, H, margem=10):
    """Mesmo recorte do MuseTalk 1.5: do nariz para cima na mesma distância do nariz ao queixo."""
    meio = lm[29, 1]
    dist = lm[:, 1].max() - meio
    y1 = int(max(0, meio - dist))
    x1, x2 = int(lm[:, 0].min()), int(lm[:, 0].max())
    y2 = int(min(H, lm[:, 1].max() + margem))
    return x1, y1, x2, y2


def mascara_boca(lm, caixa):
    """Máscara suave dentro do contorno da mandíbula, da altura do nariz para baixo."""
    x1, y1, x2, y2 = caixa
    w, h = x2 - x1, y2 - y1
    m = np.zeros((h, w), np.float32)
    topo = lm[33, 1] - 0.15 * (lm[8, 1] - lm[33, 1])  # um pouco acima da base do nariz
    contorno = [(lm[i, 0], max(lm[i, 1], topo)) for i in range(2, 15)]
    contorno += [(lm[14, 0], topo), (lm[2, 0], topo)]
    poly = np.array([(px - x1, py - y1) for px, py in contorno], np.int32)
    cv2.fillPoly(m, [poly], 1.0)
    # encolhe um pouco e suaviza a borda para não marcar a junção
    m = cv2.erode(m, np.ones((5, 5), np.uint8), iterations=max(1, w // 60))
    m = cv2.GaussianBlur(m, (0, 0), sigmaX=max(2, w * 0.03))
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
    H0 = frames[0].shape[0]
    pts = pontos_rosto(frames)
    caixas = [caixa_musetalk(lm, H0) for lm in pts]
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
        pts_c = list(pts) + list(pts[::-1])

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
                m = mascara_boca(pts_c[i % len(pts_c)], (x1, y1, x2, y2))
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
