---
# about
name: codex-concepts
type: knowledge
project: ""
description: Codex do decode-and-code, capítulo dos conceitos — os atores, o que é do projeto e o espaço de conversa, com o que cada um é para o DC e onde aparece no trabalho
tags: [codex, conceito]

# history
author: Bortoli
created: 2026-11-26
status: stable
version: 1.0.0
updated: ""

# system
scope: project
source: ""
auto_load: false
checksum: ""
dependencies: []
---

# Conceitos

## Usuário

**O que é:** a pessoa que usa o DC, um dos dois atores do workflow.

- **Para o DC:**
  - Traz o pedido, os blocos de texto ou o insight, e pode corrigir o tipo que Claude declara.
  - Dá as aprovações do workflow.
  - Testa, ou deixa o teste com Claude.
  - Dá o sim a cada escrita do DC no projeto fora do que um plano aprovado cobre, como no setup e
    no rethink; esse sim não é aprovação do workflow. O registro de uso e a situação dos planos,
    derivada do teste, são escritos sem esse sim.
  - Não altera o codex.
- **Onde aparece:** na entrada, em toda aprovação, no teste, no setup e no rethink.

**Ver também:** Claude, Pedido, Insight, Tipo, Aprovação, Teste, Setup, Rethink.

## Claude

**O que é:** o outro ator do workflow, que decodifica, revisa, deriva e coda.

- **Para o DC:**
  - Identifica o tipo do plano.
  - Exerce os papéis que cada etapa pede.
  - Pode testar no lugar do usuário.
  - Executa as unidades em cold-start.
  - Decide sozinho o que não muda o escopo nem um critério de aceite. O resto, e o que o codex e o
    passo a passo da etapa não decidem, pergunta ao usuário em vez de inventar.
  - O DC é otimizado para Claude.
- **Onde aparece:** no decode, na revisão, no derive, no code e no teste.

**Ver também:** Usuário, Papel, Tipo, Decode, Revisão, Derive, Code, Teste, Cold-start.

## Papel

**O que é:** o chapéu que Claude veste numa etapa: PM, Designer ou Tech Lead.

- **Para o DC:** o PM responde pelo problema e pelo valor, o Designer pelo fluxo e pela usabilidade
  de quem usa, e o Tech Lead pela viabilidade técnica; a proposta traz o que cada um decidiu.
- **Onde aparece:** no decode, Claude atua nos três papéis; na revisão, como PM e Tech Lead.

**Ver também:** Claude, Decode, Revisão, Os quatro riscos, Paralelo com produto digital.

## Insight

**O que é:** uma forma de entrada que traz algo para discutir, sem ser ainda um pedido.

- **Para o DC:** o DC conversa sobre o insight e só abre plano se ele virar um pedido; a conversa
  pode terminar sem plano.
- **Onde aparece:** na entrada, comum a todo workflow.

**Ver também:** Pedido, Workflow, Tipo.

## Princípio

**O que é:** o north star do projeto, a direção que aponta para o objetivo final dele e pela qual se
julga cada decisão.

- **Para o DC:**
  - Todo princípio tem um enunciado, numa frase curta, e um teste, a condição verificável que uma
    mudança mostra para cumpri-lo. O teste nunca é "a mudança aproxima o projeto do objetivo".
  - O primeiro princípio sai do objetivo do projeto, que o usuário declara no setup.
  - Os demais podem sair das trocas que o usuário faz entre qualidades, na entrevista.
  - São no máximo 5 princípios, e o ideal é 3.
  - Vale desde o início de toda sessão.
  - Se uma equipe competente pode deixar o item de lado e ainda fazer bom trabalho, ele tende a ser
    guideline, não princípio. É uma orientação, e o usuário escolhe se a segue.
  - É do projeto, não do codex.
- **Onde aparece:** muda só pelas portas que o Rethink define; o decode o usa.

**Ver também:** Guideline, Guardrail, Entrevista, Setup, Rethink, Decode.

## Entrevista

**O que é:** a conversa de perguntas fechadas em que o usuário diz o que o projeto quer, para a norma
sair das respostas dele.

- **Para o DC:**
  - Cada pergunta tem até quatro opções e o Outro, que aceita texto livre.
  - A ordem é o objetivo, o contexto, as qualidades e as trocas entre elas.
  - Nenhuma pergunta que não decida uma regra, e nenhuma regra sem uma resposta que a justifique.
  - O que sai da entrevista cita a resposta de onde veio; guardrail nunca é gerado.
  - Uma troca opõe duas qualidades, e cada opção diz o preço que paga.
