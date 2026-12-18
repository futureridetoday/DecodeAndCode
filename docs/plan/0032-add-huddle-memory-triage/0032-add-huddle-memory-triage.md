---
plan_id: "0032"
status: approved
plan_type: feature
format_version: 2
plan_size: médio
approved_by: Bortoli Rafael
approved_at: 2026-12-18
---

# O huddle como ponto entre o chat e a memória do projeto

> Nasce do problema 2 do huddle, trazido pelo usuário em 2026-12-17: em todos os projetos com a
> última versão do DC, Claude errou ao identificar o que entra no huddle. Triagem e destinos
> conversados com o usuário em 2026-12-17 e 2026-12-18.

## Objetivo

Fazer do huddle o ponto entre o chat e a memória do projeto: ele recebe só o que continua valendo
depois que o plano fecha, informa o destino de cada entrada resolvida e deixa o usuário revisar a
memória do Claude sobre o projeto.

## Proposta

### Problema e de quem é

Nos três projetos com a versão atual do DC, o huddle virou depósito do desenvolvimento em andamento:

- **BrandMachine:** 6 de 12 entradas eram trabalho do plano em execução. H-04, H-05 e H-06 eram
  decisões de plano; H-09 virou a lacuna L-03; H-10 era foundation; H-11 lista nove decisões de
  implementação da 0001-02. O projeto escreveu uma regra local, `huddle-triage.md`, que declara
  prevalecer sobre o codex.
- **BrandBoost:** 16 de 28 entradas abertas começam pelo id de uma unidade ou de um plano. H-24
  ("vira plano chore") e H-25 ("rever as skills") são backlog.
- **DecodeAndCode:** H-35, H-37 e H-38 são defeitos e H-36 é pendência; o destino certo era `fix`
  ou o backlog.

O problema é de quem usa o DC. O huddle cheio do que já tinha dono esconde o que de fato está
mudando no entendimento do projeto, e a conversa sobre ele vira triagem de trabalho atrasado.

Um segundo problema, de natureza parecida: a memória do Claude sobre o projeto envelhece sem
ninguém ver. Já houve caso de uma orientação ser substituída no projeto e a versão antiga continuar
sendo usada, dias depois, a partir da memória.

### Causas no método

1. **Os cinco gatilhos do codex descrevem eventos do trabalho, não aprendizado.** "Decidiu
   sozinho", "duas fontes discordam", "contornou em vez de corrigir", "rejeitou alternativa" e "o
   usuário o corrigiu" acontecem o tempo todo durante uma unidade.
2. **A skill `code` manda achado fora do escopo para o huddle.** Está em
   `.claude/skills/code/SKILL.md:83`: "achado fora do escopo vira entrada no huddle".
3. **O huddle é o lugar de menor atrito.** Basta um comando, sem precisar decidir onde a coisa
   pertence. Ao mesmo tempo, o fecho obrigatório (`entradas novas no huddle: N`) dá ao huddle o ar
   de lugar padrão para anotar.
4. **O huddle não tem caminho para a memória do Claude.** O que ele grava ali fica fora da vista do
   usuário.

### Hipótese e sinal

**Hipótese:** se a triagem classificar pela durabilidade da resposta, e não pelo evento que gerou a
dúvida, e se toda entrada precisar declarar para onde a resposta vai, o huddle deixa de receber
trabalho do plano em execução. Com isso, ele passa a mostrar como a memória do projeto se forma.

**Sinal:** nos próximos planos de qualquer projeto com a versão nova, nenhuma entrada nova é
lacuna, decisão do plano em execução, defeito ou pendência. Confere-se lendo as entradas abertas
depois de cada plano. Ponto de verificação: depois de dois planos fechados no BrandMachine ou no
BrandBoost.

### Solução conceitual

**1. O que o huddle é.** O huddle é o ponto intermediário entre o que acontece no chat e a memória
escrita do projeto. Quem aprende não é o Claude, é o projeto: o que se resolve vira registro que os
agentes leem. O usuário acompanha pelo huddle como essa memória evolui.

