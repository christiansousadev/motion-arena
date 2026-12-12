from collections import deque
from random import Random

PASSO = 20


def gerar_pista(semente):
    """Uma barreira por onda. Uma faixa adjacente sempre permanece aberta."""
    rng = Random(semente)
    t = 1700
    objetos = []
    while t < 60000:
        id = rng.choice(["A", "B"]) + str(len(objetos))
        via = rng.randrange(3)
        objetos.append(dict(id=id, t_ms=t, faixa=via))
        outra = rng.choice([x for x in range(3) if x != via])
        objetos.append(dict(id="C" + str(len(objetos)), t_ms=t, faixa=outra))
        t += max(800, 1500 - 20 * (t // 1200))
    return {"duracao": 60000, "objetos": objetos}


class Partida:
    def __init__(self, pista, comandos=()):
        self.pista = pista
        self.objetos = deque(sorted(pista["objetos"], key=lambda o: o["t_ms"]))
        if len(set(o["id"] for o in self.objetos)) != len(self.objetos):
            raise ValueError("Objeto duplicado.")
        self.entradas = deque(sorted(comandos, key=lambda c: c["t_ms"]))
        self.tempo = 0
        self.faixa = 1
        self.abaixado = False
        self.salto_ate = 0
        self.pontos = 0
        self.energia = 3
        self.celulas = 0
        self.obstaculos = 0
        self.colisoes = 0
        self.eventos = []
        self.motivo = None
        self.comandos = []

    def comandar(self, acao):
        if self.motivo:
            return
        self.comandos.append({"t_ms": self.tempo, "acao": acao})
        if acao == "direita":
            self.faixa = min(2, self.faixa + 1)
        elif acao == "esquerda":
            self.faixa = max(0, self.faixa - 1)
        elif acao == "levantar":
            self.abaixado = False
        elif acao == "abaixar" and self.tempo >= self.salto_ate:
            self.abaixado = True
        elif acao == "saltar" and not self.abaixado and self.tempo >= self.salto_ate:
            self.salto_ate = self.tempo + 600

    def resolver(self, o):
        tipo = o["id"][0]
        resultado = "outra_faixa"
        if o["faixa"] == self.faixa:
            if tipo == "C":
                self.celulas += 1
                self.pontos += 10
                resultado = "coleta"
            elif (tipo == "A" and self.abaixado) or (
                tipo == "B" and self.tempo < self.salto_ate
            ):
                self.obstaculos += 1
                self.pontos += 20
                resultado = "superado"
            else:
                self.energia -= 1
                self.colisoes += 1
                resultado = "colisao"
                if not self.energia:
                    self.motivo = "energia"
        self.eventos.append({"id": o["id"], "t_ms": self.tempo, "resultado": resultado})

    def passo(self):
        if self.motivo:
            return
        while self.entradas and self.entradas[0]["t_ms"] <= self.tempo:
            self.comandar(self.entradas.popleft()["acao"])
        while (
            self.objetos and self.objetos[0]["t_ms"] <= self.tempo and not self.motivo
        ):
            self.resolver(self.objetos.popleft())
        if not self.motivo:
            if self.tempo >= self.pista["duracao"]:
                self.motivo = "tempo"
            else:
                self.tempo += PASSO

    def avancar(self, alvo):
        while self.tempo < alvo and not self.motivo:
            self.passo()

    def resumo(self):
        return {
            k: getattr(self, k)
            for k in (
                "pontos",
                "energia",
                "celulas",
                "obstaculos",
                "colisoes",
                "motivo",
            )
        }


def executar(pista, comandos):
    p = Partida(pista, comandos)
    while not p.motivo:
        p.passo()
    return p
