import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pygame as pg
import pytest
from motion_arena import tela


def tecla(key, tipo=pg.KEYDOWN):
    return pg.event.Event(tipo, key=key)


def simular(monkeypatch, quadros, controle="teclado", comandos=(), modo="jogar"):
    """Reproduz eventos com relógio controlado e a saída de vídeo em memória."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    tempos = iter([t for t, _ in quadros] + [5000])
    entradas = iter([ev for _, ev in quadros] + [[pg.event.Event(pg.QUIT)]])
    monkeypatch.setattr(pg.time, "get_ticks", lambda: next(tempos))
    monkeypatch.setattr(pg.time, "Clock", lambda: SimpleNamespace(tick=lambda fps: 20))
    monkeypatch.setattr(pg.event, "get", lambda: next(entradas))
    estados = []

    def observar(superficie, p, aviso):
        estados.append((p.tempo, p.abaixado, p.faixa, aviso, list(p.comandos)))

    monkeypatch.setattr(tela, "desenhar", observar)
    args = SimpleNamespace(
        silencioso=True, controle=controle, indice=0, modo=modo, nivel="treino"
    )
    tela.abrir(args, {"duracao": 6000, "objetos": []}, comandos)
    return estados


@pytest.mark.parametrize("soltar", [2, 4])
def test_soltar_ao_pausar_ou_retomar(monkeypatch, soltar):
    frames = [
        (0, [tecla(pg.K_DOWN)]),
        (20, [tecla(pg.K_p)]),
        (40, []),
        (60, [tecla(pg.K_p)]),
        (80, []),
        (1560, []),
    ]
    frames[soltar][1].append(tecla(pg.K_DOWN, pg.KEYUP))
    estados = simular(monkeypatch, frames)
    assert all(e[:2] == (20, True) for e in estados[:-1])
    assert estados[-1][:2] == (40, False)
    assert estados[-1][-1] == [
        dict(t_ms=0, acao="abaixar"),
        dict(t_ms=20, acao="levantar"),
    ]


def test_camera_indisponivel_mantem_teclado(monkeypatch):
    sensor = Mock(side_effect=ValueError("Dispositivo ausente"))
    monkeypatch.setitem(
        sys.modules, "motion_arena.pose", SimpleNamespace(Sensor=sensor)
    )
    estados = simular(
        monkeypatch,
        [(0, []), (20, [tecla(pg.K_p)]), (1520, [tecla(pg.K_LEFT)])],
        "camera",
    )
    sensor.assert_called_once_with(0)
    assert "teclado" in estados[0][3]
    assert estados[0][0] == estados[1][0] == 0
    assert estados[2][:3] == (20, False, 0)


def test_replay_ignora_camera_e_teclado(monkeypatch):
    sensor = Mock(side_effect=AssertionError("Replay não usa câmera"))
    monkeypatch.setitem(
        sys.modules, "motion_arena.pose", SimpleNamespace(Sensor=sensor)
    )
    estados = simular(
        monkeypatch,
        [(0, []), (20, [tecla(pg.K_DOWN, pg.KEYUP)])],
        "camera",
        [dict(t_ms=0, acao="abaixar")],
        "replay",
    )
    assert estados[-1][1]
    sensor.assert_not_called()
