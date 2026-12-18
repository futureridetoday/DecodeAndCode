---
# ── claude code — campos nativos ──────────────────────────────────────────────
name: setup
description: |
  Conduz o primeiro uso do método no projeto: pré-condições, perfil, princípios, guidelines, guardrails, huddle e o princípio Decode → Code, uma sugestão por vez, com toda escrita aprovada na conversa.

  Use when a pessoa instala o método num projeto, ou quando o aviso de abertura diz que o setup está pendente.

  <example>
  Context: o aviso de abertura disse que o setup do projeto está pendente
  user: "/decode-and-code:setup"
  commentary: confirma que o setup é desejado agora e percorre as etapas 0 a 9, e só depois da revisão grava cada item pelo dc.py
  </example>

disable-model-invocation: false
user-invocable: true

allowed-tools: "Read Write Edit Glob Grep Bash(python3 \"${CLAUDE_SKILL_DIR}/dc.py\" *) Bash(python3 ${CLAUDE_SKILL_DIR}/dc.py *)"

model: opus
shell: bash

# ── amflow — rastreabilidade ───────────────────────────────────────────────────
type: skill
project: DecodeAndCode
author: Claude
created: 2026-11-16
status: draft
version: 1.3.0
updated: "2026-12-03"
scope: project
auto_load: false
tags: [decode-and-code, skill, setup]
dependencies: []

hub_id: ""
source: local
---

# setup

Esta skill conduz o modo `setup`: o primeiro uso do método no projeto, na conversa principal e com a
ferramenta de perguntas. `plan_root` é o que `python3 "${CLAUDE_SKILL_DIR}/dc.py" raiz` imprime; os scripts ficam em `${CLAUDE_SKILL_DIR}/../decode-and-code/scripts/`, e nada dali se lê, só se roda pelo `dc.py`. O que vale está no codex; leia pelo
título com `python3 "${CLAUDE_SKILL_DIR}/dc.py" codex "<Título>"`, nunca de memória: `Setup`,
`Entrevista`, `Princípio`, `Guideline`, `Guardrail`, `Foundation`, `Padrão de código`, `Huddle`,
`Recurso do projeto` e, por fim, `Mapa de recursos do projeto`.

Toda escrita passa pelos comandos do `dc.py` e só acontece depois do sim da pessoa, na etapa 8. Nunca escreva no
`CLAUDE.md` nem no `AGENTS.md`, e não grave o que eles já dizem. Fale no idioma da pessoa, e escreva
nele também o que gravar. Comando que sai `1` volta para a pessoa com o motivo, e o fluxo continua da
sugestão em que parou.

**Toda pergunta vai pela ferramenta de perguntas, inclusive a aberta**: exemplos como opções, e o texto
livre como saída. O que a pessoa precisa ler para responder vai no texto da pergunta. Não encerre o turno antes da etapa 9. Pergunta em prosa encerra o turno, e no turno
seguinte a liberação do `allowed-tools` não vale mais: cada comando do `dc.py` volta a pedir permissão.
Sem a ferramenta de perguntas, peça a resposta como `/decode-and-code:setup <resposta>`, que carrega
a skill de novo.

Antes da etapa 1, rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" explicar conversa`: as opções de cada
sugestão, as duas edições e os formatos de entrada dos comandos — *JSON pelo stdin*, *Padrões de
`paths`* e *Formato do guardrail* — estão lá, e esta skill não os repete.

## Etapas

**Migração, antes de tudo.** Rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" migrar`. Se ele listar o que o
método anterior gravou no projeto, conduza cada item com o sim da pessoa: a cópia da norma, por
`python3 "${CLAUDE_SKILL_DIR}/dc.py" migrar --aplicar norma`; o esqueleto antigo do huddle, por
`python3 "${CLAUDE_SKILL_DIR}/dc.py" migrar --aplicar huddle`. Os planos listados não se tocam: diga
que cada um se atualiza quando voltar à revisão, ao derive ou ao code. Com o setup já concluído
(`completed_at` em `<plan_root>/system/setup.md`), a skill encerra aqui.