- **Onde aparece:** no setup, antes de qualquer gravação; as respostas ficam registradas no projeto.

**Ver também:** Princípio, Guideline, Guardrail, Catálogo da norma, Setup.

## Catálogo da norma

**O que é:** a lista de regras universais que o plugin traz, com as perguntas de contexto que decidem
quais delas valem para o projeto.

- **Para o DC:**
  - É mecanismo do método, e viaja com o plugin: nada nele é específico de projeto.
  - Cada regra tem uma condição sobre as respostas do contexto, o que ela evita, em linguagem de
    produto, e a proposta, guideline ou guardrail.
  - A regra entra ou é sugerida, e a pessoa a aprova ou rejeita na revisão do setup.
  - A regra que ainda depende de uma resposta que falta não é mostrada.
  - Cada regra aceita cita as respostas de que depende, e o catálogo tem versão.
  - O que o catálogo não cobre o Claude propõe como guideline gerada; a regra de um projeto nunca
    volta ao catálogo.
- **Onde aparece:** no setup, que o percorre uma vez; as respostas ficam no projeto.

**Ver também:** Entrevista, Guideline, Guardrail, Setup, Rethink.

## Guideline

**O que é:** uma diretriz técnica do projeto, que vale para os arquivos que casam com um padrão de
caminho.

- **Para o DC:**
  - É do projeto, não do codex.
  - Algumas guidelines também nomeiam os recursos do projeto que valem nesses caminhos.
  - Uma arquitetura que o projeto adota, como a Clean Architecture, entra como guideline.
- **Onde aparece:** muda só pelas portas que o Rethink define; o decode a usa, o derive a cita na
  unidade, e o code a recebe nos caminhos que toca.

**Ver também:** Princípio, Guardrail, Recurso do projeto, Unidade, Setup, Rethink, Decode, Derive,
Code.

## Guardrail

**O que é:** uma regra do projeto que não pode depender de Claude lembrar, e por isso é imposta.

- **Para o DC:**
  - Bloqueia a ação, qualquer que seja a decisão de Claude.
  - A regra é do projeto; o DC só a impõe.
- **Onde aparece:** muda só pelas portas que o Rethink define; age em toda etapa, e o decode o
  considera ao propor.

**Ver também:** Princípio, Guideline, Setup, Rethink, Decode.

## Padrão de código

**O que é:** o estilo de código do time do projeto, que vale em todo o código; a guideline vale só
nos caminhos dela.

- **Para o DC:** faz parte da foundation.
- **Onde aparece:** o derive o leva a cada unidade, e o code o segue em todo porte.

**Ver também:** Foundation, Derive, Code, Unidade.

## Recurso do projeto

**O que é:** o que o projeto já tem para Claude usar, como skills, commands, servidores MCP e as
instruções do projeto.

- **Para o DC:**
  - É do projeto, fora do codex e da foundation, que só o mapeia.
  - O DC chama o recurso pelo nome e nunca copia o conteúdo dele, porque o recurso continua
    evoluindo no projeto.
  - Cada plano registra, pelo nome, os recursos que usa.
  - A permissão de uso é o registro, feito com o sim do usuário, de que Claude pode chamar o recurso
    sem perguntar. Com um recurso sem permissão, ou que só o usuário chama, Claude pede que o
    usuário o rode. A permissão vale por recurso; quando ações do mesmo recurso têm risco diferente,
    um guardrail separa a de risco.
- **Onde aparece:** no decode e no code, que o usam; depois do setup, só o rethink o inclui no mapa
  ou o retira dele.

**Ver também:** Foundation, Mapa de recursos do projeto, Tabela de recursos do plano, Guideline,
Decode, Code, Rethink.

## Huddle

**O que é:** o ponto entre o chat e a memória escrita do projeto: o espaço de conversa em que Claude
e o usuário aprendem juntos sobre o projeto. Quem aprende é o projeto — o que se resolve vira registro
que os agentes leem — e o usuário acompanha por ele como essa memória evolui.

