# Handoff — plano 0027-add-norm-onboarding

Este arquivo leva o plano a uma sessão nova e conduz o code das unidades, cada uma na sua sessão,
pela fila. É projeção: o derive o regera, e edição à mão se perde.

## Como executar cada unidade

`/decode-and-code:code <unidade>`, cada uma na sua sessão. Uma unidade só começa depois de o usuário
aprovar a entrega das unidades que ela cita em `## Depende de` (P7); as que não dependem uma da
outra podem rodar em paralelo. Depois da última, o teste do plano inteiro (P8) e a aprovação final.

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

Gerado em 2026-12-02, sobre o commit `19b828e`. Se divergir do que você medir, vale a medição.

| Unidade | Situação |
|---|---|
| 0027-01 | por fazer |
| 0027-02 | por fazer |
| 0027-03 | por fazer |
| 0027-04 | por fazer |
| 0027-05 | por fazer |

## A fila

1. `0027-01` interview-engine: base de tudo. Não muda skill alguma, e não depende de outra unidade.
2. `0027-02` principles-onboarding: depende da `01`. Fecha a fase 1.
3. `0027-03` universal-catalog: depende da `01` e da `02`. Fecha a fase 2.
4. `0027-04` code-check: depende da `02` e da `03`. Fecha a fase 3.
5. `0027-05` rethink-catalog: depende da `01`, da `02`, da `03` e da `04`. Fecha a fase 4.

Uma por vez: as cinco mexem em `dc.py`, em `interview.py` ou na skill `setup`, e nenhuma roda em paralelo.

## Pendências do usuário

- Aprovar cada entrega antes da unidade seguinte (P7). Da `02` em diante, a aprovação pede percorrer a
  conversa num projeto descartável, com o pacote local por `--plugin-dir`.
- O teste do plano inteiro (P8) pede dois setups e dois rethinks com as respostas do usuário, um deles
  numa cópia descartável do Brand Boost.
- Quando este handoff foi gravado, o plano, o estudo e o huddle não tinham commit. Entram em `dev` por PR.

## Onde eu começaria, e por quê

Começar pela `0027-01`, que é toda conferida por teste. Na `0027-02`, ler com atenção o `SKILL.md` e o
codex: a conversa não tem oráculo automático, e o teste só confere a ordem e as citações.

> Sugestão registrada, não decisão. Quem escolhe a ordem é o usuário.

## O plano

`docs/plan/0027-add-norm-onboarding/0027-add-norm-onboarding.md`
