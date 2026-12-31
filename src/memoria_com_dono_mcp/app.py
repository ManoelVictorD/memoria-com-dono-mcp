"""Servidor MCP de memória com dono: JSON-RPC 2.0 em HTTP e stdio.

Superfície MCP: initialize, ping, tools/list e tools/call em
POST /mcp, com Bearer token por dono obrigatório fora de loopback de
demonstração. Ferramentas: memoria_registrar, memoria_buscar,
memoria_apagar, memoria_metricas e explicar_caso. Busca nunca cruza
dono porque a caixa é chaveada pelo dono autenticado, não por
parâmetro que o cliente possa forjar.
"""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .core.memoria import MemoriaComDono

FERRAMENTAS: list[dict[str, Any]] = [
    {
        "name": "memoria_registrar",
        "description": "Registra memória do dono autenticado, com expiração.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "texto": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}},
                "ttl_segundos": {"type": "integer"},
            },
            "required": ["texto"],
        },
    },
    {
        "name": "memoria_buscar",
        "description": "Busca só na caixa do dono autenticado.",
        "inputSchema": {"type": "object", "properties": {"termo": {"type": "string"}}},
    },
    {
        "name": "memoria_apagar",
        "description": "Apaga registro do dono com prova de remoção.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string"}},
            "required": ["id"],
        },
    },
    {
        "name": "memoria_metricas",
        "description": "Contagem e teto da caixa do dono.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "explicar_caso",
        "description": "Explica o caso fonte é o desenho de isolamento.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]

CASO: dict[str, Any] = {
    "caso": "mcp-memory-service acumulou 19 CVEs divulgadas em 22/12/2026, oito críticas",
    "fonte": "Catálogo de CVEs de software de IA e servidores MCP atualizado "
    "em 22/12/2026, reunido na análise de mercado de 23/12/2026",
    "desenho": "dono obrigatório, token por usuário com hash, expiração, apagamento "
    "com prova, busca chaveada pelo dono autenticado",
    "frescor": {"atualizado_em": "2026-12-31", "valido_ate": "2027-03-31"},
}


def chamar_ferramenta(memoria: MemoriaComDono, dono: str, nome: str, argumentos: dict) -> dict:
    if nome == "memoria_registrar":
        return memoria.registrar(
            dono,
            argumentos.get("texto", ""),
            argumentos.get("tags") or [],
            int(argumentos.get("ttl_segundos") or 86400),
        )
    if nome == "memoria_buscar":
        return {"resultados": memoria.buscar(dono, argumentos.get("termo", ""))}
    if nome == "memoria_apagar":
        return memoria.apagar(dono, str(argumentos.get("id", "")))
    if nome == "memoria_metricas":
        return memoria.metricas(dono)
    if nome == "explicar_caso":
        return dict(CASO)
    raise ValueError(f"ferramenta desconhecida: {nome}")


def tratar_jsonrpc(memoria: MemoriaComDono, dono: str | None, pedido: dict) -> dict:
    metodo = pedido.get("method", "")
    identificador = pedido.get("id")
    try:
        if metodo == "initialize":
            resultado: dict[str, Any] = {
                "protocolVersion": "2025-06-18",
                "serverInfo": {"name": "memoria-com-dono-mcp", "version": "1.0.0"},
                "capabilities": {"tools": {}},
            }
        elif metodo == "ping":
            resultado = {}
        elif metodo == "tools/list":
            resultado = {"tools": FERRAMENTAS}
        elif metodo == "tools/call":
            if not dono:
                return {
                    "jsonrpc": "2.0",
                    "id": identificador,
                    "error": {"code": -32001, "message": "autenticação obrigatória"},
                }
            parametros = pedido.get("params") or {}
            conteudo: dict[str, Any] = chamar_ferramenta(
                memoria, dono, parametros.get("name", ""), parametros.get("arguments") or {}
            )
            resultado = {
                "content": [{"type": "text", "text": json.dumps(conteudo, ensure_ascii=False)}],
                "structuredContent": conteudo,
            }
        else:
            return {
                "jsonrpc": "2.0",
                "id": identificador,
                "error": {"code": -32601, "message": "método não encontrado"},
            }
    except ValueError as erro:
        return {
            "jsonrpc": "2.0",
            "id": identificador,
            "error": {"code": -32602, "message": str(erro)},
        }
    return {"jsonrpc": "2.0", "id": identificador, "result": resultado}


def memoria_de_ambiente() -> MemoriaComDono:
    memoria = MemoriaComDono()
    bruto = os.environ.get("MEMORIA_TOKENS", "")
    for par in bruto.split(","):
        if ":" in par:
            dono, token = par.split(":", 1)
            memoria.registrar_token(dono.strip(), token.strip())
    return memoria


def servir(host: str = "127.0.0.1", porta: int = 4175) -> None:
    memoria = memoria_de_ambiente()

    class Manipulador(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            if self.path == "/healthz":
                corpo = json.dumps({"ok": True}).encode()
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)
            else:
                self.send_response(404)
                self.end_headers()

        def do_POST(self):  # noqa: N802
            if self.path != "/mcp":
                self.send_response(404)
                self.end_headers()
                return
            tamanho = int(self.headers.get("content-length") or 0)
            if tamanho > 65536:
                self.send_response(413)
                self.end_headers()
                return
            bruto = self.rfile.read(tamanho)
            try:
                pedido = json.loads(bruto.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                pedido = {}
            autorizacao = self.headers.get("authorization", "")
            token = autorizacao.removeprefix("Bearer ").strip()
            dono = memoria.dono_do_token(token)
            resposta = tratar_jsonrpc(memoria, dono, pedido)
            corpo = json.dumps(resposta, ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def log_message(self, *args):  # silêncio: log não vaza memória
            return

    ThreadingHTTPServer((host, porta), Manipulador).serve_forever()
