"""Console-check real da demo: console silencioso e estados exercidos.

Sobe a demo local, escuta console e pageerror no navegador e exercita
os estados reais do produto na demo, além do exemplo inicial. Qualquer erro de console
ou estado quebrado reprova com saida 1.
"""

from __future__ import annotations

import functools
import http.server
import os
import threading
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def main() -> int:
    from playwright.sync_api import sync_playwright

    manipulador = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(RAIZ / "demo")
    )
    servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), manipulador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{servidor.server_port}/index.html"
    problemas: list[str] = []
    with sync_playwright() as playwright:
        executavel = os.environ.get("QA_CHROMIUM_PATH")
        navegador = playwright.chromium.launch(executable_path=executavel or None)
        pagina = navegador.new_page(viewport={"width": 390, "height": 844})
        erros: list[str] = []
        pagina.on("console", lambda msg: erros.append(msg.text) if msg.type == "error" else None)
        pagina.on("pageerror", lambda exc: erros.append(str(exc)))
        pagina.goto(url)
        pagina.wait_for_timeout(300)

        # registro do primeiro dono
        pagina.click("button[type=submit]")
        pagina.wait_for_timeout(200)
        resultado = pagina.text_content("#resultado") or ""
        if "Caixa de cliente-a: 1 registro(s)" not in resultado:
            problemas.append(f"primeiro registro nao apareceu: {resultado[:160]}")

        # isolamento: outro dono nao enxerga a caixa do primeiro
        pagina.fill("#dono", "cliente-b")
        pagina.fill("#texto", "Segredo do cliente B")
        pagina.click("button[type=submit]")
        pagina.wait_for_timeout(200)
        resultado = pagina.text_content("#resultado") or ""
        if "Caixa de cliente-b: 1 registro(s)" not in resultado:
            problemas.append(f"caixa do segundo dono errada: {resultado[:160]}")
        if "Prefere relatório às sextas" in resultado:
            problemas.append("isolamento quebrou: cliente-b viu registro do cliente-a")

        # volta ao primeiro dono: caixa dele segue com o registro dele
        pagina.fill("#dono", "cliente-a")
        pagina.fill("#texto", "Segundo registro do A")
        pagina.click("button[type=submit]")
        pagina.wait_for_timeout(200)
        resultado = pagina.text_content("#resultado") or ""
        if "Caixa de cliente-a: 2 registro(s)" not in resultado:
            problemas.append(f"caixa do cliente-a nao acumulou: {resultado[:160]}")
        if "Segredo do cliente B" in resultado:
            problemas.append("isolamento quebrou: cliente-a viu registro do cliente-b")

        if erros:
            problemas.append(f"console com erros: {erros}")
        navegador.close()
        servidor.shutdown()
    if problemas:
        print("CONSOLE-CHECK REPROVADO:")
        for problema in problemas:
            print(" -", problema)
        return 1
    print("console-check OK: console silencioso e estados do produto exercidos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
