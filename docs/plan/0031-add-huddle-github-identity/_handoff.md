# Handoff — plano 0031-add-huddle-github-identity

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

Gerado em 2026-12-17, sobre o commit `37f2ed5`. Se divergir do que você medir, vale a medição.

| Unidade | Situação |
|---|---|
| 0031-01 | por fazer |

## A fila

1. `0031-01` — huddle-github-identity. Sem dependência; é a única unidade do plano.

## Pendências do usuário

- A migração do `bortoli.md` para `rafaelbortoli.md` foi decidida pelo usuário (`bortolirafael`) para os dois arquivos; o outro usuário do Mac (`rafaelbortoli`) confirma o próprio login na primeira sessão dele depois da entrega.
- O `gh` deste usuário do Mac está autenticado como `bortolirafael`: o teste manual do critério 1 sai daqui; o do outro usuário depende de ele abrir uma sessão.

## Onde eu começaria, e por quê

Começar pelo teste (tarefa 1) e seguir a ordem das tarefas: a migração deste repositório (tarefa 5) vem antes do hook (tarefa 6), senão o próprio hook recusa acertar o `owner` à mão.

> Sugestão registrada, não decisão. Quem escolhe a ordem é o usuário.

## O plano

`docs/plan/0031-add-huddle-github-identity/0031-add-huddle-github-identity.md`
