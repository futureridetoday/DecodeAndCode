---
unit_id: 0031-01
unit_type: dev
state: verified
test: .claude/skills/decode-and-code/scripts/tests/test_huddle_identity.py
verified_at: 2026-12-17
approved_by: Bortoli Rafael
approved_at: 2026-12-17
---

# 0031-01 — huddle-github-identity

## História

- **H1.** Como pessoa que trabalha no projeto, quero confirmar o meu login do GitHub uma vez por
  usuário do Mac, para que o DC saiba de quem é o huddle sem deduzir pelo nome.
- **H2.** Como pessoa, quero que as minhas entradas caiam só no meu arquivo de huddle, para que o
  huddle de outra pessoa não receba o que é meu.
- **H3.** Como pessoa que já tinha huddle pelo nome do git, quero levá-lo para o arquivo do meu
  login, para não perder as entradas abertas.

Contexto, medido no diagnóstico de 2026-12-17: a identidade de hoje é o `git config user.name` em
kebab-case (`huddle.usuario`, `huddle.py:34`). O commit `b058f6d` mostra o outro usuário do Mac
(`user.name` "Bortoli", login `rafaelbortoli`) gravando a H-25 à mão no `bortoli-rafael.md`, que é de
`bortolirafael`.

## Critério de aceite

O login vive em `git config --global decode-and-code.github-login` (`D-01`). Todo teste isola a
configuração global com `GIT_CONFIG_GLOBAL` num arquivo temporário e `GIT_CONFIG_NOSYSTEM=1`, como
`tests/test_huddle_cycle.py:27` já faz — nunca o `~/.gitconfig` real.

1. **Descoberta (H1).** `dc.py huddle-identidade`, sem login confirmado, imprime o login que
   `gh api user --jq .login` devolve; com `gh` ausente, sem login nele, com erro ou com timeout,
   imprime que não achou e que a pessoa informe o login. Não grava nada nos dois casos (`D-02`). O
   teste troca o `gh` por um executável falso no `PATH`.
2. **Confirmação (H1).** `dc.py huddle-identidade --confirmar <login>` grava a chave em minúsculas
   e imprime o login. Login fora do formato do GitHub (`D-03`: letras, dígitos e hífen; sem hífen no
   começo, no fim ou repetido; até 39 caracteres) sai com código 1, sem gravar. Casos: `BortoliRafael`
   grava `bortolirafael`; `-ana`, `ana-`, `a--na`, `ana lima` e 40 caracteres são recusados.
3. **Login confirmado (H1).** Com a chave gravada, `huddle-identidade` imprime o login sem chamar o
   `gh` (o `gh` falso, se chamado, falha o teste).
4. **Arquivo pelo login (H2).** `huddle.usuario(projeto)` devolve o login da chave, e
   `huddle-iniciar`, `huddle-abrir`, `huddle-fechar`, `huddle-concluir`, `huddle-pauta`,
   `huddle-lint` e `log-resolver` com destino `H-XX` usam `<plan_root>/system/huddle/<login>.md`.
   Sem a chave, saem com código 1 e uma mensagem que cita `/decode-and-code:huddle`; o `user.name`
   não entra mais na escolha do arquivo.
5. **Fecho sem login (H2).** `huddle-lint-relatorio` com `entradas novas no huddle: 0` imprime `ok`
   sem a chave; com `N > 0` e sem a chave, sai com código 1.
6. **Dono do arquivo (H2, `D-06`).** `abrir`, `fechar` e `concluir` recusam com `ValueError`, sem
   escrever, quando o `owner` do frontmatter não é o login confirmado; o arquivo criado por
   `iniciar` nasce com `owner: <login>`.
7. **Hook de escrita (H2, `D-05`).** `pre_tool_use.py`, com payload de `Edit`, `Write` ou
   `MultiEdit` e `file_path` em `<CLAUDE_PROJECT_DIR>/<plan_root>/system/huddle/*.md`, devolve
   `permissionDecision: deny` com a regra `huddle-so-pelo-dc` na razão — com e sem
   `.claude/guardrails.json`. O mesmo payload em outro caminho, e `Read` no caminho do huddle,
   passam sem saída. O bloqueio é registrado no log como os de guardrail.
