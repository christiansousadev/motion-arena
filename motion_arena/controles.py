import json
from pathlib import Path

CONFIG = json.loads(
    (Path(__file__).resolve().parents[1] / "config/controles.json").read_text()
)


class Gestos:
    def __init__(self):
        self.rearmar = True
        self.deslocamento = 0
        self.desde = 0
        self.erguido = False
        self.baixo = False
        self.ultima_pose = None

    def ler(self, t, medidas):
        if self.ultima_pose is None:
            self.ultima_pose = t
        if medidas is None:
            self.desde = t
            return ["pausar"] if t - self.ultima_pose > CONFIG["perda_ms"] else []
        self.ultima_pose = t
        x, y, bracos = medidas
        resultado = []
        if x > CONFIG["inclinacao"]:
            lado = 1
        elif x < -CONFIG["inclinacao"]:
            lado = -1
        elif abs(x) < CONFIG["rearme"]:
            lado = 0
        else:
            lado = None
        if lado != self.deslocamento:
            self.desde = t
            self.deslocamento = lado
        if lado == 0 and t - self.desde >= CONFIG["neutro_ms"]:
            self.rearmar = True
        if lado and self.rearmar and t - self.desde >= CONFIG["gesto_ms"]:
            resultado.append("direita" if lado == 1 else "esquerda")
            self.rearmar = False
        if not self.baixo and y >= CONFIG["descer"]:
            self.baixo = True
            resultado.append("abaixar")
        elif self.baixo and y < CONFIG["subir"]:
            self.baixo = False
            resultado.append("levantar")
        if bracos and not self.erguido:
            resultado.append("saltar")
        self.erguido = bracos
        return resultado
