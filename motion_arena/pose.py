from pathlib import Path
from statistics import median

import cv2
import mediapipe as mp


class Sensor:
    def __init__(self, indice):
        opt = mp.tasks.vision.PoseLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_buffer=Path("modelos/pose.task").read_bytes()
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
        )
        self.detector = mp.tasks.vision.PoseLandmarker.create_from_options(opt)
        try:
            self.video = cv2.VideoCapture(indice)
        except cv2.error as erro:
            self.detector.close()
            raise ValueError("Falha ao abrir a câmera.") from erro
        self.calibrar()
        if not self.video.isOpened():
            self.fechar()
            raise ValueError("Câmera indisponível. Experimente --controle teclado.")

    def calibrar(self):
        self.base = None
        self.amostras = []

    def ler(self, t):
        ok, img = self.video.read()
        if not ok:
            return None
        rgb = cv2.cvtColor(cv2.flip(img, 1), cv2.COLOR_BGR2RGB)
        frame = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        leitura = self.detector.detect_for_video(frame, t)
        if not leitura.pose_landmarks:
            return None
        pts = leitura.pose_landmarks[0]
        if min(pts[i].visibility for i in (11, 12, 23, 24)) < 0.5:
            return None
        largura = abs(pts[11].x - pts[12].x)
        if largura < 0.06:
            return None
        x = (pts[11].x + pts[12].x - pts[23].x - pts[24].x) / 2
        y = (pts[23].y + pts[24].y) / 2
        if not self.base:
            self.amostras.append((t, x, y, largura))
            if t - self.amostras[0][0] >= 2000:
                self.base = [median(l[i] for l in self.amostras) for i in (1, 2, 3)]
            return None
        a, b, escala = self.base
        bracos = all(
            pts[i].visibility > 0.5 and pts[i].y < pts[i - 4].y for i in (15, 16)
        )
        return (
            (x - a) / escala,
            (y - b) * img.shape[0] / (escala * img.shape[1]),
            bracos,
        )

    def fechar(self):
        self.video.release()
        self.detector.close()
