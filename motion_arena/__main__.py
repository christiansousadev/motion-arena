import argparse
import json
from pathlib import Path

from .ranking import ranking
from .simulacao import executar, gerar_pista


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("modo", choices=["jogar", "ranking", "replay"])
    cli.add_argument("--controle", choices=["teclado", "camera"], default="teclado")
    cli.add_argument("--indice", type=int, default=0)
    cli.add_argument("--apelido", default="Visitante")
    cli.add_argument("--nivel", choices=["treino", "livre"], default="treino")
    cli.add_argument("--semente", type=int, default=39)
    cli.add_argument("--pista", type=Path, default=Path("dados/exemplo/pista.json"))
    cli.add_argument(
        "--comandos", type=Path, default=Path("dados/exemplo/comandos.jsonl")
    )
    cli.add_argument("--gravar", type=Path)
    cli.add_argument("--saida", type=Path, default=Path("saida/partida.json"))
    cli.add_argument("--banco", default="local/recordes.sqlite")
    cli.add_argument("--sem-janela", action="store_true")
    cli.add_argument("--silencioso", action="store_true")
    a = cli.parse_args()
    if a.modo == "ranking":
        print(json.dumps(ranking(a.banco), indent=2))
        return
    pista = (
        gerar_pista(a.semente)
        if a.nivel == "livre"
        else json.loads(a.pista.read_text())
    )
    comandos = []
    if a.modo == "replay":
        comandos = [
            json.loads(l) for l in a.comandos.read_text().splitlines() if l.strip()
        ]
        if a.sem_janela:
            p = executar(pista, comandos)
            a.saida.parent.mkdir(parents=True, exist_ok=True)
            a.saida.write_text(
                json.dumps(p.resumo() | {"eventos": p.eventos}, indent=2)
            )
            print(p.resumo())
            return
    from .tela import abrir

    try:
        abrir(a, pista, comandos)
    except (ValueError, OSError, ImportError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
