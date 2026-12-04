---
unit_id: 0027-05
unit_type: dev
state: verified
test: .claude/skills/decode-and-code/scripts/tests/test_rethink_catalog.py
verified_at: 2026-12-04
approved_by: Bortoli Rafael
approved_at: 2026-12-04
---

# 0027-05 — rethink-catalog

## História

Fase 4:

- **H6.** Como pessoa cujo projeto mudou, quero ver só os itens que dependiam da resposta que mudou, e
  as regras novas do catálogo, para rever pouco.
- **H7.** Como pessoa que concluiu o setup antes deste plano, quero responder à entrevista pelo rethink,
  para chegar à norma sem refazer o setup.

## Critério de aceite

1. Ao trocar uma resposta, `interview-answer` lista os itens que a têm como premissa em `## Premissas`,
   com o resultado de cada um em `## Decisões`. Resposta igual à anterior não lista nada.
2. O item que dependia de uma resposta apagada em consequência da troca também entra na lista.
3. `interview-rules --new` lista as regras cuja condição vale e que não estão em `setup-decididas`, com
   `desde`. A regra já rejeitada não aparece.
4. Com um catálogo de teste em que uma regra tem `desde: 2`, e um `setup.md` que viu a versão 1, o
   `--new` a mostra.
5. Num `setup.md` concluído e sem `## Respostas`, `interview-next` começa pelo objetivo, `interview-answer`
   grava, e `setup-lint` aprova antes e depois (`R-11`). `completed_at` não muda.
6. O `SKILL.md` do `rethink` oferece a entrevista no passo dos itens novos quando o `setup.md` não tem
   respostas, roda `--new` quando tem, e roda `catalog-seen` ao concluir. A norma que sai da entrevista
   só se grava depois do `interview-review`.

A suíte inteira continua verde. Na aprovação da entrega, a pessoa troca o estágio num projeto
descartável com setup feito, e o rethink mostra só os itens que dependiam dele.

## Tarefas

- Escrever `test_rethink_catalog.py`, vermelho antes do código.
- Em `interview.py`, os itens afetados na resposta trocada, e as regras novas.
- Em `dc.py`, a flag `--new` do `interview-rules` e a lista na saída do `interview-answer`.
- Na skill `rethink`, os passos da seção *O que muda no rethink* e os subcomandos novos na lista final.
- Em `procedures/norm-interview.md`, a entrevista pelo rethink.
- Em `stages.md`, a seção `Rethink`; `docs/guide/commands.md` e `docs/guide/customization.md`.
- Rodar `./scripts/test-python.sh`.

### O que muda no rethink

- **Passo 1, perfil:** se o projeto tem respostas, a skill pergunta quais mudaram e as grava com
  `interview-answer`. Os itens afetados que ele lista vêm primeiro no passo 2, com a resposta antiga e a
  nova à vista. Se o objetivo mudou, o `setup-perfil` acompanha.
- **Passo 4, itens novos:**
  - sem `## Respostas`, a skill oferece a entrevista. Com o sim, ela percorre as perguntas, monta os
    itens, mostra o `interview-review` e só então grava;
  - com respostas, roda `interview-rules --new`, com `--check`, e mostra cada regra com o que ela evita;
  - a escrita pela pessoa continua gravando na hora, como hoje.
- **Registro:** a regra do catálogo e a gerada vão para o `rethink-record` e também para o
  `setup-registrar`, com as premissas.
- **Passo 5, concluir:** `catalog-seen`.

### Contratos

- **`interview-answer`:** quando a resposta muda, imprime uma linha por item, `chave — resultado`, sob
  `Itens afetados:`.
- **`interview-rules --new`:** a mesma saída `{entra, sugerida}`, filtrada. Combina com `--check`.

## Arquivos

| Caminho | O que muda |
|---|---|
| `.claude/skills/decode-and-code/scripts/interview.py` | itens afetados e regras novas |
| `.claude/skills/decode-and-code/scripts/dc.py` | `--new` e a lista de afetados |
| `.claude/skills/decode-and-code/scripts/tests/test_rethink_catalog.py` | novo: o teste declarado |
| `.claude/skills/rethink/SKILL.md` | passos 1, 4 e 5, e os subcomandos |
| `.claude/skills/decode-and-code/procedures/norm-interview.md` | a entrevista pelo rethink |
| `.claude/skills/decode-and-code/codex/stages.md` | `Rethink` |
| `docs/guide/commands.md` | a seção do `rethink` |
| `docs/guide/customization.md` | quando as regras do catálogo voltam |

## Guidelines

| Guideline | Onde |
|---|---|
| Scripts | [scripts](../../../.claude/rules/scripts.md), seção *Scripts* |

## Recursos

- `scripts` (guideline): no código.
- `scripts/test-python.sh` (runner): no teste da entrega.

## Decisões e lacunas

- **D-05:** os itens afetados só são listados. Quem decide manter, editar ou arquivar é a pessoa.
- **D-12:** o projeto com o setup concluído entra pelo rethink, sem porta nova.
- **D-13:** regra nova é a que vale e não está em `setup-decididas`; `desde` só informa a versão.
- **L-03:** o `rethink-record` grava no `rethink.md`, e o `setup-decididas` lê o `setup.md`. Sem o
  registro nos dois, a regra aceita no rethink voltaria como nova e ficaria sem premissa. Chave que já
  está no `setup.md` não se registra de novo.
- **O codex em `Rethink`:** a revisão pode partir da resposta que mudou, e o catálogo novo oferece só o
  que o projeto ainda não decidiu. Sem citar comando nem caminho, até 40 linhas.
- **Rejeitada que volta:** continua valendo o *O rejeitado volta* da skill, fora do `--new`.

## Depende de

- `0027-01`: `## Respostas`, `## Premissas`, `interview-next`, `interview-answer`, `interview-review` e
  `premissas` no `setup-registrar`.
- `0027-02`: `procedures/norm-interview.md` e o que **Aprovar** faz em cada skill.
- `0027-03`: `interview-rules`, `catalog-seen`, o campo `desde` e as condições.
- `0027-04`: a flag `--check` e a decisão sobre a regra violada.
