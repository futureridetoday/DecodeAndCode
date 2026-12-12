---
plan_id: "0031"
status: approved
plan_type: fix
format_version: 2
plan_size: pequeno
approved_by: "Bortoli Rafael"
approved_at: "2026-12-08"
test: .claude/skills/decode-and-code/scripts/tests/test_rule_pequeno.py
state: spec
verified_at: ""
---

# O plano pequeno do tipo rule fecha pela aprovação da entrega

> Nasce de um handoff de um projeto consumidor na 3.1.1. Lá, um plano `rule` pequeno levado ao
> `/decode-and-code:code` parou no `verificar`, e seis planos `rule` anteriores ficaram em
> `status: done` com `state: spec`. Em 2026-12-08, o humano escolheu corrigir por plano `fix`, pela
> opção A do handoff: os scripts cumprem o que o codex já diz, sem mudar o codex nem o `review-plan`.

## Objetivo

Um plano pequeno `plan_type: rule`, levado ao code como o P4 recomenda, sai do code sem teste e
chega a `status: done` com `state: verified`. O `verified_at` vem da aprovação da entrega (P7),
que é o aceite do tipo (codex, *Tipo*).

## Defeito

O codex define o aceite do `rule` como "a aprovação do usuário" (`codex/rules.md:40`). O
`review-plan` declara `test` vazio no `rule` (`review-plan/SKILL.md:69-71`) e recomenda o code
(`:83-84`). O `lint_plano` aceita esse vazio (`lint_plano.py:108-110`), e o `entrada-code` passa.
Daí em diante, o caminho não cumpre o codex:

- O `verificar` isenta do teste só a `unit_type: rule` e ignora o `plan_type` do plano pequeno
  (`verificacao.py:84-89`). Com `test` vazio, levanta "não declara 'test'". Com `test: ""`, lê as
  aspas como caminho e responde "teste declarado não existe no disco" (`verificacao.py:98`).
- A skill `code` manda rodar o `verificar` como gate de saída em todo caso
  (`code/SKILL.md:80-81`). O executor para ali.
- O `aprovar-entrega` já isenta o `rule` do `verified` (`entrega.py:122-125`) e grava
  `status: done`, mas deixa `state: spec` e `verified_at: ""` (`entrega.py:126`). O plano fecha
  incoerente, e nenhum passo posterior o projeta.

**Como reproduzir**, num projeto em `tempfile` com o pacote fora dele e
`docs/plan/0001-rule-case.md` (`plan_type: rule`, `plan_size: pequeno`, `format_version: 2`,
`test: ""`, `state: spec`, tarefas marcadas):

1. `dc.py entrada-code <plano>` → código 0, `ok`.
2. `dc.py verificar <plano>` → código 1, `teste declarado não existe no disco — <raiz>/""`.
   Com `test:` sem valor → código 2, `unidade não declara 'test'`.
3. `dc.py aprovar-entrega <plano>` → `status: done`, `state: spec`, `verified_at: ""`.

Reproduzido assim em 2026-12-08. `chore` e `spike` ficam de fora: a revisão já exige `test`
preenchido para eles (`lint_plano.py:108-110`), e o caminho é coerente.

## Correção

- **`verificacao.py`:** um plano pequeno com `plan_type` em `lib.TIPOS_DE_APROVACAO` desvia antes
  da leitura de `test`, como a unidade `rule`. Não roda teste: é `verified` se o plano está em
  `status: done`, mantendo o `verified_at` gravado; senão é `spec`, e o motivo diz que o aceite é a
  aprovação da entrega. A leitura de `test` passa a tirar as aspas, como o `lint_plano` já faz.
- **`entrega.py`, `aprovar`:** no plano pequeno do tipo `rule`, a aprovação grava, além de
  `status: done`, `state: verified` e `verified_at` com a data da aprovação. A docstring do módulo
  registra isso.
- **`code/SKILL.md:80`:** o gate de saída diz que, no `rule`, o `verificar` não se roda antes da
  aprovação: a entrega vai ao usuário, e o `aprovar` fecha o plano. A regra continua no codex, e a
  skill só aponta para *Tipo*.

## Como verificar

Em `.claude/skills/decode-and-code/scripts/tests/test_rule_pequeno.py`, sobre um plano pequeno
`rule` em `tempfile`, com `lib.repo_root` e `lib.plan_root` trocados como em `test_entrega.py`:

- o `verificar` com `test: ""` e com `test` vazio não levanta e devolve `spec`, com um motivo que
  cita a aprovação, não um caminho;
- o `aprovar` grava `status: done`, `state: verified` e `verified_at` igual à data passada;
- o `verificar` depois da aprovação devolve `verified` e não muda o `verified_at`;
- um plano pequeno `fix` com `test: ""` continua `spec`, e o motivo é o teste ausente.

Os três primeiros rodam vermelhos antes do ajuste, e a saída vai para o relatório. Depois do
ajuste, os quatro rodam verdes. `test_entrega.py` e `test_verificacao.py` continuam verdes, e
`scripts/test-python.sh` roda inteiro e verde, com o lint das skills.

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `scripts` | guideline | na mudança em `verificacao.py` e `entrega.py` |
| `scripts/test-python.sh` | runner | no teste da entrega |

## Tarefas

- [ ] Escrever os quatro testes de *Como verificar* e rodá-los, guardando a saída vermelha para o
  relatório. Ajustar `verificacao.py`, `entrega.py` e a linha 80 de `.claude/skills/code/SKILL.md`.
  Rodar os testes e `scripts/test-python.sh` verdes.
