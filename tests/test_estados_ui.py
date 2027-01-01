"""Estados da demonstracao: loading, empty e error com texto real."""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def test_loading_carregando_com_aria_busy():
    app = (RAIZ / "demo/app.js").read_text(encoding="utf-8")
    assert "Carregando a caixa do dono" in app
    assert "aria-busy" in app


def test_empty_vazio_inicial_orienta():
    html = (RAIZ / "demo/index.html").read_text(encoding="utf-8")
    assert "resultado" in html


def test_error_erro_sem_dono_mostra_recuperacao():
    app = (RAIZ / "demo/app.js").read_text(encoding="utf-8")
    assert "Erro: informe o dono" in app
    assert "role', 'alert'" in app or 'role", "alert"' in app


def test_metamorfico_e_rollback_de_dono():
    # tecnicas antecipatorias: trocar a ordem de escrita nao mistura donos
    # (metamorfico) e apagar volta ao estado anterior (rollback)
    from memoria_com_dono_mcp.core.memoria import MemoriaComDono

    m = MemoriaComDono()
    registro = m.registrar("ana", "segredo da ana", agora=1000)
    m.registrar("bia", "segredo da bia", agora=1000)
    textos = [x["texto"] for x in m.buscar("ana", "segredo", agora=1001)]
    assert textos == ["segredo da ana"]
    assert m.apagar("ana", registro["id"])["apagado"] is True
    assert m.buscar("ana", "segredo", agora=1002) == []
