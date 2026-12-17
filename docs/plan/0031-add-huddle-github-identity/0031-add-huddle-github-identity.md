---
# about
name: add-huddle-github-identity
type: plan
project: DecodeAndCode
description: O huddle identifica cada pessoa pelo login do GitHub, confirmado por ela e guardado fora do repositório, e o arquivo de huddle só se grava pelo dc.py
tags: [decode-and-code, huddle, identidade, hook]

# alvo
plan_id: "0031"
plan_type: feature
format_version: 2
plan_size: médio
core: model

# history
author: Claude
created: 2026-12-17
status: approved
version: 0.1.0
updated: ""
approved_by: Bortoli Rafael
approved_at: 2026-12-17

# system
scope: project
auto_load: false
dependencies: []
---

# O huddle de cada pessoa, pelo login do GitHub

## Objetivo

O huddle identifica cada pessoa pelo login do GitHub, confirmado por ela e guardado fora do
repositório, para que nenhuma entrada caia no arquivo de outra pessoa.

## Proposta

### Problema

O problema é de quem trabalha num projeto com mais de uma pessoa: cada uma deve ter o próprio
huddle, versionado e no repositório. Hoje a identidade é o `git config user.name`, um nome de
exibição que não é único, muda com o tempo e não diz quem está na sessão. O diagnóstico
(`diagnose`, 2026-12-17, trocado para `feature` com o sim do usuário) mediu neste repositório:

| Fato | Onde |
|---|---|
| A identidade é o `user.name` em kebab-case; o `dc.py` (todos os `huddle-*`) e o hook de abertura a usam | `huddle.py:34`, `dc.py` `_pessoa`, `session_start.py:80` |
| Em 2026-11-23, o outro usuário do Mac (`user.name` "Bortoli") gravou a H-25 no `bortoli-rafael.md`, à mão: o arquivo dele, `bortoli.md`, ainda não existia, e o script o teria criado | commit `b058f6d` |
| O mesmo usuário do Mac commitou como "Bortoli" e como "Rafael Bortoli" — cada nome daria um arquivo; o login dele é `rafaelbortoli`, que não aparece em lugar nenhum | `git log --format=%an` |
| O `gh` deste usuário do Mac está autenticado como `bortolirafael`, no keychain dele | `gh auth status` |

Duas causas, então: a identidade instável e a escrita à mão no arquivo do huddle, que nenhum gate
impede (todas as skills liberam `Edit` e `Write`).

### Hipótese e MVP

**Hipótese:** com o login do GitHub como identidade e a gravação só pelo `dc.py`, nenhuma entrada
cai no arquivo de outra pessoa. **Sinal:** nos 30 dias depois da entrega, nas instâncias com o
plugin novo, todo commit que acrescenta um `H-XX` vem de quem é o `owner` do arquivo — conferido
pelo `git log` dos arquivos de huddle; hoje há 1 caso conhecido (H-25).

**MVP:** o login confirmado decide o arquivo, o script recusa gravar no arquivo de outro `owner`,
e o hook recusa a edição à mão. O e-mail fica para depois.

### Solução conceitual

1. **Descobrir e confirmar o login.** Um comando novo do `dc.py` propõe o login pelo
   `gh api user` — ou, sem `gh` ou sem login nele, pede que a pessoa o diga. A pessoa confirma na
   conversa, e só então o login é gravado. Quem conduz é a skill `huddle`, e o `setup`, que inicia o
   huddle; as demais skills, ao ver o comando recusar por falta de login, mandam a pessoa a
   `/decode-and-code:huddle`.
2. **Guardar fora do repositório.** O login confirmado fica na configuração global do git do
   usuário do Mac, numa chave própria do método (`decode-and-code.github-login`). Cada usuário do
   Mac tem o próprio `~/.gitconfig`, o script a lê sem rede, e ela não viaja com o projeto. Gravar
   nela é mudar uma configuração da máquina, por isso só com o sim da pessoa.
3. **O arquivo é o login.** `<plan_root>/system/huddle/<login>.md`, com `owner: <login>`. Sem
   login confirmado, os comandos `huddle-*` recusam com a instrução de confirmar; o hook de abertura
   avisa em vez de calcular um nome.
4. **Recusar o arquivo de outra pessoa.** O script só grava no arquivo cujo `owner` é o login
   confirmado; arquivo com outro `owner` é recusado com o motivo.