- **Para o DC:**
  - Há um huddle por pessoa, identificada pelo login do GitHub, que ela confirma. É registro, e nada
    nele vale como regra. Só o DC grava nele, e só no arquivo de quem está na sessão.
  - Quando o huddle está atrasado, o usuário é avisado no início da sessão. A pauta traz o que
    aconteceu desde o último huddle e as entradas abertas, cada uma com o destino recomendado.
  - Claude ou o usuário registra uma entrada com um tipo e um destino recomendado, de vocabulários
    fechados. Destinos: `memória` (a do Claude sobre o projeto), foundation, princípio, guideline,
    guardrail, `claude-md` e método. Sem destino, o registro é recusado.
  - O que entra é decidido pela Triagem do huddle, e a triagem corre antes de cada registro.
  - No fim de cada etapa, Claude declara quantas entradas abriu; zero é o resultado normal.
  - Dois caminhos, e o usuário escolhe um ao começar. **Conversar sobre as entradas:** uma por vez,
    cada uma termina num destino, no descarte com motivo ou continua aberta, e Claude diz ao usuário
    na hora em que ela virou e onde ficou. **Revisar a memória do Claude sobre o projeto:** Claude a
    lista, o usuário avalia, e Claude só edita ou remove depois do pedido; nunca cria memória nova.
  - **Quem decide o destino.** A memória, Claude, se julgar pertinente: grava e informa o usuário na
    hora, que a controla pelo segundo caminho. Foundation, princípio, guideline, guardrail,
    `claude-md` e método, o usuário: Claude recomenda, e ele aprova ou troca. O descarte, Claude ou o
    usuário, sempre com motivo, informado ao usuário.
  - **Como cada destino se grava.** A memória, no diretório de memória automática da sessão.
    Princípio, guideline e guardrail, pelo Rethink ou por um plano `rule`; foundation, pelo Rethink
    ou por um plano. `claude-md`, com o texto mostrado e o sim do usuário. Método, como feedback ao
    método (Registro de uso). A linha de `## Fechadas` grava `<destino>: <onde ficou>` ou
    `descartada: <motivo>`.
- **Onde aparece:** o setup o inicia; mora na raiz dos planos.

**Ver também:** Triagem do huddle, Usuário, Claude, Guideline, Guardrail, Rethink, Registro de uso,
Hipótese, Setup, Raiz dos planos.

## Triagem do huddle

**O que é:** a ordem em que Claude decide se uma dúvida ou um achado entra no huddle ou vai para
outro lugar.

- **Quando vale:** antes de cada registro no huddle, em toda etapa.
- **O que exige:** aplicar os passos em ordem; o primeiro que casa decide.
  1. Trabalho identificado — defeito, pendência, ideia de feature — vira pedido novo, um `fix` ou
     o backlog do projeto, quando ele tem um; sem backlog, vai ao relatório da etapa como pedido
     ao usuário. Nunca o huddle.
  2. **O que fazer**, dentro do escopo do plano em execução: pergunta ao usuário na hora; sem
     resposta, lacuna `L-XX` ou decisão em aberto no plano.
  3. **Como fazer**, parcialmente no plano ou com relação direta com ele: como no 2; a decisão de
     implementação dentro do critério de aceite vai ao relatório da entrega.
  4. **Como fazer** fora do plano em execução e sem relação direta com ele: huddle.
  5. **Por quê**, ou a motivação: huddle; sobre decisão do plano em execução, os passos 2 e 3 já a
     pegaram.
  6. Insumo para a memória do Claude sobre o projeto, a foundation, as normas, o `CLAUDE.md`, o
     método ou o planejamento de features futuras: huddle.
- **O teste de fundo dos passos 4 a 6:** a resposta continua valendo depois que o plano fechar? Se
  sim, é huddle; se só serve até o plano fechar, é do plano.
- **A fronteira do passo 6:** ideia de feature é backlog (passo 1); aprendizado que muda como se
  planejam features neste projeto é huddle.
- **Também passam no teste:** o ponto de verificação de uma hipótese depois que o plano fecha, que é
  uma entrada aberta com a data, e a correção do usuário sobre o modo de trabalhar.

**Ver também:** Huddle, Lacuna, Critério de aceite, Hipótese, Plano.

## Registro de uso

**O que é:** o log de uso do DC e o feedback ao método, que fazem o codex evoluir por evidência, não
por reescrita.

- **Para o DC:**
  - O registro fica no projeto.
  - Uma entrada `E-XX` é um erro registrado; uma entrada `M-XX` é um feedback sobre o próprio
    método, escrito de forma genérica — sem nome, caminho nem dado do projeto — e aprovado pelo
    usuário.
  - O feedback ao método chega a quem mantém o plugin, o único que altera o codex.
- **Onde aparece:** no huddle, que leva o que se aprende ao feedback ao método.

**Ver também:** Huddle, Usuário.
