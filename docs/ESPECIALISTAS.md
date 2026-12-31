# Especialistas: Memória com Dono MCP

Segurança de aplicação, privacidade, dados e frescor, performance, acessibilidade da demonstração e operação, com evidência executável em testes, scripts e CI.

## Arsenal aplicado (referência, decisão, evidência)

Ordem de Manoel em 31/12/2026: arsenal é para aplicar, não para colecionar.
Referências de ~/workspace/referencias-github-arsenal.md e da fila A108 da
varredura de 31/12/2026, com a decisão que cada uma sustentou neste produto.

- **modelcontextprotocol/typescript-sdk (arsenal, MCP)**
  - Decisão: Superfície MCP oficial: initialize, ping, tools/list e tools/call em JSON-RPC 2.0.
  - Evidência: src/memoria_com_dono_mcp/app.py e tests/test_mcp.py.
- **ChromeDevTools/chrome-devtools-mcp (arsenal, MCP)**
  - Decisão: Ferramenta com contrato claro e erro legível para o agente depurar.
  - Evidência: tools/list com inputSchema por ferramenta em app.py.
- **Infisical/infisical (arsenal, segredos de agente)**
  - Decisão: Token por usuário guardado só como hash SHA-256, nunca em claro.
  - Evidência: core/memoria.py com registrar_token e dono_do_token; tests/test_memoria.py.
