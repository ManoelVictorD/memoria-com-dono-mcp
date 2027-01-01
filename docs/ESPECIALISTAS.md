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

## Vereditos ESP-01 a ESP-21 (correcao 31/12/2026)

Referencia, decisao e evidencia por disciplina, amarrados a arvore publicada e ao CI do HEAD. N/A somente por superficie inexistente nomeada.

| Especialista | Disciplina | Veredito | Evidencia ou motivo |
|---|---|---|---|
| ESP-01 | Produto e requisitos | PASSA | dor e recorte declarados: servidor de memoria MCP sem dono por registro vazou entre usuarios, no padrao das 19 CVEs do mcp-memory-service |
| ESP-02 | Arquitetura de software | PASSA | nucleo puro em `src/memoria_com_dono_mcp/core/memoria.py`, interface fina em `demo/index.html`, contrato unico |
| ESP-03 | UX, UI e design system | PASSA | identidade de caixas de correio com dono nomeado, papel quente e violeta de arquivo, tokens versionados, docs/DESIGN.md |
| ESP-04 | Front-end | PASSA | renderizacao sem innerHTML de dado externo, CSP fechada, foco visivel e alvos de 44 px |
| ESP-05 | Back-end e API | PASSA | validacao e recusa no nucleo `src/memoria_com_dono_mcp/core/memoria.py`, erro legivel sem vazar detalhe interno |
| ESP-06 | Dados e BI | PASSA | fonte com data e validade, numero nao publicado nunca vira zero inventado, frescor que falha ao vencer |
| ESP-07 | Mobile e PWA | PASSA | responsivo de 320 a 1920 px, manifesto e capturas de celular no gate visual |
| ESP-08 | Desktop | N/A | sem aplicativo desktop empacotado: superficie inexistente, servidor local e demonstracao web cobrem o uso |
| ESP-09 | IoT e embarcados | N/A | sem firmware nem hardware: superficie inexistente |
| ESP-10 | Cloud, DevOps e SRE | PASSA | workflows por SHA com actions.lock, Pages, uptime, SLO numerico e rollback com drill |
| ESP-11 | Seguranca ofensiva | PASSA | fuzz da entrada, canario A49 plantado sem acesso, material de terceiro nunca executado |
| ESP-12 | Seguranca defensiva e AppSec | PASSA | THREAT-MODEL.md, CodeQL, segredos, dependencias e ZAP baseline no CI |
| ESP-13 | Privacidade, LGPD e governanca de IA Aplicada | PASSA | sem coleta alem do necessario, PRIVACY.md, dado do usuario nao sai sem acao dele |
| ESP-14 | QA e testes | PASSA | unidade, integracao, estados, cobertura com threshold, mutacao, fuzz e regressao visual |
| ESP-15 | Performance | PASSA | orcamento de peso medido em script proprio, abaixo do teto declarado |
| ESP-16 | Acessibilidade | PASSA | axe sem critical nem serious, contraste AA, forced-colors, movimento reduzido e skip link |
| ESP-17 | Codigo limpo e higiene | PASSA | lint e typecheck no CI, sem travessao visivel e sem TODO orfao |
| ESP-18 | Documentacao e DX | PASSA | README com exemplo, SECURITY.md, CHANGELOG.md, CONTRIBUTING.md e runbook de operacao |
| ESP-19 | Release e supply chain | PASSA | SBOM CycloneDX, actions por SHA, atestacao e Dependabot por ecossistema presente |
| ESP-20 | Observabilidade e incidente | PASSA | uptime do Pages, security.txt, issue de alerta, rollback e escalacao no runbook |
| ESP-21 | Dados, ML e IA Aplicada | PASSA | regras deterministicas sobre a fonte declarada, sem modelo opaco decidindo sozinho |
