# Runbook do servidor MCP de memoria com dono

## Subida do servidor
O servidor sobe local pelo comando documentado no README, fechado por
padrao: sem dono declarado e sem token do usuario, nenhuma memoria e lida
nem gravada. A demonstracao publica sobe pelo Pages a partir de `demo/`.
Antes de publicar, `python3 -m pytest tests -q` precisa provar isolamento
entre donos, expiracao e apagamento.

## Saude
Uptime da demonstracao e do security.txt, mais a suite de isolamento no CI.
Sinal grave: busca de um dono retornando registro de outro, token aceito
sem hash conferido ou memoria expirada ainda legivel. Qualquer um desses e
incidente de privacidade, nao bug comum.

## Diagnostico
Reproduza com dois donos sinteticos em teste, nunca com memoria real de
usuario. Confira a ordem: dono obrigatorio na escrita, token por usuario com
hash, filtro por dono antes da busca, expiracao aplicada na leitura e
apagamento comprovado com registro do ato sem guardar o conteudo apagado.

## Rollback
Rollback do servidor e voltar a versao anterior do pacote mantendo o formato
de armazenamento legivel; se a versao nova gravou registro sem dono, o
rollback quarentena esses registros em vez de expo-los a busca. A pagina de
demonstracao volta pelo Pages com o mesmo aviso.

## Escalacao e contatos
Mantenedor: Manoel Victor Duarte. Suspeita de cruzamento entre donos escala
no mesmo dia, congela release nova e pede rotacao de tokens dos usuarios
afetados antes de qualquer correcao cosmetica.
