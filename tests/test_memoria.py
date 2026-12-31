import pytest

from memoria_com_dono_mcp.core.memoria import MemoriaComDono


def test_isolamento_entre_donos():
    memoria = MemoriaComDono()
    memoria.registrar("cliente-a", "Prefere relatório às sextas", agora=1000)
    memoria.registrar("cliente-b", "Segredo do cliente B", agora=1000)
    assert [r["texto"] for r in memoria.buscar("cliente-a", agora=1001)] == [
        "Prefere relatório às sextas"
    ]
    assert memoria.buscar("cliente-a", "Segredo", agora=1001) == []
    assert len(memoria.buscar("cliente-b", agora=1001)) == 1


def test_dono_obrigatorio_e_texto_vazio():
    memoria = MemoriaComDono()
    with pytest.raises(ValueError):
        memoria.registrar("", "texto")
    with pytest.raises(ValueError):
        memoria.registrar("a", "   ")
    with pytest.raises(ValueError):
        memoria.buscar("")


def test_expiracao_e_apagamento_com_prova():
    memoria = MemoriaComDono()
    registro = memoria.registrar("a", "temporário", ttl_segundos=60, agora=1000)
    assert memoria.buscar("a", agora=1030)
    assert memoria.buscar("a", agora=2000) == []
    outro = memoria.registrar("a", "apagar depois", agora=2000)
    prova = memoria.apagar("a", outro["id"])
    assert prova["apagado"] is True
    assert memoria.apagar("b", outro["id"])["apagado"] is False
    assert registro["expira_em"] == 1060


def test_token_hash_e_autenticacao():
    memoria = MemoriaComDono()
    memoria.registrar_token("a", "token-secreto-longo-123")
    assert memoria.autenticar("a", "token-secreto-longo-123") is True
    assert memoria.autenticar("a", "errado") is False
    assert memoria.autenticar("b", "token-secreto-longo-123") is False
    assert memoria.dono_do_token("token-secreto-longo-123") == "a"
    assert memoria.dono_do_token("") is None
    with pytest.raises(ValueError):
        memoria.registrar_token("a", "curto")


def test_teto_metricas_e_auditoria_sem_texto():
    memoria = MemoriaComDono(teto_por_dono=2)
    memoria.registrar("a", "um", agora=1000)
    memoria.registrar("a", "dois", agora=1000)
    with pytest.raises(ValueError):
        memoria.registrar("a", "três", agora=1000)
    assert memoria.metricas("a", agora=1001)["registros"] == 2
    auditoria = memoria.auditoria()
    assert auditoria and "um" not in str(auditoria)
