---
plan_id: "0028"
status: done
plan_type: fix
format_version: 2
plan_size: pequeno
approved_by: "Bortoli Rafael"
approved_at: "2026-12-04"
test: .claude/skills/decode-and-code/scripts/tests/test_setup.py
state: verified
verified_at: 2026-12-04
---

# A decisão que o rethink muda fica atual no setup.md

> Nasce da candidata a `L-08`, achada no teste da entrega da `0027-05` em 2026-12-04, com o plano
> `0027` já projetado como concluído. O humano escolheu em 2026-12-04 corrigir por plano `fix`, antes do
> teste do plano inteiro (P8) do `0027`, e que o `setup.md` guarde o estado atual de cada decisão.

## Objetivo

Quando o rethink decide de novo um item que o setup já registrou, com outro resultado, o `setup.md`
passa a mostrar o resultado, o detalhe, a data e as premissas da decisão nova. O histórico continua no
`rethink.md`.

## Defeito

A skill `rethink` registra a regra do catálogo e a gerada também pelo `setup-registrar` (`L-03` do
`0027`), mas `setup.registrar` recusa chave já registrada (`setup.py:170`, "chave já registrada"). A
regra rejeitada no setup e aprovada no rethink fica `rejeitada` no `setup.md`, e a aprovação fica só no
`rethink.md`. No rethink seguinte, `interview.responder_afetando` lista o item como afetado com o
resultado `rejeitada` (`_itens_afetados`, que lê `setup.resultados`), embora a regra esteja em vigor. As
premissas também ficam as da decisão antiga.

**Como reproduzir**, num projeto em `tempfile` com `setup.iniciar` e as respostas `objetivo`,
`medida-de-sucesso`, `estagio` e `custo-do-erro`:

1. `setup.registrar(a, "no-swallowed-errors", "guideline", "catálogo", "rejeitada", "a pessoa não quis",
   ["custo-do-erro"])`.
2. O mesmo com `"aceita"` e `"gravado em .claude/rules/no-swallowed-errors.md"`: `ValueError`, chave já
   registrada, e `setup.resultados(a)["no-swallowed-errors"]` continua `rejeitada`.
3. `interview.responder_afetando(a, "custo-do-erro", ["irreversivel"], "pessoa")` devolve
   `[('no-swallowed-errors', 'rejeitada')]`.

## Correção

- **`setup.registrar`:** chave já registrada com o **mesmo** resultado continua recusada, como hoje. Com
  resultado **diferente**, a linha de `## Decisões` é regravada no lugar, com tipo, origem, resultado,
  detalhe e a data de hoje; a linha da chave em `## Premissas` é trocada pelas premissas novas, ou
  removida se elas vierem vazias. As outras recusas valem antes de qualquer escrita, como hoje.
- **`rethink/SKILL.md`, *Registro*:** a frase "chave que já está no `setup.md` não se registra de novo"
  passa a dizer que a chave já registrada se registra de novo quando o resultado mudou, e então o
  `setup.md` fica com a decisão atual.

## Como verificar

Em `test_setup.py`, um teste novo segue os passos 1 e 2 de *Como reproduzir* e exige, depois do passo 2:
a linha da chave com `aceita` e o detalhe novo, uma única linha da chave em `## Decisões`, as premissas
novas em `## Premissas` e o `setup-lint` aprovando o arquivo. Um segundo caso, em `test_rethink_catalog.py`,
segue os três passos e exige `[('no-swallowed-errors', 'aceita')]` no passo 3. Os dois rodam vermelhos
antes do ajuste, e a saída vai para o relatório. Depois do ajuste, rodam verdes. `test_chave_repetida`
continua verde, porque a chave repetida com o mesmo resultado segue recusada. `scripts/test-python.sh`
roda inteiro e verde, com o lint das skills.

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `scripts` | guideline | na mudança em `setup.py` |
| `scripts/test-python.sh` | runner | no teste da entrega |

## Tarefas

- [x] Escrever os dois testes de *Como verificar* e rodá-los vermelhos, guardando a saída para o
  relatório. Ajustar `setup.registrar` e a seção *Registro* de `.claude/skills/rethink/SKILL.md`. Rodar
  os testes e `scripts/test-python.sh` verdes.
