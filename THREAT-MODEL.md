# Modelo de ameaças: Memória com Dono MCP

## Ativos

Confiança de quem decide com a resposta, integridade da regra e das fontes, e qualquer dado que o produto processa.

## Ameaças e controles

| Ameaça | Controle |
|---|---|
| Resposta inventada fora do recorte | Fora do recorte responde conferir, com teste de tabela de decisão |
| Regra vencida como atual | Frescor com validade até 31/03/2027, teste e workflow reprovam vencido |
| Entrada hostil | Validação tipada, limites de tamanho, erro legível, fuzz |
| SSRF por webhook ou URL | URL interna recusada e nenhum disparo neste processo |
| Vazamento entre usuários | Isolamento por dono ou tenant provado em teste, quando aplicável |
| Segredo em código | Gitleaks, secret scanning com push protection, token só como hash |
| Supply chain | Lock de dependências com hashes, Dependabot, pip-audit, Trivy, Semgrep, CodeQL, SBOM |
| Cópia indevida | Canário A49 abaixo |

## Canário

- **Canary token (A49) plantado em 31/12/2026:** https://ocecmehudv422k2s03sloncr3.canarytokens.com/ - tripwire de detecção. Não acesse: o acesso dispara alerta ao mantenedor, por desenho.

## Catalogo A57 a A64 e matriz A65 (correcao 31/12/2026)

Matriz viva deste produto (servidor MCP de memoria fechado por padrao), sem declarar cobertura absoluta:
gap conhecido entra nomeado e vira item rastreado.

| Item | Aplicacao neste repo | Evidencia |
|---|---|---|
| A57 catalogo de ameacas | ameaca central: servidor de memoria MCP sem dono por registro vazou entre usuarios, no padrao das 19 CVEs do mcp-memory-service | THREAT-MODEL.md e testes adversarios da suite |
| A58 ASVS por risco | entrada externa validada e saneada antes do nucleo `src/memoria_com_dono_mcp/core/memoria.py` | validadores e testes de entrada invalida |
| A59 LLM/agente/MCP | conteudo de terceiro e tratado como dado, nunca como instrucao executavel | nucleo deterministico, sem execucao do material analisado |
| A60 KEV e inventario | dependencias auditadas no CI e alertas lidos a cada auditoria recorrente | workflows de dependencia e SBOM |
| A61 SLSA e proveniencia | release com SBOM e atestacao quando ha artefato publicado | workflow de release |
| A62 superficies | superficie real e servidor MCP de memoria fechado por padrao; o que nao existe entra como nao aplicavel nomeado | docs/ESPECIALISTAS.md |
| A63 humano | nenhum segredo em codigo, canario A49 plantado sem acesso a URL | trava de canario no CI |
| A64 resposta exercitada | runbook com subida, saude, diagnostico, rollback e escalacao deste servico | docs/RUNBOOK.md |

Matriz de testes A65 (camadas de teste): unidade do nucleo, integracao da
interface `demo/index.html`, estados carregando, vazio e erro, dados extremos,
acessibilidade com axe, regressao visual em tres larguras, console
silencioso, cobertura com threshold, mutacao dirigida, fuzz da entrada,
performance com orcamento, seguranca (SAST, segredos, dependencias) e
frescor da fonte com validade que falha ao vencer. Comando local da suite:
`python3 -m pytest tests -q`. Camada sem superficie neste tipo de produto fica nomeada
como nao aplicavel pela ausencia da superficie, nunca por improbabilidade.