8. **Aviso de abertura (H2, `D-08`).** `session_start.aviso`, com o setup concluído e sem a chave,
   devolve o aviso de confirmar o login pela `/decode-and-code:huddle`, no lugar do aviso de huddle
   atrasado; com o setup pendente, só o aviso de setup, como hoje. Os testes existentes de
   `tests/test_session_start.py` passam a gravar a chave em vez de depender do `user.name`.
9. **Autor das decisões (`D-04`).** `aprovar`, `arquivar` e `rethink` continuam gravando o
   `user.name` como está, com ou sem a chave; sem `user.name`, a mesma recusa de hoje.
10. **Migração (H3, `D-07`).** `dc.py huddle-migrar`, com a chave, move por `git mv` o arquivo do
    `user.name` em kebab-case — ou o arquivo único de projeto, como hoje — para `<login>.md` e grava
    `owner: <login>`; destino existente sai com `FileExistsError` e código 1; sem arquivo antigo,
    `nada a migrar`.
11. **Este repositório (H3).** `docs/plan/system/huddle/bortolirafael.md` (antes
    `bortoli-rafael.md`) e `docs/plan/system/huddle/rafaelbortoli.md` (antes `bortoli.md`) existem
    com `owner` igual ao nome do arquivo, os antigos não existem, e o número de entradas em
    `## Abertas` e `## Fechadas` de cada um é o mesmo de antes; `dc.py huddle-lint` passa nos dois.
12. **Texto (H3).** O codex (*Huddle*, `concepts.md`), `docs/guide/huddle.md`,
    `docs/guide/install.md` e o `SKILL.md` da skill `huddle` dizem login do GitHub, confirmado pela
    pessoa; `grep -n "user.name\|nome no git"` não acha nada sobre a identidade do huddle neles.
    As skills `huddle` e `setup` mostram o login proposto e só rodam `--confirmar` depois do sim da
    pessoa na conversa.
13. `scripts/test-python.sh` verde, lint das skills e do codex inclusive.
14. **Escrita por Bash (`L-01`).** Ver `## Decisões e lacunas`.
15. **Migração em projeto em andamento (`L-02`).** Ver `## Decisões e lacunas`.

O teste da unidade é `tests/test_huddle_identity.py` (critérios 1 a 10); o 11 e o 12 se conferem
por comando no relatório, e os testes que já existem cobrem o resto.

## Tarefas

1. Escrever `tests/test_huddle_identity.py` com os critérios 1 a 10 e rodá-lo vermelho; guardar a
   saída para o relatório.
2. `huddle.py`: ler a chave (`usuario`), validar e gravar o login (`confirmar`), descobrir pelo
   `gh` (`descobrir`), conferir o `owner` em `abrir`, `fechar` e `concluir`, e a origem por nome em
   `migrar`. A mensagem de recusa cita `/decode-and-code:huddle`.
3. `dc.py`: subcomando `huddle-identidade [--confirmar <login>]`; `_huddle_lint_relatorio` só
   resolve a pessoa quando `N > 0`; `_quem_decide` lê o `user.name` direto, sem `huddle.usuario`.
4. `session_start.py`: aviso de login a confirmar (`D-08`); ajustar `tests/test_session_start.py`
   e `tests/test_huddle_cycle.py` para a chave.
5. **Antes do hook:** migrar os dois arquivos deste repositório por `git mv`, com o `owner` acertado
   (critério 11).
6. `pre_tool_use.py`: a regra `huddle-so-pelo-dc` antes da leitura do `guardrails.json`, com o
   `lib` importado só no caminho de `Edit`, `Write` e `MultiEdit`.
7. Texto: codex *Huddle*, guias, `SKILL.md` das skills `huddle` (identidade, confirmação, liberação
   `huddle-identidade` na lista de subcomandos) e `setup` (passo 2 — Huddle: confirmar o login antes
   de `huddle-iniciar` ou `huddle-migrar`).
8. Rodar `tests/test_huddle_identity.py` verde e `scripts/test-python.sh` inteiro; commitar.