**2. A triagem: o que entra e o que não entra.** Ela substitui os cinco gatilhos e se aplica em
ordem; o primeiro passo que casa decide.

| # | A dúvida ou o achado | Vai para |
|---|---|---|
| 1 | Trabalho identificado: defeito, pendência, ideia de feature | `fix` ou backlog, nunca o huddle |
| 2 | **O que fazer**, dentro do escopo do plano em execução | Pergunta ao usuário na hora; sem resposta, lacuna `L-XX` ou decisão em aberto no plano |
| 3 | **Como fazer**, parcialmente no plano em execução ou com relação direta com ele | Como no 2; decisão de implementação dentro do critério de aceite vai ao relatório da entrega |
| 4 | **Como fazer** fora do plano em execução, sem relação direta com ele | Huddle |
| 5 | **Por quê**, ou a motivação | Huddle; se for sobre uma decisão do plano em execução, os passos 2 e 3 já a pegaram |
| 6 | Resposta que é input para a memória do Claude sobre o projeto, para a foundation, para as normas, para o CLAUDE.md, para o método ou para orientar o planejamento de features futuras | Huddle |

- **O teste de fundo dos passos 4 a 6:** a resposta continua valendo depois que o plano fechar? Se
  sim, é huddle. Se só serve até o plano fechar, é do plano.
- **A fronteira do passo 6:** uma ideia de feature é backlog (passo 1). Um aprendizado que muda como
  se planejam features neste projeto é huddle.
- **Continuam no huddle**, porque passam no teste: o ponto de verificação de uma hipótese depois que
  o plano fecha, e a correção do usuário sobre o modo de trabalhar.

**3. Toda entrada declara o destino recomendado.** O `huddle-abrir` passa a exigir o destino
provável da resposta, de um vocabulário fechado: memória do Claude, foundation, princípio,
guideline, guardrail, CLAUDE.md e método. Sem destino, o script recusa a entrada. O destino é a
recomendação do Claude; quem decide no fim é dito no item 5. Os cinco tipos de entrada (`pergunta`,
`divergência`, `padrão`, `revisitar`, `observação`) não mudam.

**4. O huddle tem dois caminhos.** Ao começar o huddle, o usuário escolhe um deles.

- **Caminho 1: conversar sobre as entradas.**
  - As entradas abertas são conversadas uma por vez.
  - Cada uma termina gravada num destino, descartada com motivo, ou continua aberta.
  - Ao fechar uma entrada, o Claude informa o usuário, explicitamente, em que ela virou e onde
    ficou. Por exemplo: "virou a guideline X em `.claude/rules/…`", "entrou na foundation, seção
    Y", "gravei na memória do Claude sobre o projeto" ou "descartada, por este motivo".
  - O usuário nunca sai de uma entrada sem saber o destino do que conversaram.
- **Caminho 2: revisar a memória do Claude sobre o projeto.**
  - O Claude lista as memórias gravadas sobre o projeto em execução.
  - O usuário avalia cada uma e pode pedir para editar ou remover.
  - O Claude só altera ou remove depois do pedido.
  - Esse caminho só avalia e corrige o que já está gravado, não cria memória nova. Ele existe porque
    essa memória envelhece fora da vista do usuário.

**5. Quem decide o destino.**

| Destino | Quem decide |
|---|---|
| Memória do Claude sobre o projeto | O Claude, se julgar pertinente. Ele grava e informa o usuário na hora; não pede aprovação. O usuário a controla pelo caminho 2. |
| Foundation, princípio, guideline, guardrail, CLAUDE.md | O usuário. O Claude recomenda, e o usuário aprova ou troca; por exemplo, recomendado como guideline, gravado como princípio. |
| Feedback ao método DC | O usuário, com a mesma regra. |
| Descarte | O Claude ou o usuário, sempre com motivo, informado ao usuário. |

