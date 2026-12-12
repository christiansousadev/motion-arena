import json
from pathlib import Path

from motion_arena.controles import Gestos
from motion_arena.ranking import ranking, registrar
from motion_arena.simulacao import Partida, executar, gerar_pista


def test_roteiro(tmp_path):
    pista = json.loads(Path("dados/exemplo/pista.json").read_text())
    cmds = [
        json.loads(l)
        for l in Path("dados/exemplo/comandos.jsonl").read_text().splitlines()
    ]
    ref = json.loads(Path("esperado/partida.json").read_text())
    p = executar(pista, cmds)
    assert p.resumo() == ref and len(p.eventos) == 6
    assert executar(pista, []).pontos == 20
    for fps in (30, 60):
        outro = Partida(pista, cmds)
        for i in range(7 * fps):
            outro.avancar(i * 1000 / fps)
        assert outro.eventos == p.eventos
    db = tmp_path / "r.db"
    for _ in range(2):
        registrar(db, "1", "Lia", "treino", 39, p)
    assert len(ranking(db)) == 1


def test_salto():
    for t, energia in [(1580, 3), (1600, 2)]:
        p = executar(
            {"duracao": 2000, "objetos": [dict(id="B", t_ms=t, faixa=1)]},
            [dict(t_ms=1000, acao="saltar")],
        )
        assert p.energia == energia


def test_gestos():
    g = Gestos()
    assert g.ler(0, (0, 0, True)) == ["saltar"]
    assert not g.ler(3000, (0, 0, True))
    assert g.ler(3510, None) == ["pausar"]
    g.ler(3700, (0.5, 0, False))
    assert g.ler(4000, (0.5, 0, False)) == ["direita"]
    assert not g.ler(4300, (0.5, 0, False))


def test_ondas_e_colisoes():
    for s in range(25):
        pista = gerar_pista(s)
        assert pista == gerar_pista(s)
        faixa = 1
        acoes = []
        for o in pista["objetos"]:
            if o["id"][0] != "C" and o["faixa"] == faixa:
                deslocamento = 1 if faixa < 2 else -1
                acoes.append(
                    dict(
                        t_ms=o["t_ms"] - 200,
                        acao="direita" if deslocamento == 1 else "esquerda",
                    )
                )
                faixa += deslocamento
        assert executar(pista, acoes).energia == 3
    p = executar(
        {
            "duracao": 3000,
            "objetos": [dict(id=f"B{i}", faixa=1, t_ms=i * 200) for i in range(4)],
        },
        [],
    )
    assert p.motivo == "energia" and len(p.eventos) == 3
