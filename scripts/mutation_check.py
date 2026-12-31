"""Mutacao dirigida: cada mutante precisa quebrar a bateria de expectativas."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BATERIA = """
import sys
sys.path.insert(0, sys.argv[1])
from memoria_com_dono_mcp.core.memoria import MemoriaComDono
memoria = MemoriaComDono()
memoria.registrar("a", "segredo de A", agora=1000)
assert len(memoria.buscar("a", agora=1001)) == 1
assert memoria.buscar("b", agora=1001) == []
registro = memoria.registrar("a", "temporário", ttl_segundos=60, agora=1000)
assert registro["expira_em"] == 1060
assert [r["texto"] for r in memoria.buscar("a", agora=2000)] == ["segredo de A"]
print("bateria OK")
"""


def rodar_bateria(src: Path) -> bool:
    processo = subprocess.run(
        [sys.executable, "-c", BATERIA, str(src)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return processo.returncode == 0


def main() -> int:
    config = json.loads((RAIZ / "mutation.config.json").read_text(encoding="utf-8"))
    if not rodar_bateria(RAIZ / "src"):
        print("bateria falha no código original: mutação sem sentido")
        return 1
    mortos = 0
    for mutante in config["mutantes"]:
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp)
            shutil.copytree(RAIZ / "src", destino / "src")
            shutil.copytree(RAIZ / "data", destino / "data")
            arquivo = destino / mutante["arquivo"]
            texto = arquivo.read_text(encoding="utf-8")
            if mutante["de"] not in texto:
                print(f"mutante {mutante['nome']}: alvo não encontrado")
                return 1
            arquivo.write_text(texto.replace(mutante["de"], mutante["para"], 1), encoding="utf-8")
            if rodar_bateria(destino / "src"):
                print(f"mutante SOBREVIVEU: {mutante['nome']}")
            else:
                mortos += 1
                print(f"mutante morto: {mutante['nome']}")
    total = len(config["mutantes"])
    placar = round(100 * mortos / total)
    print(f"mutação: {mortos}/{total} mortos, placar {placar}, break {config['break']}")
    return 0 if placar >= config["break"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
