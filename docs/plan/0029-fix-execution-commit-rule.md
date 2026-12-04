---
plan_id: "0028"
status: done
plan_type: fix
format_version: 2
plan_size: pequeno
approved_by: "Bortoli Rafael"
approved_at: "2026-12-04"
test: .claude/skills/decode-and-code/scripts/tests/test_regra_commit.py
state: verified
verified_at: 2026-12-04
---

# Quem executa commita ao fim de cada tarefa, e o PR vem depois da aprovação

> Nasce da correção que o usuário pediu em 2026-12-04: a regra certa é que quem executa pode
> commitar, de preferência ao fim de cada tarefa, e só o PR espera a aprovação da entrega.

## Objetivo

O code commita ao fim de cada tarefa, e o PR só se abre depois da aprovação da entrega (P7), pelo
usuário. A regra mora no codex, e a skill `code` e o `CLAUDE.md` só apontam para ela.

## Defeito

Medido em 2026-12-04, no branch `claude/claude-md-review-6ac38b`:

- `.claude/skills/code/SKILL.md:89` diz "**Quem executa não commita.** O modo entrega arquivos e
  relatório; versionar é de quem orquestra, depois da aprovação".
- `.claude/CLAUDE.md:98` repete: quem executa uma unidade "entrega arquivos e relatório, não
  commita".
- O codex não tem regra sobre commit: `grep -c commit codex/stages.md` dá `0`. A regra vive fora da
  fonte única, em duas cópias.
- O `allowed-tools` da skill `code` libera só `Read`, `Write`, `Edit`, `Glob`, `Grep` e o `dc.py`.
  Mesmo com a regra certa, o subagent do code não consegue rodar `git add` nem `git commit`.

**Como reproduzir:** a seção `Code` do codex (`dc.py codex "Code"`) não menciona commit nem PR, e o
frontmatter de `code/SKILL.md` não libera `Bash(git add *)` nem `Bash(git commit *)`.

## Correção

- **Codex, `stages.md` § *Code*, em *Regras*:** entra a regra. Claude commita ao fim de cada
  tarefa, um commit por tarefa, no branch de trabalho. O push e o PR só vêm depois da aprovação da
  entrega (P7), e quem os faz é o usuário: são ações fora do repositório, que a regra de ação
  irreversível da mesma seção já cobre.
- **`code/SKILL.md`:**
  - O destaque da linha 89 sai, e no lugar entra uma referência à regra do codex.
  - O passo 7 (*Relatório da entrega*) passa a listar os commits feitos, um por tarefa.
  - O `allowed-tools` ganha `Bash(git add *)` e `Bash(git commit *)`. Não ganha `push` nem `gh`.
- **`.claude/CLAUDE.md`, seção *Trabalho novo passa pelo modelo*:** a frase "entrega arquivos e
  relatório, não commita" dá lugar à regra nova, numa linha que aponta para a seção *Code* do codex.

## Como verificar

O teste novo, `test_regra_commit.py`, exige três coisas:

1. A seção `Code` do codex menciona o commit ao fim de cada tarefa e o PR depois da aprovação.
2. O `allowed-tools` de `code/SKILL.md` libera `Bash(git add *)` e `Bash(git commit *)`, e não
   libera `git push` nem `gh`.
3. Nem `code/SKILL.md` nem `.claude/CLAUDE.md` contêm "não commita".

O teste roda vermelho antes do ajuste, e a saída vai para o relatório. Depois do ajuste, roda verde.
`scripts/test-python.sh` roda inteiro e verde, inclusive o lint das skills e o lint de repetição,
que confere o codex contra as skills.

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `scripts/test-python.sh` | runner | no teste da entrega |

## Tarefas

- [x] Escrever `test_regra_commit.py` com as três exigências e rodá-lo vermelho, guardando a saída
  para o relatório. Ajustar a seção *Code* de `codex/stages.md`, o destaque, o passo 7 e o
  `allowed-tools` de `.claude/skills/code/SKILL.md`, e a seção *Trabalho novo passa pelo modelo* de
  `.claude/CLAUDE.md`. Rodar o teste e `scripts/test-python.sh` verdes.
