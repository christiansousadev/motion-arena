import sqlite3
from contextlib import closing
from pathlib import Path


def abrir(db):
    Path(db).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db)
    con.execute("""CREATE TABLE IF NOT EXISTS partida(id TEXT PRIMARY KEY, apelido TEXT, modo TEXT,
    versao TEXT, semente INTEGER,pontos INTEGER,energia INTEGER,duracao_ms INTEGER,fim_utc TEXT DEFAULT CURRENT_TIMESTAMP)""")
    return con


def registrar(db, id, apelido, modo, semente, p):
    if not p.motivo or modo == "replay":
        return
    with closing(abrir(db)) as con, con:
        con.execute(
            "INSERT OR IGNORE INTO partida VALUES(?,?,?,'1',?,?,?,?,CURRENT_TIMESTAMP)",
            (id, apelido, modo, semente, p.pontos, p.energia, p.tempo),
        )


def ranking(db):
    with closing(abrir(db)) as con:
        con.row_factory = sqlite3.Row
        return [
            dict(l)
            for l in con.execute("""SELECT apelido,modo,pontos,energia,duracao_ms,fim_utc FROM partida
            ORDER BY modo,pontos DESC,energia DESC,fim_utc LIMIT 100""")
        ]
