import io
import json
import sys
import threading
import time
import urllib.error
import urllib.request

import pytest

from memoria_com_dono_mcp.app import chamar_ferramenta, memoria_de_ambiente, servir
from memoria_com_dono_mcp.cli import main


def test_ferramentas_apagar_metricas_e_ambiente(monkeypatch):
    monkeypatch.setenv("MEMORIA_TOKENS", "cliente-a:token-a-longo-secreto,lixo-sem-dois-pontos")
    memoria = memoria_de_ambiente()
    assert memoria.dono_do_token("token-a-longo-secreto") == "cliente-a"
    registro = chamar_ferramenta(memoria, "cliente-a", "memoria_registrar", {"texto": "nota"})
    assert chamar_ferramenta(memoria, "cliente-a", "memoria_metricas", {})["registros"] == 1
    prova = chamar_ferramenta(memoria, "cliente-a", "memoria_apagar", {"id": registro["id"]})
    assert prova["apagado"] is True
    with pytest.raises(ValueError):
        memoria.apagar("", registro["id"])


def test_cli_http_e_stdio_invalido(monkeypatch, capsys):
    chamado = {}
    monkeypatch.setattr(
        "memoria_com_dono_mcp.cli.servir",
        lambda host, porta: chamado.update(host=host, porta=porta),
    )
    assert main(["--transporte", "http", "--porta", "4999"]) == 0
    assert chamado == {"host": "127.0.0.1", "porta": 4999}
    monkeypatch.setenv("MEMORIA_DONO", "cliente-a")
    monkeypatch.setattr(sys, "stdin", io.StringIO(chr(10) + "nao-json" + chr(10)))
    assert main(["--transporte", "stdio"]) == 0
    assert json.loads(capsys.readouterr().out)["error"]


def test_servidor_http_real(monkeypatch):
    monkeypatch.setenv("MEMORIA_TOKENS", "cliente-a:token-a-longo-secreto")
    porta = 48175
    fio = threading.Thread(target=servir, args=("127.0.0.1", porta), daemon=True)
    fio.start()
    base = "http://127.0.0.1:" + str(porta)
    for _ in range(50):
        try:
            with urllib.request.urlopen(base + "/healthz", timeout=1) as resposta:
                assert json.loads(resposta.read())["ok"] is True
            break
        except OSError:
            time.sleep(0.1)
    with pytest.raises(urllib.error.HTTPError):
        urllib.request.urlopen(base + "/outro", timeout=2)
    pedido = urllib.request.Request(
        base + "/mcp",
        method="POST",
        data=json.dumps(
            {
                "id": 1,
                "method": "tools/call",
                "params": {"name": "memoria_registrar", "arguments": {"texto": "via http"}},
            }
        ).encode(),
        headers={
            "content-type": "application/json",
            "authorization": "Bearer token-a-longo-secreto",
        },
    )
    with urllib.request.urlopen(pedido, timeout=2) as resposta:
        corpo = json.loads(resposta.read())
    assert corpo["result"]["structuredContent"]["dono"] == "cliente-a"
    sem_token = urllib.request.Request(
        base + "/mcp", method="POST", data=b"nao-json", headers={"content-type": "application/json"}
    )
    with urllib.request.urlopen(sem_token, timeout=2) as resposta:
        assert json.loads(resposta.read())["error"]
    errado = urllib.request.Request(base + "/outro", method="POST", data=b"{}")
    with pytest.raises(urllib.error.HTTPError):
        urllib.request.urlopen(errado, timeout=2)
