"""Fuzz da memória: dono qualquer nunca cruza caixa."""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from memoria_com_dono_mcp.core.memoria import MemoriaComDono  # noqa: E402

random.seed(20261231)
memoria = MemoriaComDono()
for i in range(2000):
    dono = random.choice(["a", "b", "c", ""])
    texto = random.choice(["nota", "", "x" * 5000, "segredo de outro"])
    try:
        memoria.registrar(dono, texto, agora=1000 + i)
    except ValueError:
        pass
    for outro in ("a", "b", "c"):
        for registro in memoria.buscar(outro, agora=1000 + i):
            assert registro["dono"] == outro
print("fuzz OK: 2000 operações sem cruzamento de dono")