Princípio, guideline e guardrail são as normas do projeto, as mesmas que o setup gera e o `rethink`
revisa (`.claude/rules/` e `.claude/guardrails.json`). Feedback ao método é quando a entrada mostra
um problema do próprio decode-and-code.

**6. Saídas de uma entrada.** "Decisão" deixa de ser uma saída solta. Uma entrada resolvida termina
num dos destinos do item 3, no descarte com motivo, ou continua aberta.

**7. O fecho continua.** A linha `entradas novas no huddle: N` fica como está. O texto do codex que
o `huddle-fecho` imprime passa a trazer a triagem, e zero entradas é o resultado normal de uma
etapa.

### Onde muda

- **Codex, seção *Huddle*** (`concepts.md`): o propósito, a triagem, o destino, os dois caminhos,
  quem decide e as saídas. É a fonte única; as skills apontam para ela, sem copiar.
- **`.claude/skills/code/SKILL.md:83`:** achado fora do escopo vai para o backlog ou para `fix`,
  pelo passo 1.
- **`huddle.py` e `dc.py`:** o destino obrigatório no `huddle-abrir` e no formato da entrada nova,
  com teste.
- **Skill `huddle`:** os dois caminhos, o fechamento de cada entrada com o destino informado, e a
  revisão da memória.
- **`docs/guide/huddle.md`:** o que entra, o que não entra, os dois caminhos e quem decide cada
  destino.

### Fontes técnicas

- A memória do Claude Code: onde fica e como se lê e se edita
  (`~/.claude/projects/<projeto>/memory/`, com o índice `MEMORY.md`). Confere-se na documentação do
  Claude Code, em code.claude.com, durante a revisão.
- A regra local `huddle-triage.md` do BrandMachine, lida como rascunho de triagem. Não é copiada.

### Apetite

Médio. São mais de cinco arquivos e um script com teste, sem skill nova e sem artefato novo. O porte
final é da revisão.

### Riscos

- **Concorrência com o 0031.** Ele mexe na mesma seção do codex (a linha da identidade), na skill
  `huddle` e nos guias `huddle.md` e `install.md`. A revisão ordena os dois, e este plano entra
  depois do merge do 0031.
- **Entradas antigas sem destino.** Os huddles existentes não se editam. O lint aceita as entradas
  antigas sem destino, e a exigência vale só para as novas.
- **A triagem continua sendo julgamento.** A fronteira entre "relação direta com o plano" e "fora
  dele" depende do Claude. O destino obrigatório e a informação ao usuário em cada fechamento
  reduzem o dano, mas não o eliminam.
- **A memória do Claude é por máquina.** Ela não é versionada e outro agente não a lê. Por isso fica
  a critério do Claude e é revisável pelo caminho 2. O que tem de valer para qualquer agente vai a um
  destino versionado, com a aprovação do usuário.
- **O caminho 2 mexe fora do repositório.** A edição e a remoção de memória acontecem só a pedido
  explícito do usuário.

### Fora do escopo

- Editar ou migrar os huddles existentes, aqui ou nos outros projetos.
- Alterar o BrandMachine ou o BrandBoost. Remover a regra local `huddle-triage.md` é decisão daquele
  projeto.
- Mudar o vocabulário dos cinco tipos de entrada.
- Criar memória nova pelo caminho 2.

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `huddle` | skill | os dois caminhos e o fechamento com destino |
| `code` | skill | o achado fora do escopo vai para o backlog ou para `fix` |
| `dc.py` (`huddle-abrir`, `huddle-fecho`) | script | o destino obrigatório; o fecho imprime a triagem nova |

## Gates

- **A, necessidade real: passa.** O problema é de quem usa o DC agora, medido em três projetos: 6 de
  12 entradas no BrandMachine, 16 de 28 no BrandBoost e 4 aqui. O sinal é mensurável: zero entradas
  de trabalho do plano nos próximos planos. A revisão da memória tem um caso relatado pelo usuário.
