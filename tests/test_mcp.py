from memoria_com_dono_mcp.app import chamar_ferramenta, tratar_jsonrpc
from memoria_com_dono_mcp.core.memoria import MemoriaComDono


def memoria_com_donos():
    memoria = MemoriaComDono()
    memoria.registrar_token("cliente-a", "token-a-longo-secreto")
    memoria.registrar_token("cliente-b", "token-b-longo-secreto")
    return memoria


def test_initialize_tools_list_e_ping():
    memoria = memoria_com_donos()
    assert tratar_jsonrpc(memoria, None, {"id": 1, "method": "initialize"})["result"]
    ferramentas = tratar_jsonrpc(memoria, None, {"id": 2, "method": "tools/list"})
    nomes = [f["name"] for f in ferramentas["result"]["tools"]]
    assert "memoria_registrar" in nomes and "memoria_buscar" in nomes
    assert tratar_jsonrpc(memoria, None, {"id": 3, "method": "ping"})["result"] == {}
    assert tratar_jsonrpc(memoria, None, {"id": 4, "method": "inventado"})["error"]


def test_tools_call_exige_dono_e_isola():
    memoria = memoria_com_donos()
    sem_dono = tratar_jsonrpc(
        memoria,
        None,
        {"id": 1, "method": "tools/call", "params": {"name": "memoria_buscar", "arguments": {}}},
    )
    assert sem_dono["error"]["code"] == -32001
    chamar_ferramenta(memoria, "cliente-a", "memoria_registrar", {"texto": "dado do cliente A"})
    busca_b = chamar_ferramenta(memoria, "cliente-b", "memoria_buscar", {"termo": "cliente"})
    assert busca_b["resultados"] == []
    busca_a = chamar_ferramenta(memoria, "cliente-a", "memoria_buscar", {})
    assert len(busca_a["resultados"]) == 1


def test_explicar_caso_e_ferramenta_invalida():
    memoria = memoria_com_donos()
    caso = chamar_ferramenta(memoria, "cliente-a", "explicar_caso", {})
    assert "19 CVEs" in caso["caso"]
    erro = tratar_jsonrpc(
        memoria,
        "cliente-a",
        {"id": 9, "method": "tools/call", "params": {"name": "inventada", "arguments": {}}},
    )
    assert erro["error"]