**0 — Pré-condições.** Confirme que o setup é desejado agora; se não for, encerre. Proponha
`python3 "${CLAUDE_SKILL_DIR}/dc.py" bootstrap`: ele cria só o que falta e nunca sobrescreve. Depois rode
`python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-escopo`. A saída tem duas linhas: `habilitado` diz se o plugin
está em `enabledPlugins` do `.claude/settings.json` (`true`, `false` ou `ausente`), e `marketplace`, se o
marketplace está em `extraKnownMarketplaces`. `habilitado: false` é escolha do projeto, que o setup não
troca. Com `habilitado: ausente` ou `marketplace: false`, proponha
`python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-escopo --aplicar`, que acrescenta só o que falta, e aplique com
o sim. Explique que a habilitação commitada não baixa o plugin: cada pessoa o instala uma vez por clone.

**1 — Objetivo e perfil.** Rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-iniciar` e
`python3 "${CLAUDE_SKILL_DIR}/dc.py" descobrir`. O `descobrir` já traz o começo de cada arquivo, dentro de
uma cerca; não os releia. Objetivo e medida de sucesso vêm de `python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-next --only-goal`,
repetido com `python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-answer` até `fim`. Escopo e stack só se perguntam quando o inventário
não os mostra, uma pergunta por vez, com sugestões tiradas dele e o texto livre como saída. Junte as
respostas numa frase de objetivo, confirme-a com a pessoa e grave o JSON `{objetivo, escopo, stack,
confirmacao}` em arquivo, como descrito em *JSON pelo stdin*, para `python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-perfil`.

**2 — Huddle.** Primeiro o login do GitHub da pessoa:
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-identidade`. Com `proposto: <login>`, mostre-o e
pergunte se é o dela; com `não achei`, pergunte qual é; e só com o sim dela na conversa rode
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-identidade --confirmar <login>`, que grava na
configuração global do git. Com `confirmado: <login>`, siga. Depois, se o projeto tem o arquivo
único antigo ou o huddle dela pelo nome de exibição do git, proponha
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-migrar` e rode-o com o sim; senão rode
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-iniciar`, ou apenas explique se o arquivo da pessoa já existe.
Explique o huddle no texto da pergunta da rota, a partir da seção do codex, em poucas frases, e diga que as dúvidas que aparecerem
daqui em diante vão para ele.

**3 — Rota.** Rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" explicar entrevista`: as duas rotas, a forma da pergunta, as regras da troca, o
ciclo e a revisão estão lá, e esta skill não os repete. A pessoa escolhe **Responder perguntas** ou
**Escrever eu mesma**; a escrita fica disponível a qualquer momento.