- **B, mínimo viável: passa.** É a menor versão que resolve: uma regra no codex, um campo
  obrigatório num script que já existe e um caminho a mais numa skill que já existe, sem skill nova.
  O B cortou:
  - o lint que recusaria entradas começando com id de unidade ou de plano (o destino obrigatório
    cobre o mesmo caso com menos heurística);
  - a migração das entradas antigas;
  - a mudança no formato da linha do fecho;
  - a criação de memória pelo caminho 2.

## Aprovação da proposta

Aprovada por Bortoli Rafael em 2026-12-18.

## Histórias

1. **Como usuário do DC, quero que Claude registre no huddle só o que continua valendo depois que o
   plano fecha, para que o huddle mostre como a memória do projeto se forma.**
   - A seção *Huddle* do codex traz o propósito, a triagem em seis passos com o teste de fundo e a
     fronteira do passo 6, quem decide cada destino e as saídas de uma entrada; os cinco gatilhos
     saem dela.
   - `dc.py huddle-fecho` imprime a triagem.
   - A seção *Code* do codex e a skill `code` mandam o achado fora do escopo para `fix` ou para o
     backlog do projeto, nunca para o huddle.
   - `docs/guide/huddle.md` diz o que entra, o que não entra, os dois caminhos e quem decide cada
     destino; nenhum texto do guia diz mais "Claude registra quando decidiu sozinho".
   - O lint de repetição passa: nenhuma skill copia o texto novo do codex.
2. **Como usuário do DC, quero que toda entrada nova declare o destino recomendado, para saber desde
   a abertura para onde a resposta vai.**
   - `huddle-abrir` sem `--destino`, ou com destino fora do vocabulário fechado, sai com código 1,
     diz o vocabulário e não grava nada.
   - Com destino válido, o corpo da entrada termina na linha `Destino: <valor>`, antes da linha
     `Evidência:` quando há evidência, e a pauta mostra essa linha.
   - O lint do arquivo de huddle aceita entrada sem `Destino:` e reprova `Destino:` fora do
     vocabulário.
   - As skills que fecham a etapa com o huddle (`decode`, `review-plan`, `derive`, `code`,
     `diagnose`, `setup`, `rethink`) e o `registrar` da `huddle` chamam `huddle-abrir` com
     `--destino`.
3. **Como usuário do DC, quero sair de cada entrada do huddle sabendo em que ela virou e onde
   ficou, para acompanhar a memória do projeto sem abrir arquivo.**
   - Ao começar, a skill `huddle` oferece os dois caminhos e segue o escolhido.
   - No caminho 1, cada entrada fechada termina numa mensagem ao usuário com o destino e o lugar, e
     a linha de `## Fechadas` grava `<destino>: <onde ficou>` ou `descartada: <motivo>`.
   - Foundation, princípio, guideline, guardrail, CLAUDE.md e método só se gravam com o sim do
     usuário, que pode trocar o destino recomendado; a memória do Claude se grava sem pedir, e o
     usuário é informado na hora.
4. **Como usuário do DC, quero revisar a memória do Claude sobre o projeto, para que uma orientação
   substituída não continue valendo a partir dela.**
   - No caminho 2, a skill `huddle` lista cada memória do projeto com o nome, o tipo e a descrição.
   - Edita ou remove uma memória só depois do pedido explícito do usuário para ela; remover tira
     também a linha do `MEMORY.md`.
   - Não cria memória nova.
   - Sem memória automática na sessão, ou sem memória gravada, diz isso e encerra o caminho.

## Independência

Um plano, não dois. A triagem e o destino obrigatório (histórias 1 e 2) e o fechamento informado
(história 3) são úteis sem a revisão da memória (história 4), mas o destino "memória do Claude" só é
aceitável com ela: Claude grava ali sem pedir aprovação, e o controle do usuário sobre o que foi
gravado é o caminho 2 (proposta, item 5). Entregar a triagem sem o caminho 2 deixaria um destino
que ninguém revisa; o caminho 2 sozinho resolve só o segundo problema. As partes servem ao mesmo
objetivo, e o B já cortou o que era separável.

