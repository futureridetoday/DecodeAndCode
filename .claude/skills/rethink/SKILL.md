---
# ── claude code — campos nativos ──────────────────────────────────────────────
name: rethink
description: |
  Revisa princípios, guidelines, guardrails e a foundation do projeto quando o rumo muda: cada item existente (Manter, Editar ou Arquivar), o mapa de recursos, itens novos e os planos abertos afetados, com toda escrita aprovada na conversa. Não atualiza o plugin.

  Use when a pessoa diz que o projeto mudou de rumo — objetivo, marca, público ou estratégia — e quer revisar o que o projeto definiu.

  <example>
  Context: o app trocou a marca azul por laranja e o objetivo de economizar por consciência de compra
  user: "/decode-and-code:rethink marca laranja, design divertido, objetivo: consciência das escolhas de compra"
  commentary: abre o histórico com o que mudou, reescreve o perfil, revisa os itens existentes um a um e depois sugere os novos
  </example>

disable-model-invocation: true
user-invocable: true

allowed-tools: "Read Write Edit Glob Grep Bash(python3 \"${CLAUDE_SKILL_DIR}/dc.py\" *) Bash(python3 ${CLAUDE_SKILL_DIR}/dc.py *)"

argument-hint: "[o que mudou]"

model: opus
shell: bash

# ── amflow — rastreabilidade ───────────────────────────────────────────────────
type: skill
project: DecodeAndCode
author: Claude
created: 2026-11-22
status: draft
version: 1.0.0
updated: "2026-11-22"
scope: project
auto_load: false
tags: [decode-and-code, skill, rethink]
dependencies: []

hub_id: ""
source: local
---

# rethink

Esta skill conduz o `rethink`: quando o rumo do projeto muda, a revisão de princípios, guidelines,
guardrails e da foundation, na conversa principal e com a ferramenta de perguntas.
`plan_root` é o que `python3 "${CLAUDE_SKILL_DIR}/dc.py" raiz` imprime; os scripts ficam em `${CLAUDE_SKILL_DIR}/../decode-and-code/scripts/`, e nada dali se lê, só se roda pelo `dc.py`. O que vale está no codex; leia pelo título com
`python3 "${CLAUDE_SKILL_DIR}/dc.py" codex "<Título>"`, nunca de memória: `Rethink`, `Setup`,
`Princípio`, `Guideline`, `Guardrail`, `Foundation` e `Mapa de recursos do projeto`. Antes do passo 1,
rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" explicar conversa`: as opções de cada sugestão, as duas
edições e os formatos de entrada dos comandos.

Toda escrita passa pelos comandos do `dc.py` e só acontece depois do sim da pessoa. Nunca escreva no
`CLAUDE.md` nem no `AGENTS.md`. Fale no idioma da pessoa, e escreva nele também as rules. Comando que
sai `1` volta para a pessoa com o motivo, e o fluxo continua do item em que parou.

**Toda pergunta vai pela ferramenta de perguntas, inclusive a aberta**: exemplos como opções, e o texto
livre como saída. Não encerre o turno antes do passo 5. Pergunta em prosa encerra o turno, e no turno
seguinte a liberação do `allowed-tools` não vale mais: cada comando do `dc.py` volta a pedir permissão.
Sem a ferramenta de perguntas, peça a resposta como `/decode-and-code:rethink <resposta>`, que carrega
a skill de novo.

## Passos

**0 — Pré-condições e o que mudou.** Confirme que o `rethink` é desejado agora; se não for, encerre.
Leia `<plan_root>/system/setup.md`: sem ele, ou com `completed_at` vazio, diga que o setup vem antes —
`/decode-and-code:setup` — e encerre. O que mudou vem no argumento do comando; sem argumento, pergunte
uma vez, com **Mudou o objetivo**, **Mudou o contexto** (estágio, quem mantém, dados, exposição ou custo
do erro), **Mudou a stack** e **Mudou o jeito de trabalhar** como opções, e o texto livre. Grave o JSON `{mudanca}` e passe-o a `python3 "${CLAUDE_SKILL_DIR}/dc.py" rethink-start`.

**1 — Perfil.** Rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" descobrir` e compare o `## Perfil` do
`setup.md` com o que mudou. Se o objetivo, o escopo ou a stack mudou, proponha o perfil novo, uma
pergunta por vez, e grave o JSON `{objetivo, escopo, stack, confirmacao}` com
`python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-perfil`. Se o objetivo mudou, o primeiro princípio é o
primeiro item do passo 2.

