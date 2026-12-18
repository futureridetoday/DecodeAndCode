---
# ── claude code — campos nativos ──────────────────────────────────────────────
name: huddle
description: |
  Conduz o huddle da pessoa da sessão: oferece dois caminhos — conversar sobre as entradas abertas, que terminam num destino, no descarte com motivo ou continuam abertas, ou revisar a memória automática do Claude. Com `registrar <texto>`, abre uma entrada nova com o destino recomendado.

  Use when a pessoa quer fazer o huddle, revisar a memória automática do Claude, ou registrar algo que continua valendo depois que o plano fechar.

  <example>
  Context: o aviso de abertura disse que o huddle está atrasado
  user: "/decode-and-code:huddle"
  commentary: oferece os dois caminhos; no das entradas, roda a pauta e conduz as abertas uma por vez, dizendo à pessoa onde cada uma ficou
  </example>

disable-model-invocation: true
user-invocable: true

allowed-tools: "Read Write Edit Glob Grep Bash(python3 \"${CLAUDE_SKILL_DIR}/dc.py\" *) Bash(python3 ${CLAUDE_SKILL_DIR}/dc.py *)"

argument-hint: "[registrar <texto>]"

model: opus
shell: bash

# ── amflow — rastreabilidade ───────────────────────────────────────────────────
type: skill
project: DecodeAndCode
author: Bortoli
created: 2026-11-15
status: draft
version: 1.3.0
updated: "2026-12-18"
scope: project
auto_load: false
tags: [decode-and-code, skill, huddle]
dependencies: []

hub_id: ""
source: local
---

# huddle

Esta skill conduz o modo `huddle` da pessoa que está na sessão — a conversa da pessoa com
Claude sobre o que continua valendo. O que o huddle é, os destinos, quem decide cada um e os dois
caminhos estão no codex: leia
`python3 "${CLAUDE_SKILL_DIR}/dc.py" codex Huddle "Triagem do huddle" Rethink`, nunca de memória. `plan_root` é o que
`python3 "${CLAUDE_SKILL_DIR}/dc.py" raiz` imprime; os scripts ficam em `${CLAUDE_SKILL_DIR}/../decode-and-code/scripts/`, e nada dali se lê, só se roda pelo `dc.py`. Cada pessoa tem o próprio arquivo, e o
`dc.py` resolve qual é pelo login confirmado: aqui só se lê e se escreve o da pessoa da sessão, e
só pelo `dc.py` — o hook recusa a edição à mão do arquivo.

Argumentos: $ARGUMENTS

## Antes de tudo — o login

`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-identidade`. Com `confirmado: <login>`, siga. Com
`proposto: <login>`, mostre o login à pessoa e pergunte se é o dela; com `não achei`, pergunte qual
é. **Só depois do sim dela na conversa** rode
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-identidade --confirmar <login>`: gravar muda a
configuração global do git deste usuário do computador. Código `1` é login fora do formato do
GitHub: traga o motivo à pessoa. Se ela já tinha huddle antes do login, pelo nome de exibição do
git, proponha `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-migrar` e rode-o com o sim.

## Sem argumento — conduzir o huddle

Depois do login, ofereça os dois caminhos pela ferramenta de perguntas — conversar sobre as
entradas, ou revisar a memória automática do Claude — e siga o que a pessoa escolher.

### Caminho 1 — conversar sobre as entradas

1. **Pauta** — `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-pauta`. Mostre as abertas, com o
   destino que cada uma trouxe, e um resumo dos commits desde o último huddle: é o que a
   conversa percorre. Se houver `## Log`, resuma-o também — comandos que reprovaram ou falharam,
   bloqueios de guardrail e os `E-XX` abertos. Um `E-XX` se resolve com
   `python3 "${CLAUDE_SKILL_DIR}/dc.py" log-resolver <E-XX> "<destino>"`, com destino `H-XX`,
   `L-XX`, `método` (defeito do próprio método: vira `M-XX`) ou `descartado: <motivo>`. Os `M-XX`
   pendentes aparecem no `## Log`: mostre-os com
   `python3 "${CLAUDE_SKILL_DIR}/dc.py" metodo-listar` e lembre a pessoa de levá-los ao repositório
   do método; quando ela disser onde os levou, rode
   `python3 "${CLAUDE_SKILL_DIR}/dc.py" metodo-levado <M-XX> "<onde>"`.
