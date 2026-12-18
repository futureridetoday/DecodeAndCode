---
plan_id: ""
status: draft
plan_type: feature
format_version: 2
plan_size: ""
approved_by: ""
approved_at: ""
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
