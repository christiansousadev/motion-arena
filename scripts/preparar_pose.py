"""Baixa apenas o modelo fixado no manifesto e valida os bytes antes de instalar."""

import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

pasta = Path(__file__).resolve().parents[1] / "modelos"
meta = json.loads((pasta / "manifesto.json").read_text())
destino = pasta / meta["arquivo"]
if (
    destino.exists()
    and hashlib.sha256(destino.read_bytes()).hexdigest() == meta["sha256"]
):
    print("Modelo já verificado", destino)
else:
    with urlopen(meta["url"], timeout=60) as origem:
        conteudo = origem.read()
    if hashlib.sha256(conteudo).hexdigest() != meta["sha256"]:
        raise ValueError("O hash do modelo diverge do manifesto.")
    temporario = destino.with_suffix(".tmp")
    temporario.write_bytes(conteudo)
    temporario.replace(destino)
    print("Instalado", destino)
