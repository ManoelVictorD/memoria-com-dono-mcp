"""CLI e transporte stdio do servidor MCP de memória com dono."""

from __future__ import annotations

import argparse
import json
import sys

from .app import memoria_de_ambiente, servir, tratar_jsonrpc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="memoria-com-dono-mcp")
    parser.add_argument("--transporte", choices=["http", "stdio"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--porta", type=int, default=4175)
    args = parser.parse_args(argv)
    if args.transporte == "http":
        servir(args.host, args.porta)
        return 0
    memoria = memoria_de_ambiente()
    # stdio local: o dono vem do ambiente, nunca do pedido.
    import os

    dono = os.environ.get("MEMORIA_DONO") or None
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        try:
            pedido = json.loads(linha)
        except ValueError:
            pedido = {}
        print(json.dumps(tratar_jsonrpc(memoria, dono, pedido), ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
