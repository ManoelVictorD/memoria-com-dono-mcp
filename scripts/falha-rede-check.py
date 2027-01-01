#!/usr/bin/env python3
"""Injecao de falha de rede (fault injection / chaos) local e deterministica.

Sobe um servidor HTTP local que simula latencia (timeout) e corte de
conexao, e prova que o cliente com timeout curto degrada com erro legivel
em vez de travar. Sem rede externa: tudo em 127.0.0.1, porta efemera.
Uso: python3 scripts/falha-rede-check.py
"""

import http.client
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class ServidorHostil(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/lento":
            time.sleep(3)  # simula latencia maior que o timeout do cliente
        try:
            corpo = b"ok"
            self.send_response(200)
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass


def buscar(porta, caminho, timeout):
    conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=timeout)
    try:
        conexao.request("GET", caminho)
        resposta = conexao.getresponse()
        return resposta.status, resposta.read()
    finally:
        conexao.close()


def main():
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), ServidorHostil)
    porta = servidor.server_address[1]
    fio = threading.Thread(target=servidor.serve_forever, daemon=True)
    fio.start()
    try:
        # caminho saudavel responde
        status, corpo = buscar(porta, "/ok", timeout=2)
        if status != 200 or corpo != b"ok":
            raise SystemExit(f"resposta inesperada: {status} {corpo!r}")
        # injecao de latencia: cliente desiste no timeout, sem travar a tela
        inicio = time.monotonic()
        try:
            buscar(porta, "/lento", timeout=0.5)
            raise AssertionError("timeout nao disparou na injecao de latencia")
        except (TimeoutError, socket.timeout, OSError):
            pass
        if time.monotonic() - inicio >= 2.5:
            raise SystemExit("cliente travou alem do timeout")
        # corte: porta fechada vira erro de conexao legivel, nao excecao crua
        try:
            buscar(1, "/ok", timeout=0.5)
            raise AssertionError("conexao recusada nao disparou")
        except OSError:
            pass
    finally:
        servidor.shutdown()
    print("falha-rede ok: latencia injetada respeita timeout e corte vira erro legivel")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
