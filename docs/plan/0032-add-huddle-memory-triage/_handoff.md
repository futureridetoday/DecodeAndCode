# Handoff — plano 0032-add-huddle-memory-triage

Este arquivo leva o plano a uma sessão nova e conduz o code das unidades, cada uma na sua sessão,
pela fila. É projeção: o derive o regera, e edição à mão se perde.

## Como executar cada unidade

`/decode-and-code:code <unidade>`, cada uma na sua sessão. Uma unidade só começa depois de o usuário
aprovar a entrega das unidades que ela cita em `## Depende de` (P7); as que não dependem uma da
outra podem rodar em paralelo. A aprovação da entrega única é a aprovação final.

## O que a sessão de cada unidade lê

A unidade e estas seções do codex, pelo título — `dc.py codex` as imprime:

- *Code*
- *Unidade*
- *Entrega*
- *Critério de aceite*
- *Teste*
- *Lacuna*
- *Cold-start*
- *Huddle*
- *Guardrail*
- *Recurso do projeto*

## Situação, derivada do teste

Gerado em 2026-12-18, sobre o commit `d40c402`. Se divergir do que você medir, vale a medição.

| Unidade | Situação |
|---|---|
| 0032-01 | por fazer |

## A fila

1. `0032-01` — huddle-memory-triage. Sem dependência; é a única unidade do plano. O 0031 (`D-09`) já está no `dev`.

## Pendências do usuário

- A `L-01` (README e guia de comandos dentro da unidade) e o ajuste do `test_huddle_esqueleto.py` entram com a aprovação das unidades; se o usuário recusar a `L-01`, sai o critério 13 nesses dois arquivos.
- O caminho 2 mexe fora do repositório (`~/.claude/projects/…/memory/`): no teste manual da entrega, qualquer edição ou remoção de memória pede o sim do usuário na hora.

## Onde eu começaria, e por quê

Começar pelo teste (tarefa 1) e pelo script (tarefas 2 a 4), que fecham o contrato do `--destino`; só depois o codex (tarefa 5), porque as skills e a skill `huddle` (tarefas 6 e 7) apontam para o texto dele, e o lint de repetição confere as duas pontas juntas.

> Sugestão registrada, não decisão. Quem escolhe a ordem é o usuário.

## O plano

`docs/plan/0032-add-huddle-memory-triage/0032-add-huddle-memory-triage.md`