2. **Uma entrada por vez**, pela ferramenta de perguntas. Recomende o destino da entrada, que a
   pessoa pode trocar, e termine cada uma numa saída:
   - **Memória do Claude** — grave sem pedir, no diretório de memória automática que a sessão
     informa: um arquivo com `name` e `description` no frontmatter e o tipo (`user`, `feedback`,
     `project` ou `reference`) em `metadata.type`, e a linha dele no `MEMORY.md`. Informe a pessoa na hora. Sem memória automática na sessão, diga isso e proponha
     outro destino. Feche com `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-fechar <H-XX> "memória: <nome do arquivo>"`.
   - **Princípio, guideline ou guardrail** — o huddle não os grava: monte a proposta com a pessoa e
     escolha com ela a porta, o `rethink` ou um plano `rule`, que nasce pelo `decode`. Feche com
     `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-fechar <H-XX> "<princípio, guideline ou guardrail>: proposta para <rethink ou plano rule> — <a proposta numa frase>"`.
   - **Foundation** — proponha à pessoa o `rethink` ou um plano. Feche com
     `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-fechar <H-XX> "foundation: proposta para <rethink ou plano> — <a proposta numa frase>"`.
   - **`CLAUDE.md`** — mostre o texto e o lugar; **só grave depois do sim da pessoa**, no próprio
     `CLAUDE.md`. Feche com `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-fechar <H-XX> "claude-md: <onde ficou>"`.
   - **Método** — quando a entrada é sobre o próprio método, não sobre o projeto. Redija com a pessoa
     um texto genérico, sem nome de plano, módulo ou trecho do projeto; mostre-o inteiro e **só
     grave depois de ela aprovar na conversa**, com o texto no stdin:
     `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-fechar <H-XX> método < <arquivo>`, o arquivo
     escrito com `Write` fora do projeto. Código `1` não fecha a entrada: traga o motivo à pessoa.
   - **Descartar** — com o motivo escrito: `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-fechar <H-XX> "descartada: <motivo>"`.
   - **Manter** — continua aberta; nada a gravar.

   Ao fechar cada entrada, diga à pessoa, numa mensagem, o destino e o lugar. Todo destino versionado
   só se grava com o sim dela, que pode trocar o recomendado.
3. **Concluir** — `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-concluir`, que grava a data do huddle
   e apaga do log os eventos que a pauta mostrou.
4. **Relatar** o que fechou e onde cada uma ficou, o que virou proposta (e para qual porta), o que
   foi descartado e o que continua aberto.

### Caminho 2 — revisar a memória automática do Claude

1. Ache o diretório de memória automática que a sessão informa — nunca um caminho montado por você.
   Sem memória automática na sessão, ou sem memória gravada, diga isso e encerre o caminho.
2. Leia o `MEMORY.md` e cada arquivo de memória (`Glob`, `Read`) e liste cada uma com o nome, o tipo
   e a descrição. O tipo está em `metadata.type`; numa memória antiga, em `type` direto no
   frontmatter.
3. A pessoa avalia cada uma. **Só edite ou remova uma memória depois do pedido explícito dela para
   essa memória.** Editar é `Edit` no arquivo, com o `description` do frontmatter e a linha do
   `MEMORY.md` em dia; remover é apagar o arquivo e tirar a linha dele do `MEMORY.md` — cada
   edição fora do repositório passa pelo pedido de permissão do Claude Code.
4. Este caminho não cria memória nova. Relate o que ficou como estava, o que se editou e o que se
   removeu.

## `registrar <texto>`

Abra uma entrada com a pessoa como autora. Pergunte o tipo pela ferramenta de perguntas, dentro
do vocabulário fechado (`pergunta`, `divergência`, `padrão`, `revisitar` e `observação`), o destino
recomendado da resposta, dentro do vocabulário de destinos do codex, e se a entrada tem origem — um
`E-XX`, um `L-XX`, um bloqueio, um gate ou uma revisão. A origem é opcional; com ela, grave com
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-abrir <tipo> --destino <destino> --evidencia "<origem>"`,
sem ela, com `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-abrir <tipo> --destino <destino>` — o texto
no stdin nos dois. Responda com o `H-XX`. Se o texto é, na verdade, trabalho a fazer, diga à
pessoa que o lugar dele é o `fix` ou o backlog, não o huddle (codex,
seção *Triagem do huddle*).

Se o `dc.py` recusar porque o arquivo único de projeto, ou o huddle de antes do login, ainda
existe — ou se o aviso de abertura disser que há huddle a migrar —, não migre por conta própria:
proponha `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-migrar` e só o rode com o sim da pessoa.

Composição via `dc.py` — ponto de entrada único, o que o `allowed-tools` libera; rode-o do
diretório do projeto. **Rode o comando exatamente como está escrito** — sem variável de shell, sem
tirar as aspas e sem trocar o caminho —, porque a liberação de permissão casa o texto do comando.
Subcomandos: `huddle-identidade`, `huddle-pauta`, `huddle-fechar`, `huddle-concluir`, `huddle-abrir`, `huddle-migrar`,
`log-resolver`, `metodo-listar`, `metodo-levado` e `codex`.
