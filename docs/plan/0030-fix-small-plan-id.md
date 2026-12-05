---
plan_id: "0030"
status: approved
plan_type: fix
format_version: 2
plan_size: pequeno
approved_by: "Bortoli Rafael"
approved_at: "2026-12-05"
test: .claude/skills/decode-and-code/scripts/tests/test_dc.py
state: verified
verified_at: 2026-12-05
---

# O dc.py resolve o id NNNN do plano pequeno

> Nasce da aprovação da entrega do plano `0008` no projeto BB em 2026-12-05, recusada com uma
> mensagem errada sobre o formato. Segundo o humano, o mesmo erro já tinha aparecido antes e foi
> ignorado. Em 2026-12-05, o humano escolheu corrigir por plano `fix`.

## Objetivo

`entrada-code` e `aprovar-entrega` aceitam o id `NNNN` de um plano pequeno, como já aceitam o id
`NNNN-nn` de uma unidade. Um alvo que não existe é recusado com uma mensagem que diz isso, e não com
um formato inventado.

## Defeito

`_resolver_id` (`dc.py:1402`) só traduz `NNNN-nn`. Qualquer outro valor segue como caminho, e o id
`0008` vira `Path("0008")`, que não existe. `lib.formato` (`lib.py:141`) pula candidatos que não
são arquivo e devolve o formato anterior. Com isso, `entrega.aprovar` (`entrega.py:110`) recusa o
alvo com "0008 é do formato 1", mesmo quando o plano declara `format_version: 2`. O `entrada-code`
cai na mesma causa e devolve `FileNotFoundError`. A skill `code` anuncia
`aprovar <unidade ou plano pequeno>`, mas `code/SKILL.md:50` só documenta o id `NNNN-nn`.

**Como reproduzir**, num projeto em `tempfile` com `docs/plan/0008-x.md` (`plan_id: "0008"`,
`plan_size: pequeno`, `format_version: 2`):

1. `dc.py aprovar-entrega 0008` → código 2,
   `erro: ValueError: aprovação de entrega é do formato 2; 0008 é do formato 1`.
2. `dc.py entrada-code 0008` → código 2, `erro: FileNotFoundError: ... /0008`.

Reproduzido assim em 2026-12-05.

## Correção

- **`dc.py`, `_resolver_id`:** `NNNN` passa a virar o caminho do plano pequeno
  `<plan_root>/NNNN-*.md`. Sem plano, ou com mais de um, levanta `ValueError` com o id e a sugestão
  de passar o caminho, como no caso de `NNNN-nn`.
- **`dc.py`, `main`:** depois de resolver, um `alvo` ou uma `unidade` que não existe levanta
  `ValueError` com "alvo não encontrado" e o valor recebido, antes de qualquer leitura de formato.
- **`code/SKILL.md:50`:** a frase passa a dizer que os subcomandos recebem o caminho, o id `NNNN-nn`
  da unidade ou o id `NNNN` do plano pequeno.

## Como verificar

Em `test_dc.py`, na classe `TestIdDeUnidade` ou numa classe vizinha, três casos novos:

- num projeto com o plano pequeno `0008`, `entrada-code 0008` dá a mesma saída e o mesmo código
  que `entrada-code` com o caminho do plano;
- `aprovar-entrega 9999`, sem esse plano, dá código 2, cita `9999` no stderr e não traz traceback;
- `aprovar-entrega` com um caminho que não existe dá código 2, cita "não encontrado" e não cita
  "formato 1".

Os três rodam vermelhos antes do ajuste, e a saída vai para o relatório. Depois do ajuste, rodam
verdes. `TestIdDeUnidade` continua verde. `scripts/test-python.sh` roda inteiro e verde, com o lint
das skills.

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `scripts` | guideline | na mudança em `dc.py` |
| `scripts/test-python.sh` | runner | no teste da entrega |

## Tarefas

- [x] Escrever os três testes de *Como verificar* e rodá-los vermelhos, guardando a saída para o
  relatório. Ajustar `_resolver_id` e `main` em `dc.py`, e a linha 50 de
  `.claude/skills/code/SKILL.md`. Rodar os testes e `scripts/test-python.sh` verdes.
