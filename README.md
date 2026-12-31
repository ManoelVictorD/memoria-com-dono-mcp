# Memória com Dono MCP

Servidor MCP de memória fechado por padrão: dono obrigatório por registro, token por usuário com hash, expiração e apagamento comprovados, busca que nunca cruza dono e testes que provam o isolamento. Caso fonte: mcp-memory-service acumulou 19 CVEs divulgadas em 22/12/2026, oito críticas.

**Demonstração:** https://manoelvictord.github.io/memoria-com-dono-mcp/

![Demonstração do Memória com Dono MCP](demo/screenshots/ficha-desktop.jpg)

## A dor

Memória sem dono, sem autenticação e sem expiração mistura contexto, vaza dado pessoal e vira superfície de ataque, como mostram as 19 CVEs de 22/12/2026.

O mcp-memory-service acumulou 19 CVEs divulgadas em 22/12/2026, oito delas críticas, no catálogo de CVEs de software de IA e servidores MCP atualizado em 22/12/2026 (análise de mercado de 23/12/2026).

## Usar o servidor MCP

```bash
pip install -e .
MEMORIA_TOKENS="cliente-a:token-longo-do-cliente-a,cliente-b:token-longo-do-cliente-b" \
  memória-com-dono-mcp --transporte http --host 127.0.0.1 --porta 4175
curl -X POST http://127.0.0.1:4175/mcp \
  -H "Authorization: Bearer token-longo-do-cliente-a" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

Transporte stdio local com `MEMORIA_DONO` no ambiente. Ferramentas: `memória_registrar`, `memória_buscar`, `memória_apagar`, `memória_metricas`, `explicar_caso`. Sem token válido, `tools/call` é recusado.


## Fontes e validade

Recorte conferido em 31/12/2026, válido até 31/03/2027, com teste de frescor que reprova vencido. Fora do recorte, a resposta é conferir, nunca inventar. Ferramenta educativa, sem vínculo com órgão público ou empresa citada.

## Desenvolvimento

```bash
pip install -r requirements-dev.txt && pip install -e .
ruff check . && ruff format --check src tests scripts fuzz
mypy src
coverage run -m pytest -q && coverage report
python scripts/mutation_check.py
python fuzz/fuzz_target.py
python scripts/perf_budget.py
python scripts/frescor_check.py
python scripts/contrato_dados.py
```

## Segurança

- Entrada validada, erro legível, nenhum segredo em código ou log.
- **Canary token (A49) plantado em 31/12/2026:** https://ocecmehudv422k2s03sloncr3.canarytokens.com/ - tripwire de detecção de cópia indevida. Não acesse: o acesso dispara alerta ao mantenedor, por desenho.

## Licença

MIT. Veja `LICENSE`.