5. **Recusar a escrita à mão.** O hook `PreToolUse` do método recusa `Edit` e `Write` em
   `<plan_root>/system/huddle/*.md`, com a mensagem de que o huddle se grava pelo `dc.py`. É
   mecanismo do método, não guardrail do projeto: vale mesmo sem `.claude/guardrails.json`.
6. **Migrar.** Ao confirmar o login, se existir o arquivo do nome antigo (o `user.name` em
   kebab-case) e não existir o do login, o comando oferece renomeá-lo por `git mv` e acertar o
   `owner`, com o sim da pessoa — é o caminho das outras instalações. Neste repositório, por decisão
   do usuário, os dois arquivos migram agora: `bortoli-rafael.md` → `bortolirafael.md` e
   `bortoli.md` → `rafaelbortoli.md`.
7. **Texto.** O codex (*Huddle*: "identificada pelo nome no git"), `docs/guide/huddle.md` e
   `docs/guide/install.md` passam a dizer login do GitHub, confirmado pela pessoa.

**Fontes técnicas:** `gh api user` ([GitHub CLI](https://cli.github.com/manual/gh_api)); o
`PreToolUse` e a recusa por `permissionDecision`
([hooks](https://code.claude.com/docs/en/hooks)); `git config --global`
([git-config](https://git-scm.com/docs/git-config)).

### Apetite

Médio: uma entrega, que toca `huddle.py`, `dc.py`, os hooks `session_start.py` e `pre_tool_use.py`,
as skills `huddle` e `setup`, o codex, o guia e os testes.

### Riscos

- **Valor:** baixo — o pedido é explícito e há caso medido.
- **Usabilidade:** a confirmação acrescenta um passo à primeira sessão de cada pessoa; uma vez por
  usuário do Mac, não por projeto.
- **Viabilidade:** o hook `PreToolUse` roda em toda chamada; a checagem nova é comparação de nome de
  ferramenta e caminho, sem I/O. Sem `gh`, a descoberta cai na pergunta à pessoa.
- **Negócio:** quem edita o huddle à mão pelo Claude, de propósito, passa a ser recusado — editar no
  editor continua possível.

### Fora

- O e-mail do commit como segunda prova de identidade (evolução pedida, plano próprio).
- O `user.name` como autor em `aprovar`, `arquivar` e `rethink`: ali só registra quem fez, e não
  escolhe arquivo.
- Conferir a identidade de commits antigos ou reatribuir entradas já gravadas (a H-25 fica onde
  está; o usuário decide no huddle).
- O critério do que entra no huddle (item 2 do pedido, proposta separada).

## Recursos

Nenhum recurso do projeto entra: o setup deste repositório não foi feito, e não há mapa de recursos.

## Gates

| Gate | Resposta |
|---|---|
| **A — necessidade real** | Sim: pedido explícito do usuário, com dois usuários do Mac no mesmo projeto, e um caso medido (H-25, commit `b058f6d`). Sinal: zero entradas em arquivo de outro `owner` nos 30 dias depois da entrega |
| **B — mínimo viável** | Gate B para recurso do Claude Code: instrução não basta, porque a H-25 foi escrita à mão apesar da skill mandar gravar pelo `dc.py` — o comportamento precisa ser garantido, então hook. Cortado: o e-mail; uma skill ou um comando novo só para identidade (a confirmação entra na skill `huddle` e no `setup`); cache do login por projeto; consultar o GitHub a cada sessão; reatribuir entradas antigas |

## Aprovação da proposta

Aprovada por Bortoli Rafael (`bortolirafael`) em 2026-12-17, sem ajustes.

## Histórias

1. **Como pessoa que trabalha no projeto, quero confirmar o meu login do GitHub uma vez por usuário
   do Mac, para que o DC saiba de quem é o huddle sem deduzir pelo nome.**
   - `dc.py huddle-identidade`, sem login confirmado, imprime o login que o `gh api user` devolve,
     ou diz que não achou e pede que a pessoa o informe; não grava nada.
   - `dc.py huddle-identidade --confirmar <login>` grava `decode-and-code.github-login` na
     configuração global do git, em minúsculas; login fora do formato do GitHub é recusado com
     código 1, sem gravar.
   - Com o login confirmado, `huddle-identidade` o imprime, sem consultar o `gh`.
   - As skills `huddle` e `setup` mostram o login proposto e só rodam `--confirmar` depois do sim
     da pessoa na conversa.
2. **Como pessoa, quero que as minhas entradas caiam só no meu arquivo de huddle, para que o
   huddle de outra pessoa não receba o que é meu.**
   - Os comandos `huddle-*` resolvem `<plan_root>/system/huddle/<login>.md`; sem login confirmado,
     recusam com código 1 e a instrução de confirmar pela `/decode-and-code:huddle`.
   - `huddle-lint-relatorio` com `entradas novas no huddle: 0` passa sem login confirmado; com
     `N > 0`, exige o login.
   - O script recusa gravar em arquivo cujo `owner` não é o login confirmado.
   - O hook `PreToolUse` nega `Edit`, `Write` e `MultiEdit` em `<plan_root>/system/huddle/*.md`,
     com ou sem `.claude/guardrails.json`, e deixa passar o mesmo comando em qualquer outro caminho.
   - O hook de abertura, com o setup concluído e sem login confirmado, avisa que falta confirmá-lo.
3. **Como pessoa que já tinha huddle pelo nome do git, quero levá-lo para o arquivo do meu login,
   para não perder as entradas abertas.**
   - `huddle-migrar`, com o login confirmado, move o arquivo do `user.name` em kebab-case (ou o
     arquivo único de projeto) para `<login>.md` por `git mv` e grava `owner: <login>`; recusa se o
     destino já existe; sem arquivo antigo, imprime `nada a migrar`.
   - Neste repositório, `bortoli-rafael.md` vira `bortolirafael.md` e `bortoli.md` vira
     `rafaelbortoli.md`, cada um com o `owner` do login, e nenhuma entrada se perde.
   - O codex (*Huddle*), `docs/guide/huddle.md` e `docs/guide/install.md` dizem login do GitHub,
     confirmado pela pessoa; nenhum diz mais que o huddle usa o `user.name`.

## Independência

Um plano, não dois. O hook sozinho deixa a identidade instável: o mesmo usuário do Mac, como
"Bortoli" e "Rafael Bortoli", continuaria abrindo dois arquivos pelo script. A identidade sozinha
deixa a escrita à mão, que foi a causa da H-25. A migração sem a identidade não tem destino, e a
identidade sem a migração esconde as entradas abertas de quem já usa o huddle. As três partes servem
ao mesmo objetivo, e o sinal da hipótese só se lê com as três.

Concorrência: o `_planos.md` não tem plano em desenvolvimento; no `_inbox`, `add-judgment-protocol` e
`apply-plugin-review` não mudam a identidade nem o hook `PreToolUse` neste ponto.

## Decisões e riscos

- **D-01 — Onde fica o login.** `git config --global decode-and-code.github-login`, lido com
  `git config --global --get`. Os testes isolam a configuração global com `GIT_CONFIG_GLOBAL`
  apontando para um arquivo temporário, e nunca tocam o `~/.gitconfig` real.
- **D-02 — Descoberta.** `gh api user --jq .login`, só no `huddle-identidade` sem login
  confirmado, com timeout curto; `gh` ausente, sem login ou com erro, devolve "não achei", nunca
  exceção. O hook de abertura e os demais comandos nunca chamam o `gh`.
- **D-03 — Formato do login.** O do GitHub: letras, dígitos e hífen, sem hífen no começo, no fim ou
  repetido, até 39 caracteres; gravado em minúsculas. É o nome do arquivo, então nada de
  transformação além da caixa.
- **D-04 — O `user.name` como autor não muda.** `_quem_decide` (`aprovar`, `arquivar`, `rethink`)
  deixa de passar por `huddle.usuario` e lê o `user.name` direto, com a mesma recusa quando falta:
  quem decide continua sendo o nome de exibição, e não depende do login.
- **D-05 — O hook de escrita.** No `pre_tool_use.py`, antes da leitura do `guardrails.json`: só
  quando `tool_name` é `Edit`, `Write` ou `MultiEdit`, compara o `file_path` resolvido com
  `<CLAUDE_PROJECT_DIR>/<plan_root>/system/huddle/*.md`, e nega com
  `permissionDecision: deny` e a mensagem de que o huddle se grava pelo `dc.py`. O `lib` só é
  importado nesse caminho, para não pesar nas outras chamadas. O bloqueio entra no log como os de
  guardrail, com a regra `huddle-so-pelo-dc`.
- **D-06 — Dono do arquivo.** `abrir`, `fechar` e `concluir` conferem o `owner` do frontmatter
  contra o login antes de escrever; o arquivo criado por `iniciar` já nasce com o login.
- **D-07 — Migração.** `huddle-migrar` ganha a origem por nome: o arquivo do `user.name` em
  kebab-case, além do arquivo único de projeto. A migração deste repositório é uma tarefa da
  unidade, feita antes de o hook entrar, porque o `owner` do arquivo do outro usuário se acerta à
  mão.
- **D-08 — Aviso de abertura.** Sem login confirmado e com o setup concluído, o aviso diz para
  confirmar o login pela `/decode-and-code:huddle`, no lugar do aviso de huddle atrasado. Com o setup
  pendente, só o aviso de setup, como hoje.
- **R-01 — Sem `GIT_CONFIG_GLOBAL`.** A variável existe desde o git 2.32; o CI roda num runner com
  git atual. Abaixo disso, os testes de identidade falham, e não o código.
- **R-02 — Confirmação esquecida.** Quem não confirma não grava no huddle; as skills que fecham com
  `N = 0` seguem funcionando (história 2), e o aviso de abertura lembra a cada sessão.
- **R-03 — Edição legítima à mão.** Quem quiser corrigir o huddle pelo Claude é recusado; o editor
  continua livre, e o `huddle-fechar` cobre o caso comum.

## Unidades

| # | Unidade | Entrega | Histórias |
|---|---|---|---|
| 01 | huddle-github-identity | Login do GitHub confirmado decide o arquivo do huddle, o script e o hook recusam o arquivo de outra pessoa, os arquivos deste repositório migrados e o texto do método atualizado | 1, 2, 3 |
## Backlog

<!-- backlog:start -->
| Unidade | Título | Estado |
|---|---|---|
| [0031-01](01-huddle-github-identity.md) | huddle-github-identity | `verified` |

1 de 1 derivada · 1 verificada · atualizado em 2026-12-17
<!-- backlog:end -->


## Lacunas

As duas foram achadas na conferência da entrega da `01`, em 2026-12-17, lendo o histórico dos huddles
do BrandMachine e do BrandBoost, e Bortoli Rafael as aprovou na conversa. O conteúdo dos huddles
existentes não se edita: a migração só troca o nome do arquivo e o `owner`.

| # | Lacuna | Destino |
|---|---|---|
| L-01 | O hook nega só `Edit`, `Write` e `MultiEdit`. No BrandMachine (commit `afa1c6f`, 2026-12-17), o arquivo do outro usuário foi renomeado por Bash (`git mv rafaelbortoli.md bortoli-rafael.md`) e absorvido; o hook do 0031 deixaria passar | Na `01`, a regra `huddle-so-pelo-dc` nega também o `Bash` cujo comando altera `<plan_root>/system/huddle/` sem ser o `dc.py`: `mv`, `git mv`, `rm`, `git rm`, `cp`, `sed -i`, `tee`, `truncate` e redirecionamento `>`/`>>` para o caminho. Leitura (`cat`, `grep`, `git log`, `git diff`, `git show`) e o próprio `dc.py` passam |
| L-02 | Em projeto em andamento, com o login já confirmado em outro projeto, o hook de abertura procura `<login>.md`, que não existe, e não avisa; o primeiro `huddle-abrir` cria `<login>.md` ao lado do arquivo antigo da pessoa (o do `user.name` em kebab-case), e o huddle se parte em dois. A migração só é proposta quando a pessoa roda `/decode-and-code:huddle` | Na `01`: (a) enquanto existir o arquivo antigo da pessoa e não existir o do login, `abrir`, `fechar` e `concluir` recusam com `ValueError` que manda rodar `huddle-migrar`, como já fazem com o arquivo único de projeto; (b) o hook de abertura, com o login confirmado, avisa que há huddle a migrar e sugere `/decode-and-code:huddle`; (c) a skill `huddle` migra com o sim da pessoa. A migração não roda sozinha: nada se grava no projeto sem o sim |

## Aprovação das unidades

Aprovadas por Bortoli Rafael (`bortolirafael`) em 2026-12-17: `0031-01`.
