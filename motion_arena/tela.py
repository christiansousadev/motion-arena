import math
import random
import sys
import uuid
from array import array

import pygame as pg

from .controles import Gestos
from .ranking import registrar
from .simulacao import PASSO, Partida


def texto(tela, valor, pos, tamanho, cor="#f5f9ff", centro=False):
    f = pg.font.SysFont("segoeui", tamanho, bold=True)
    t = f.render(str(valor), True, cor)
    tela.blit(t, t.get_rect(center=pos) if centro else pos)


def desenhar(tela, p, mensagem="", sub=""):
    tela.fill("#100e29")
    sorteio = random.Random(39)
    for _ in range(100):
        x = sorteio.randint(0, 960)
        y = (sorteio.randrange(600) + p.tempo // 60) % 600
        pg.draw.circle(tela, "#504574", (x, y), sorteio.choice([1, 2]))
    for i in range(3):
        x = 245 + i * 235
        pg.draw.rect(
            tela,
            "#28234a" if p.faixa == i else "#1c193a",
            (x - 109, 96, 218, 439),
            border_radius=22,
        )
        for y in range(100, 500, 52):
            pg.draw.line(
                tela,
                "#393663",
                (x - 81, y + p.tempo // 9 % 52),
                (x + 81, y + p.tempo // 9 % 52),
                1,
            )
    pg.draw.line(tela, "#5ed8ea", (139, 464), (821, 464), 2)
    for o in p.objetos:
        y = 460 - int((o["t_ms"] - p.tempo) * 0.23)
        if y < 105:
            break
        x = 245 + 235 * o["faixa"]
        if o["id"][0] == "C":
            for raio, cor in ((27, "#926332"), (20, "#ffe169"), (11, "#fff7c2")):
                pg.draw.polygon(
                    tela,
                    cor,
                    [(x - raio, y), (x, y - raio), (x + raio, y), (x, y + raio)],
                )
        elif o["id"][0] == "A":
            pg.draw.lines(
                tela,
                "#c8a1ff",
                False,
                [
                    (x - 69, y + 14),
                    (x - 69, y - 18),
                    (x + 69, y - 18),
                    (x + 69, y + 14),
                ],
                10,
            )
            texto(tela, "ABAIXAR", (x, y - 37), 17, "#e1ceff", True)
        else:
            pg.draw.rect(tela, "#ff7256", (x - 65, y - 13, 130, 26), border_radius=5)
            for k in range(-49, 56, 22):
                pg.draw.line(
                    tela, "#812f54", (x + k - 6, y + 10), (x + k + 6, y - 10), 5
                )
            texto(tela, "SALTAR", (x, y - 32), 17, "#ffaf99", True)
    x = 245 + 235 * p.faixa
    salto = (
        round(88 * math.sin(math.pi * (p.salto_ate - p.tempo) / 600))
        if p.tempo < p.salto_ate
        else 0
    )
    y = 455 - salto + (17 if p.abaixado else 0)
    pg.draw.ellipse(tela, "#0d0928", (x - 40, 486, 80, 12))
    if not p.abaixado:
        pg.draw.rect(tela, "#26adbc", (x - 25, y, 50, 31), border_radius=9)
        for d in (-1, 1):
            pg.draw.circle(tela, "#bdfbff", (x + 17 * d, y + 29), 7)
    pg.draw.rect(tela, "#6af7ec", (x - 38, y - 34, 76, 46), border_radius=15)
    pg.draw.rect(tela, "#121932", (x - 30, y - 25, 60, 27), border_radius=10)
    for d in (-1, 1):
        pg.draw.circle(tela, "#82fff1", (x + d * 13, y - 12), 5)
    texto(tela, "Circuito de luz", (36, 20), 32, "#68ffe9")
    texto(tela, f"{p.pontos:03} pontos", (397, 24), 26)
    texto(tela, "Energia", (700, 29), 19)
    for i in range(3):
        pg.draw.rect(
            tela,
            "#ff826c" if i < p.energia else "#4d375a",
            (785 + i * 42, 33, 35, 16),
            border_radius=4,
        )
    texto(
        tela,
        sub
        or "←   →    Mudar de faixa      ↓    Abaixar      Espaço    Saltar      P    Pausa      Esc    Sair",
        (480, 566),
        17,
        "#c1b8ec",
        True,
    )
    if mensagem:
        pg.draw.rect(tela, "#100e29", (121, 209, 718, 106), border_radius=18)
        texto(tela, mensagem, (480, 261), 25, "#ffdf76", True)
    pg.display.flip()


def abrir(args, pista, comandos):
    pg.display.init()
    pg.font.init()
    tela = pg.display.set_mode((960, 600))
    pg.display.set_caption("MotionArena · Circuito de luz")
    som = None
    if not args.silencioso:
        try:
            pg.mixer.init(frequency=22050, channels=1, size=-16)
            som = pg.mixer.Sound(
                buffer=array(
                    "h",
                    [
                        int(2900 * math.sin(i * 0.17) * (1 - i / 3200))
                        for i in range(3200)
                    ],
                )
            )
        except pg.error:
            pass
    camera = None
    sem_camera = False
    if args.controle == "camera" and args.modo != "replay":
        try:
            from .pose import Sensor

            camera = Sensor(args.indice)
        except (ImportError, OSError, RuntimeError, ValueError) as erro:
            print(f"Controle por câmera indisponível: {erro}", file=sys.stderr)
            sem_camera = True
    relogio = pg.time.Clock()
    gestos = Gestos()
    teclas = {pg.K_LEFT: "esquerda", pg.K_RIGHT: "direita", pg.K_SPACE: "saltar"}
    tecla_baixo = False
    p = Partida(pista, comandos)
    id = uuid.uuid4().hex
    pausa = sem_camera
    retomar = 0
    saldo = 0
    gravado = False
    modo = "replay" if args.modo == "replay" else args.nivel
    try:
        while True:
            delta = relogio.tick(60)
            agora = pg.time.get_ticks()
            acoes = []
            for ev in pg.event.get():
                if (
                    ev.type == pg.QUIT
                    or ev.type == pg.KEYDOWN
                    and ev.key == pg.K_ESCAPE
                ):
                    return
                if ev.type == pg.KEYDOWN:
                    if ev.key == pg.K_p and not p.motivo:
                        pausa = not pausa
                        if not pausa:
                            retomar = agora + 1500
                            sem_camera = False
                    elif ev.key == pg.K_r:
                        p = Partida(pista, comandos)
                        id = uuid.uuid4().hex
                        pausa = gravado = sem_camera = False
                        saldo = retomar = 0
                    elif ev.key == pg.K_c and camera:
                        camera.calibrar()
                        gestos = Gestos()
                    elif ev.key == pg.K_t and camera:
                        camera.fechar()
                        camera = None
                    elif ev.key == pg.K_m and som:
                        som.set_volume(0 if som.get_volume() else 1)
                    elif ev.key == pg.K_DOWN:
                        tecla_baixo = True
                    elif ev.key in teclas and modo != "replay":
                        acoes.append(teclas[ev.key])
                if ev.type == pg.KEYUP and ev.key == pg.K_DOWN:
                    tecla_baixo = False
            aviso = ""
            if camera and not p.motivo:
                med = camera.ler(agora)
                if not camera.base:
                    aviso = "Fique no centro por 2 s   •   T para teclado"
                else:
                    acoes.extend(
                        a
                        for a in gestos.ler(agora, med)
                        if a not in ("abaixar", "levantar")
                    )
                if "pausar" in acoes:
                    pausa = True
            if p.motivo:
                if not gravado:
                    registrar(args.banco, id, args.apelido, modo, args.semente, p)
                    if args.gravar:
                        import json

                        args.gravar.parent.mkdir(parents=True, exist_ok=True)
                        args.gravar.write_text(
                            "".join(json.dumps(e) + "\n" for e in p.comandos)
                        )
                    gravado = True
                aviso = f"{p.pontos} pontos    {p.celulas} células    {p.colisoes} colisões    R para repetir"
            elif sem_camera:
                aviso = "Câmera indisponível   •   P para jogar com teclado"
            elif pausa:
                aviso = (
                    "P para retomar   •   C recalibrar   •   T teclado"
                    if camera
                    else "P para retomar"
                )
            elif agora < retomar:
                aviso = "Prepare-se…"
            elif not aviso:
                # Reconcilie a postura ao retomar, mesmo se a tecla foi solta durante a pausa.
                abaixar = tecla_baixo or (camera is not None and gestos.baixo)
                if (
                    modo != "replay"
                    and abaixar != p.abaixado
                    and p.tempo >= p.salto_ate
                ):
                    p.comandar("abaixar" if abaixar else "levantar")
                for a in acoes:
                    p.comandar(a)
                saldo += delta
                antes = len(p.eventos)
                while saldo >= PASSO:
                    p.passo()
                    saldo -= PASSO
                if len(p.eventos) > antes and som:
                    som.play()
            desenhar(tela, p, aviso)
    finally:
        if camera:
            camera.fechar()
        pg.quit()
