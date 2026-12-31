import io
import json
import sys
from datetime import date

from memoria_com_dono_mcp.cli import main
from memoria_com_dono_mcp.core.dados import carregar_frescor, frescor_vencido


def test_stdio_initialize(monkeypatch, capsys):
    monkeypatch.setattr(
        sys, "stdin", io.StringIO(json.dumps({"id": 1, "method": "initialize"}) + "\n")
    )
    assert main(["--transporte", "stdio"]) == 0
    saida = json.loads(capsys.readouterr().out)
    assert saida["result"]["serverInfo"]["name"] == "memoria-com-dono-mcp"


def test_frescor():
    assert carregar_frescor()["valido_ate"] == "2027-03-31"
    assert frescor_vencido(date(2026, 12, 31)) is False
    assert frescor_vencido(date(2027, 4, 1)) is True