**Concorrência com o 0031** (`add-huddle-github-identity`, em desenvolvimento, entrega aprovada no
branch `claude/0031-huddle-github-identity-3ed4e0` e ainda fora do `dev`). Os dois mudam o huddle,
mas não o mesmo comportamento: o 0031 muda de quem é o arquivo (o login do GitHub, o dono, o hook
que nega a escrita à mão); este muda o que entra e como uma entrada fecha. Os arquivos se cruzam:
`codex/concepts.md` (seção *Huddle*), `huddle.py` (`abrir`, o esqueleto), `dc.py`
(`_huddle_abrir`), `test_dc.py`, `test_huddle.py`, as skills `huddle` e `setup` e
`docs/guide/huddle.md`. Por isso este plano se revisa e se aprova agora, e o derive e o code só
começam depois do merge do 0031 no `dev` (`D-09`). No `_inbox`, `add-judgment-protocol` e
`apply-plugin-review` não tocam a triagem nem o `huddle-abrir`.

## Decisões e riscos

- **D-01 — Vocabulário do destino.** `memória`, `foundation`, `princípio`, `guideline`,
  `guardrail`, `claude-md` e `método`, numa constante `DESTINOS` do `huddle.py`, ao lado de
  `TIPOS`. O descarte não é destino de abertura: é uma saída do fechamento.
- **D-02 — Onde o destino fica.** Flag `--destino` no `huddle-abrir`. O argparse a deixa opcional,
  e o handler recusa a ausência com código 1 e o vocabulário, como já faz com tipo e evidência fora
  do vocabulário: a recusa é do script, não do argparse (código 2). No arquivo, a linha
  `Destino: <valor>` fecha o corpo, antes da `Evidência:`, para a pauta continuar mostrando a
  primeira linha do texto (plano 0019, `D-07`).
- **D-03 — Entradas e arquivos antigos.** O lint aceita entrada sem `Destino:`; só a abertura o
  exige. O esqueleto de arquivo novo troca "uma decisão de plano" pelos destinos novos; o texto
  atual do esqueleto **não** entra em `ESQUELETO_ANTERIOR`, para que a migração do setup não
  reescreva os huddles existentes (*Fora do escopo*).
- **D-04 — O fechamento continua texto livre.** `huddle-fechar` não ganha checagem de prefixo: a
  skill grava `<destino>: <onde ficou>` ou `descartada: <motivo>`, e o destino `método` segue o
  fluxo do plano 0019. O fechamento acontece com o usuário presente, que ouve o destino (proposta,
  item 4), e o B cortou a heurística no script.
- **D-05 — Como cada destino se grava no caminho 1.**
  - *Memória do Claude:* Claude grava o arquivo no diretório da memória automática da sessão e
    informa o usuário.
  - *Princípio, guideline e guardrail:* pelas portas que já existem, o `rethink` ou um plano `rule`
    (codex, *Rethink*); a entrada fecha com a porta escolhida, como hoje.
  - *Foundation:* pelo `rethink` ou por um plano, que são quem a muda (codex, *Foundation*).
  - *CLAUDE.md:* Claude mostra o texto e grava depois do sim, no próprio huddle. Nenhuma porta do
    método governa o `CLAUDE.md`, e um plano para uma linha dele não passa no gate B.
  - *Método:* `huddle-fechar <H-XX> método`, como hoje.
- **D-06 — A memória do Claude Code.** Conferida em `code.claude.com/docs/en/memory`, em
  2026-12-18: fica em `~/.claude/projects/<projeto>/memory/`, com `<projeto>` derivado do
  repositório git, e as worktrees do mesmo repositório dividem o diretório; `MEMORY.md` é o índice,
  uma linha por memória, e só as primeiras 200 linhas ou 25 KB carregam na abertura; cada memória é
  um arquivo, lido sob demanda, com o tipo (`user`, `feedback`, `project`,
  `reference`) em `metadata.type` do frontmatter — corrigido na revisão da entrega, em 2026-12-18,
  pelo formato medido numa memória real; a leitura aceita também o `type` direto, de memória
  antiga; `autoMemoryDirectory` muda o diretório; `autoMemoryEnabled: false` ou
  `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` a desligam; os arquivos são markdown que se editam e se
  apagam à mão. A documentação não descreve como `<projeto>` se codifica, por isso o caminho 2 usa
  o diretório de memória que a sessão do Claude Code informa, nunca um caminho montado por script.
  Sem `dc.py` novo: a leitura e a edição são `Read`, `Glob` e `Edit`, que a skill `huddle` já
  libera, e cada edição fora do repositório passa pelo pedido de permissão do Claude Code.
