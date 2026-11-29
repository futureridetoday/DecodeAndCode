---
plan_id: "0025"
status: approved
plan_type: fix
format_version: 2
plan_size: pequeno
approved_by: "Bortoli Rafael"
approved_at: "2026-11-29"
test: .claude/skills/decode-and-code/scripts/tests/test_descoberta.py
state: verified
verified_at: 2026-11-29
---

# Projeto sem recurso instalado é avisado no setup e no rethink

> Nasce do item `B-11` do [`_backlog.md`](_inbox/_backlog.md), na forma que o humano decidiu em
> 2026-11-29: o DC continua identificando só o que está instalado no projeto, e passa a dizer isso
> quando não acha nada.

## Objetivo

Quando o projeto não tem recurso instalado, o setup e o rethink dizem isso à pessoa e explicam onde
instalar um recurso para o DC identificá-lo. O README diz o mesmo.

## Defeito

Medido no Brand Boost (`/Users/bortoli/Code/BrandBoost`) em 2026-11-28, com o plugin 3.0.0.
`dc.py descobrir` imprime `## Recursos do projeto` seguido de `(nenhum)`, porque o `.claude/` do
projeto só tem `.gitkeep` e não há `.mcp.json`. A etapa 4 do setup itera sobre os recursos listados
e, com a lista vazia, segue sem dizer nada: o `docs/plan/system/setup.md` do projeto não tem nenhuma
linha com `tipo: recurso`. A pessoa sai do setup sem saber que o mapa ficou vazio nem por quê. As
skills pessoais dela e os plugins do escopo de usuário não contam, porque `_recursos`
(`descoberta.py:129`) varre só o projeto. O README não diz isso.

**Como reproduzir:** `descoberta.formatar(descoberta.descobrir(<diretório vazio>))` devolve
`## Recursos do projeto\n(nenhum)`, sem dizer onde um recurso precisa estar para ser identificado.

## Correção

- **`descoberta.formatar`:** com a lista vazia, `(nenhum)` passa a vir seguido do aviso: o projeto
  não tem skill, command, agent nem servidor MCP instalado; para o DC identificar um recurso, ele
  precisa estar instalado no projeto, em `.claude/skills/`, `.claude/commands/`, `.claude/agents/`
  ou `.mcp.json`; o que está instalado só para o usuário, em `~/.claude/` ou num plugin do usuário,
  não entra no mapa. O aviso mora no script, e as duas skills o repassam, sem texto próprio.
- **`setup/SKILL.md`, etapa 4:** quando a seção de recursos do `descobrir` vem vazia, a skill mostra o
  aviso à pessoa antes de seguir para a etapa 5.
- **`rethink/SKILL.md`, passo 3:** o mesmo, quando o `descobrir` não lista nenhum recurso.
- **`README.md`, *O que é seu e o que é do plugin*:** a frase da foundation passa a dizer que o mapa de
  recursos inclui só o que está instalado no projeto, e onde instalar.

## Como verificar

Em `test_descoberta.py`, `test_projeto_sem_recursos` passa a exigir, depois de
`## Recursos do projeto\n(nenhum)`, o aviso com os quatro lugares de instalação. O teste roda
vermelho antes do ajuste, e a saída vai para o relatório. Depois do ajuste, roda verde. Os outros
testes de `TestRecursos` continuam verdes, inclusive o que lista recursos, onde o aviso não aparece.
`scripts/test-python.sh` roda inteiro e verde, com o lint das skills.

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `scripts` | guideline | na mudança em `descoberta.py` |
| `scripts/test-python.sh` | runner | no teste da entrega |

## Tarefas

- [x] Mudar `test_projeto_sem_recursos` em `test_descoberta.py` para exigir o aviso e rodá-lo
  vermelho, guardando a saída para o relatório. Ajustar `descoberta.formatar`, a etapa 4 de
  `.claude/skills/setup/SKILL.md`, o passo 3 de `.claude/skills/rethink/SKILL.md` e a seção *O que é
  seu e o que é do plugin* do `README.md`. Rodar o teste e `scripts/test-python.sh` verdes.