## Arquivos

| Arquivo | O que muda |
|---|---|
| `.claude/skills/decode-and-code/scripts/huddle.py` | identidade pela chave, confirmação, descoberta, `owner`, migração por nome |
| `.claude/skills/decode-and-code/scripts/dc.py` | `huddle-identidade`, `_huddle_lint_relatorio`, `_quem_decide` |
| `.claude/hooks/session_start.py` | aviso de login a confirmar |
| `.claude/hooks/pre_tool_use.py` | regra `huddle-so-pelo-dc` |
| `.claude/skills/decode-and-code/codex/concepts.md` | *Huddle*: identidade pelo login |
| `.claude/skills/huddle/SKILL.md` | confirmação do login e o subcomando novo |
| `.claude/skills/setup/SKILL.md` | passo 2 confirma o login |
| `docs/guide/huddle.md` | identidade e o limite da identidade |
| `docs/guide/install.md` | requisito: login do GitHub, `gh` opcional |
| `docs/plan/system/huddle/bortoli-rafael.md` | vira `bortolirafael.md` |
| `docs/plan/system/huddle/bortoli.md` | vira `rafaelbortoli.md` |
| `.claude/skills/decode-and-code/scripts/tests/test_huddle_identity.py` | novo |
| `.claude/skills/decode-and-code/scripts/tests/test_session_start.py` | a chave no lugar do `user.name` |
| `.claude/skills/decode-and-code/scripts/tests/test_huddle_cycle.py` | a chave no lugar do `user.name` |

## Guidelines

| Guideline | Onde |
|---|---|
| Scripts | [scripts](../../../.claude/rules/scripts.md), seção *Scripts* |

## Recursos

Nenhum recurso do projeto: o setup deste repositório não foi feito.

## Decisões e lacunas

Do plano `0031`, valem todas: `D-01` (chave global), `D-02` (descoberta só no `huddle-identidade`,
com timeout curto, nunca exceção), `D-03` (formato do login), `D-04` (o `user.name` segue como autor),
`D-05` (hook antes do `guardrails.json`, `lib` importado só no caminho de escrita), `D-06` (`owner`),
`D-07` (migração por nome; a deste repositório antes do hook) e `D-08` (aviso de abertura). Riscos
`R-01` a `R-03`.

Lacunas abertas na conferência da entrega, aprovadas em 2026-12-17 (detalhe em `## Lacunas` do
plano):

- **L-01 — escrita por Bash.** Critério 14: `pre_tool_use.py` com `tool_name: Bash` nega, com a
  regra `huddle-so-pelo-dc`, o comando que altera um arquivo em `<plan_root>/system/huddle/`
  (`mv`, `git mv`, `rm`, `git rm`, `cp`, `sed -i`, `tee`, `truncate`, `>` e `>>` para o caminho), e
  deixa passar `cat`, `grep`, `git log`, `git diff`, `git show` do mesmo caminho, qualquer comando
  sem o caminho, e o `python3 …/dc.py huddle-*`. Casos de teste: `git mv docs/plan/system/huddle/a.md docs/plan/system/huddle/b.md`
  (nega), `echo x >> docs/plan/system/huddle/a.md` (nega), `sed -i '' s/a/b/ docs/plan/system/huddle/a.md`
  (nega), `cat docs/plan/system/huddle/a.md` (passa), `git log -- docs/plan/system/huddle/` (passa),
  `ls docs/plan` (passa).
- **L-02 — migração em projeto em andamento.** Critério 15: com o login confirmado, o arquivo antigo
  da pessoa (`user.name` em kebab-case) presente e o `<login>.md` ausente, `huddle-abrir`,
  `huddle-fechar` e `huddle-concluir` saem com código 1 e a mensagem que manda rodar `huddle-migrar`,
  sem criar `<login>.md`; `session_start.aviso` devolve o aviso de huddle a migrar; depois do
  `huddle-migrar`, os três voltam a gravar no `<login>.md`. A skill `huddle` propõe a migração quando
  o aviso ou a recusa aparecem, e só roda com o sim.

O conteúdo dos huddles existentes não se edita.

## Depende de

nada