**4 — Contexto, qualidades e trocas,** só em quem responde. `python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-next` e
`python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-answer`, uma pergunta por vez, até `fim`. Num projeto em andamento, antes de cada faceta leia a seção
*Sinais das facetas* do `descobrir` e proponha a resposta como hipótese, citando o sinal (por exemplo, "três autores
no git: quem mantém é um time?"); a pessoa confirma ou corrige, e a resposta confirmada se grava com origem
`código`. Horizonte e custo do erro sempre se perguntam. Primeiro vêm as
facetas do contexto — estágio, horizonte, quem mantém, dados, exposição e custo do erro —, só as que
decidem alguma regra ainda em aberto; depois as qualidades e as trocas. A faceta se pergunta como
qualquer outra: a skill traduz o texto do catálogo, e `dados` aceita mais de uma opção. Resposta que o
comando recusa volta à pessoa com o motivo. Com `ciclo` no lugar de `fim`, mostre o ciclo e peça que a
pessoa mude uma das trocas.

**5 — Princípios,** para o pacote, sem gravar. Rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-decididas` e conte os princípios que já
existem; o teto da seção `Princípio` conta com eles. Quem responde recebe um princípio do objetivo e um
por troca, cada um com enunciado, teste, origem `gerada` e as premissas; quem escolheu escrever usa
*Escrever o item*, com origem `pessoa`. O que o `CLAUDE.md` ou o `.claude/CLAUDE.md` já afirma se
registra como `existente`, sem gravar. Cada princípio mostra o resultado do teste de equipe competente
da seção `Princípio`, como ele é; no que não passa, a pessoa escolhe entre **Manter como princípio**, o
padrão, e **Levar a guideline**, na etapa 6.

**6 — Foundation, guidelines e guardrails,** para o pacote, sem gravar. Uma coisa por vez, com as
opções de item novo; no começo de guidelines e de guardrails, ofereça a escolha de *Escrever o item*.

- o **padrão de código**: tirado dos linters e da configuração que o `descobrir` mostrou, em poucas
  linhas; quando um recurso do projeto já o guarda, a frase que nomeia esse recurso.
- cada **recurso** de *Recursos do projeto* do `descobrir` — se a seção vem `(nenhum)`, mostre à pessoa o
  aviso que o `descobrir` imprime ali —, com a etapa em que entra, se só a pessoa o chama, o escopo
  (projeto ou pessoal) e se Claude pode chamá-lo sem perguntar (a permissão de uso, que só a pessoa dá).
  `tipo` é `skill`, `command`, `agent`, `mcp`, `instrução` ou `outro`; `etapa`, `decode`, `revisão`,
  `derive`, `code` ou `fora do workflow`; `escopo`, `projeto` ou `pessoal`; os outros dois, `sim` ou `não`.
- as **guidelines**: rode `python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-rules --check` e leia o procedimento
  `norm-interview` (`python3 "${CLAUDE_SKILL_DIR}/dc.py" explicar entrevista`). As regras em `entra` vão
  ao pacote como estão, com origem `catálogo`, as `premissas` que o comando trouxe e o `evita`, que a
  pessoa lê na revisão; as `sugerida` se oferecem uma por vez, com **Aprovar** ou **Rejeitar**. A
  `proposta` do catálogo vale como está; sem `paths`, proponha os caminhos a partir do `descobrir`, e a
  pessoa os vê na revisão; caminho que ainda não existe se grava `aguardando`. Para o que nenhuma regra
  do catálogo alcança, proponha uma guideline `gerada`, que cita a resposta da pessoa, inclusive a do
  Outro, nas `premissas`; ela fica só no projeto. Regra que já está em `setup-decididas` não volta. A regra com `conferida: true` e `total` acima de zero
  está violada pelo código: mostre à pessoa o `total` e as `ocorrencias` (`arquivo:linha`), nunca o trecho, e peça
  a decisão pela ferramenta de perguntas: **Adotar com plano de correção** ou **Descartar**. A primeira põe a regra
  no pacote, e o `detalhe` do `setup-registrar` leva "correção pendente: N ocorrências", ou "1 ocorrência" quando é uma só; a segunda se registra
  como `rejeitada`, com o motivo. A regra com `conferida: false` não se confere sozinha: diga isso à pessoa. O que
  o `CLAUDE.md` ou um linter já impõe não vira guideline. Um recurso do mapa ligado a caminhos pode ser
  nomeado pela guideline daqueles caminhos: `paths` onde ele vale, e corpo que começa por um título e
  diz qual recurso usar, como `# Interface` e "Componente novo em `src/components/` passa pela skill
  `ui-builder` do projeto". O título é o que o `derive` cita na unidade. Agent não entra: o `code` roda
  em subagente, que não cria outro.
- os **guardrails**: nascem de decisão explícita do time que desvia do padrão da stack, e barram o que
  uma escrita contém, por regex — pergunte pelas decisões e procure-as no inventário. Os do catálogo
  (`tipo: guardrail` no `interview-rules`) entram com origem `catálogo`, na forma do
  `adicionar-guardrail`, que prova o par proibido e permitido ao gravar. Guardrail nunca é gerado.

O que já está em `setup-decididas` não volta, e o que está em `existentes` no `descobrir` se registra
como `existente`. Cada item entra no pacote com nome, tipo, origem, premissas e a proposta inteira.

**7 — Revisão.** Grave o pacote, `{itens: [{nome, tipo, origem, premissas, evita, proposta}]}`, em
arquivo no scratchpad, na ordem princípios, foundation, guidelines e guardrails, e rode
`python3 "${CLAUDE_SKILL_DIR}/dc.py" interview-review < <arquivo>`. Ponha a saída inteira no texto da pergunta, sem
resumir: a pessoa não vê a saída do comando, a mensagem longa no meio do turno pode não chegar a ela, e o
sim vale para o que ela leu. As opções são **Aprovar tudo**, **Rever item a item** e **Mudar uma resposta**. Mudar uma resposta volta à etapa 4, e os itens que dependiam dela se
refazem. Se o objetivo mudou, o `setup-perfil` roda de novo com a frase nova, e o `## Perfil` acompanha o
`## Respostas`. Saída `1` volta à pessoa com o motivo.

**8 — Gravação,** só depois do sim, nesta ordem, um comando por item e `python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-registrar` logo
depois de cada um, com as premissas:

1. princípios: o JSON `{nome, enunciado, teste}` para `python3 "${CLAUDE_SKILL_DIR}/dc.py" criar-principio`; registre com
   `tipo: princípio`.
2. foundation: texto no stdin de `python3 "${CLAUDE_SKILL_DIR}/dc.py" foundation-padrao`, registrado com `tipo: padrão de código`; e o
   JSON `{nome, tipo, etapa, so_usuario, escopo, permissao}` de cada recurso para
   `python3 "${CLAUDE_SKILL_DIR}/dc.py" foundation-recurso`, registrado com `tipo: recurso`.
3. guidelines: o JSON `{nome, descricao, paths, corpo}` para `python3 "${CLAUDE_SKILL_DIR}/dc.py" criar-guideline` (com
   `aguardando: true` se o caminho ainda não existe). Regra do catálogo e gerada, com `premissas`.
4. guardrails: o JSON `{regra, proibido, permitido}` para `python3 "${CLAUDE_SKILL_DIR}/dc.py" adicionar-guardrail`.

Item que o comando recusa, ou que esbarra num guardrail, volta à pessoa com o motivo antes de mudar: o
sim vale para o texto que ela viu. Item rejeitado se registra na hora, na revisão: registro não é
norma.

O JSON de `python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-registrar` é `{chave, tipo, origem, resultado, detalhe}`, mais `premissas` nas
origens `gerada` e `catálogo`, em vocabulário fechado — valor fora dele sai `1`: `tipo` é `guideline`,
`guardrail`, `princípio`, `padrão de código` ou `recurso`; `origem` é `stack`, `decisão do time`,
`existente`, `proposto`, `pessoa`, `gerada`, `catálogo` ou `arquivo <caminho>`; `resultado` é `aceita`,
`rejeitada` ou `existente`. Sugestão editada e depois aprovada é `aceita`.

**9 — Concluir.** Liste as regras registradas com "correção pendente" e recomende um `decode` para cada uma:
o setup não cria plano. Explique o método em poucas frases a partir de
`python3 "${CLAUDE_SKILL_DIR}/dc.py" explicar`, sem texto próprio que possa divergir, e rode
`python3 "${CLAUDE_SKILL_DIR}/dc.py" catalog-seen`, que grava em `## Respostas` a versão do catálogo que a
pessoa viu, e `python3 "${CLAUDE_SKILL_DIR}/dc.py" setup-concluir`. Diga o que vai para o git:
`.claude/settings.json`, `.claude/rules/`, `.claude/guardrails.json`, o que o bootstrap criou em
`<plan_root>/`, a foundation, o `setup.md` e o arquivo de huddle da pessoa. E diga o que é pessoal:
`.claude/settings.local.json` guarda as permissões que a pessoa concedeu e não vai para o git — o setup
não escreve no `.gitignore`, então cabe a ela. Depois, o fecho do huddle como nas outras skills:
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-fecho` imprime as seções *Huddle* e *Triagem do huddle* do codex; o que ficou aberto
entra por `python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-abrir <tipo> --destino <destino> --autor Claude`, com o texto no
stdin, uma chamada por entrada. A mensagem final passa por
`python3 "${CLAUDE_SKILL_DIR}/dc.py" huddle-lint-relatorio`, no stdin, e termina com
`entradas novas no huddle: N (H-XX, …)` — `0`, sem parênteses, quando não houve nada.

## Referência

### Tipos do huddle

`huddle-abrir` aceita `pergunta`, `divergência`, `padrão`, `revisitar` e `observação`; outro tipo
(`contorno`, por exemplo) sai `1`.

Composição via `dc.py` — ponto de entrada único, o que o `allowed-tools` libera; rode-o do diretório do
projeto. **Rode o comando exatamente como está escrito** — sem variável de shell, sem tirar as aspas e sem
trocar o caminho —, porque a liberação de permissão casa o texto do comando. Subcomandos: `codex`,
`migrar`, `bootstrap`, `setup-escopo`, `setup-iniciar`, `descobrir`, `setup-perfil`, `setup-decididas`,
`interview-next`, `interview-answer`, `interview-rules`, `interview-review`, `catalog-seen`, `setup-registrar`, `criar-principio`, `foundation-padrao`, `foundation-recurso`, `criar-guideline`,
`adicionar-guardrail`, `huddle-identidade`, `huddle-migrar`, `huddle-iniciar`, `explicar`, `setup-concluir`, `huddle-fecho`,
`huddle-abrir` e `huddle-lint-relatorio`.