- **D-07 — "Backlog" no passo 1.** O método não define nem cria backlog. A triagem e a seção *Code*
  dizem: trabalho identificado vira pedido novo, `fix` pela `diagnose` ou o backlog do projeto
  quando ele tem um; sem backlog, vai ao relatório da etapa como pedido ao usuário. Nunca o huddle.
- **D-08 — Uma fonte por fato.** A triagem, o vocabulário de destino, os dois caminhos, quem decide
  e as saídas ficam só no codex, seção *Huddle*, que o `huddle-fecho` já imprime e a skill `huddle`
  já lê (`dc.py codex Huddle Rethink`). Nas skills, a linha de fecho ganha só `--destino <destino>`;
  a skill `huddle` descreve os passos dos dois caminhos e aponta para o codex no que é regra. O lint
  de repetição da suíte confere.
- **D-09 — Ordem com o 0031.** O derive e o code deste plano começam depois do merge do 0031 no
  `dev`, e o derive lê os arquivos já com a identidade pelo login. Nenhuma linha deste plano muda a
  identidade, o dono do arquivo ou o hook de escrita.
- **R-01 — A triagem continua sendo julgamento.** A fronteira entre "relação direta com o plano" e
  "fora dele" depende de Claude. O destino obrigatório e o fechamento informado reduzem o dano; o
  sinal da hipótese o mede depois de dois planos.
- **R-02 — A memória do Claude é por usuário da máquina.** Fica em `~/.claude`, fora do git, e
  nenhum outro agente a lê. Por isso fica a critério de Claude, e o que precisa valer para qualquer
  agente vai a um destino versionado, com o sim do usuário. O caminho 2 só edita e remove a pedido.
- **R-03 — Uma unidade larga.** São 15 arquivos, e em 6 deles muda só a linha de fecho, que ganha o
  `--destino`. Se o derive medir que a entrega não cabe numa sessão, ele para e devolve o porte à
  revisão.

## Unidades

| # | Unidade | Entrega | Histórias |
|---|---|---|---|
| 01 | huddle-memory-triage | A triagem e os destinos no codex, o `huddle-abrir` que recusa entrada sem destino, as skills que fecham com ele, a skill `huddle` com os dois caminhos e o guia do huddle atualizado | 1, 2, 3, 4 |
## Lacunas

Achada no derive, em 2026-12-18, lendo a documentação de uso sobre o commit `d40c402`; vale com a
aprovação das unidades.

| # | Lacuna | Destino |
|---|---|---|
| L-01 | `## Unidades` e a história 1 citam só `docs/guide/huddle.md`, mas a seção *O huddle* do `README.md` ("Claude abre uma entrada quando decidiu algo sozinho…", "cada entrada termina numa decisão…") e a seção *huddle* de `docs/guide/commands.md` descrevem os gatilhos e as saídas que este plano tira | Na `01`, critério 13: os dois textos passam a dizer o que o codex diz, sem copiá-lo |

## Backlog

<!-- backlog:start -->
| Unidade | Título | Estado |
|---|---|---|
| [0032-01](01-huddle-memory-triage.md) | huddle-memory-triage | `verified` |

1 de 1 derivada · 1 verificada · atualizado em 2026-12-18
<!-- backlog:end -->


## Aprovação das unidades

Aprovadas por Bortoli Rafael (`bortolirafael`) em 2026-12-18: `0032-01`, com a `L-01`.