Se o `setup.md` tem `## Respostas`, pergunte quais respostas da entrevista mudaram: o texto da pergunta
mostra todas as respostas atuais, e as opções, com várias escolhas, agrupam as chaves — objetivo, medida
e qualidades; estágio e horizonte; quem mantém; dados, exposição e custo do erro. Cada resposta que
mudou se pergunta de novo com `python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-next --chave <chave>`, que
devolve as opções do catálogo mesmo para a chave já respondida, e se grava com
`python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-answer`; depois, `interview-next` até `fim` pergunta o que
a troca deixou sem resposta, como a medida de um objetivo novo. A saída lista, sob `Itens afetados:`, os itens que tinham a resposta como
premissa, com o resultado de cada um; eles vêm primeiro no passo 2, com a resposta antiga e a nova à
vista. Troca que não muda a resposta não lista nada. Se o objetivo mudou, o `setup-perfil` acompanha.

**2 — Os existentes.** Na ordem princípios → guidelines → guardrails, cada item que o `descobrir`
listou, um por vez, com o texto atual à vista e **Manter**, **Editar** ou **Arquivar**. Diga, para
cada um, o que o rumo novo muda nele, ou por que não muda.

Se o passo 1 gravou respostas e listou itens afetados, só eles vão um por vez. Os demais vêm depois
num bloco só, cada um com uma linha do que o rumo novo muda nele, e a pessoa escolhe **Manter todos**
ou nomeia os que quer abrir, que seguem um por vez. **Manter todos** grava um `mantido` por item no
`rethink-record`.

- **Manter** não escreve nada.
- **Editar** segue a conversa de uma sugestão; a versão aprovada vai pelo mesmo comando da criação
  com `--replace`, que mantém nome e lugar: `python3 "${CLAUDE_SKILL_DIR}/dc.py" criar-principio --replace`,
  `python3 "${CLAUDE_SKILL_DIR}/dc.py" criar-guideline --replace` ou
  `python3 "${CLAUDE_SKILL_DIR}/dc.py" adicionar-guardrail --replace`. Trocar o nome não é editar: é
  arquivar o antigo e criar o novo no passo 4.
- **Arquivar** pede o motivo à pessoa. Grave-o, como texto, num arquivo fora do projeto e passe-o com
  `python3 "${CLAUDE_SKILL_DIR}/dc.py" archive <principle|guideline|guardrail> <nome> < <arquivo>`.
  Antes, rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" planos-que-citam <nome>` e mostre os planos abertos
  que o citam: eles precisam de ajuste, que a pessoa decide.

**3 — A foundation.** Rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" foundation`. Se o `descobrir` não listou
nenhum recurso, mostre à pessoa o aviso que ele imprime sob *Recursos do projeto*. Proponha, uma coisa por
vez, o padrão de código novo, se o rumo o muda (`foundation-padrao`, texto no stdin), e cada recurso
que entra, muda ou sai do mapa: entra e muda pelo JSON `{nome, tipo, etapa, so_usuario, escopo, permissao}`
para `python3 "${CLAUDE_SKILL_DIR}/dc.py" foundation-recurso`; sai por
`python3 "${CLAUDE_SKILL_DIR}/dc.py" foundation-retirar <nome>`, depois de mostrar o que
`planos-que-citam <nome>` devolve.

**4 — Os novos.** Leia os arquivos do projeto e o que o `descobrir` trouxe, considere o que foi
mantido, editado e arquivado, e, antes, ofereça a escolha de *Escrever o item* — o item escrito pela pessoa se registra como
`criado`. Para receber sugestões, sugira princípios e guidelines novos, com o critério do setup e
as opções **Aprovar**, **Editar** e **Rejeitar**, uma sugestão por vez. O rethink não sugere guardrail:
guardrail novo vem só do catálogo ou escrito pela pessoa (`R-05`). Princípio respeita o teto,
contando os que ficaram. Grave o aprovado pelo comando da criação, sem `--replace`.

- **A norma do catálogo.** Leia o procedimento `norm-interview`
  (`python3 "${CLAUDE_SKILL_DIR}/dc.py" explicar entrevista`). Sem `## Respostas` no `setup.md`, ofereça a entrevista
  pela ferramenta de perguntas: com o sim, percorra `python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-next` e
  `interview-answer` até `fim`, monte os itens, mostre o `python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-review` e só
  então grave. Com respostas, rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-rules --new --check`: lista as regras
  cujo contexto vale e que ainda não estão em `setup-decididas`, com `desde` e o que cada uma evita.
  Mostre uma por vez, com **Aprovar**, **Editar** e **Rejeitar**; o guardrail com `coberta_por` vai como
  o procedimento diz.
- **Registro.** A regra do catálogo e a gerada vão para o `rethink-record` e também para
  `python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-registrar`, com as `premissas`; chave que já está no `setup.md` se registra
  de novo quando o resultado mudou, e o `setup.md` fica com a decisão atual. O JSON do `setup-registrar` é o do setup, `{chave, tipo, origem, resultado, detalhe,
  premissas}`: `detalhe` é o destino do aceito, como `gravado em <caminho>`, ou o motivo do rejeitado. A escrita pela pessoa continua gravando na hora.

- **O rejeitado volta.** Ao contrário do setup, não pule o que está em `setup-decididas`: o que foi
  rejeitado e ainda vale pode voltar. Mostre quando e por que foi rejeitado, das linhas `rejeitada` do
  `setup.md` e das `rejeitado` do `<plan_root>/system/rethink.md`.
- **O arquivado volta.** Item em `.claude/archive/` que o rumo novo faz valer de novo é sugerido com
  quando e por que foi arquivado. Volta com o mesmo nome por
  `python3 "${CLAUDE_SKILL_DIR}/dc.py" restore <principle|guideline|guardrail> <nome>`; o guardrail
  pede um par novo, o JSON `{proibido, permitido}`, porque o arquivado não guarda o antigo.

Cada decisão dos passos 2 a 4 vai para o histórico na hora, com o JSON `{camada, nome, decisao, motivo}`
para `python3 "${CLAUDE_SKILL_DIR}/dc.py" rethink-record`: `camada` é `princípio`, `guideline`,
`guardrail`, `recurso` ou `padrão de código`; `decisao` é `mantido`, `editado`, `arquivado`, `criado`,
`restaurado`, `rejeitado` ou `retirado` (do mapa); o motivo é obrigatório em `arquivado` e `retirado`.

**5 — Concluir.** Se o passo 4 mostrou o catálogo, rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" catalog-seen`. Leia o `CLAUDE.md`, o `.claude/CLAUDE.md` e o `AGENTS.md`, se existirem, e aponte à
pessoa cada trecho que contradiz o rumo novo; quem os edita é ela. Resuma o que ficou, o que mudou e o
que foi arquivado, e os planos abertos que pedem ajuste. Diga o que vai para o git: `.claude/rules/`,
`.claude/archive/`, `.claude/guardrails.json`, a foundation, o `setup.md`, se o perfil mudou, e o
`rethink.md`. Depois, o fecho do huddle como nas outras skills:
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-fecho` imprime as seções *Huddle* e *Triagem do huddle* do codex; o que ficou
aberto entra por `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-abrir <tipo> --destino <destino> --autor Claude`, com o texto
no stdin, uma chamada por entrada. A mensagem final passa por
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-lint-relatorio`, no stdin, e termina com
`entradas novas no huddle: N (H-XX, …)` — `0`, sem parênteses, quando não houve nada.

## Referência

`huddle-abrir` aceita `pergunta`, `divergência`, `padrão`, `revisitar` e `observação`; outro tipo sai
`1`.

Composição via `dc.py` — ponto de entrada único, o que o `allowed-tools` libera; rode-o do diretório do
projeto. **Rode o comando exatamente como está escrito** — sem variável de shell, sem tirar as aspas e sem
trocar o caminho —, porque a liberação de permissão casa o texto do comando. Subcomandos: `codex`,
`explicar`, `descobrir`, `setup-perfil`, `setup-decididas`, `rethink-start`, `rethink-record`,
`interview-next`, `interview-answer`, `interview-rules`, `interview-review`, `catalog-seen`, `setup-registrar`, `criar-principio`, `criar-guideline`, `adicionar-guardrail`, `archive`, `restore`, `planos-que-citam`,
`foundation`, `foundation-padrao`, `foundation-recurso`, `foundation-retirar`, `huddle-fecho`,
`huddle-abrir` e `huddle-lint-relatorio`.
