# FAQ

[Início](../../README.md) · [Como funciona](workflow.md) · [Comandos](commands.md) ·
[Personalização](customization.md) · [Huddle](huddle.md) · [Instalação](install.md) · **FAQ**

Respostas curtas. Cada uma aponta para a aba com o detalhe.

## Começar

### Quais são os comandos?

São 8: `setup`, `decode`, `review-plan`, `derive`, `code` (com o modo `code aprovar`), `diagnose`,
`huddle` e `rethink`, todos como `/decode-and-code:<comando>`. Para começar qualquer trabalho, use
`/decode-and-code:decode <pedido>`. [Comandos →](commands.md)

### Por onde começo num projeto novo?

Instale o plugin, reinicie o Claude Code e rode `/decode-and-code:setup`. Depois, traga um pedido
com `/decode-and-code:decode <pedido>`. [Instalação →](install.md)

### E num projeto que já usa a 2.x?

Atualize o plugin, reinicie e rode `/decode-and-code:setup`. Ele conduz a migração antes de tudo,
com o seu sim em cada item. [Migrar da 2.x →](install.md#migrar-da-2x-para-a-30)

### O plugin funciona no Cowork?

Sim. Os scripts usam só a biblioteca padrão do Python e são testados em Python 3.10, a versão do
Cowork.

## Planejar

### Posso pular a proposta e ir direto ao código?

Não pelo DC. O código vem depois da proposta e do plano aprovados por você. Mas o plano acompanha o
tamanho do pedido: um pedido pequeno vira uma lista de tarefas, sem derive. Para uma mudança de uma
linha que você já sabe qual é, fale direto com o Claude. [Como funciona →](workflow.md)

### Qual porte o meu pedido tem?

A revisão decide, contando as entregas. Uma entrega que cabe na sessão é pequeno; uma entrega que
pede sessão nova é médio; duas ou mais entregas é grande. Na dúvida, vale o menor.
[O porte →](workflow.md#o-porte-do-plano)

### Por que o pequeno não tem derive?

Porque cabe na mesma sessão: a revisão já escreve as tarefas e declara o teste no próprio plano. O
derive só existe para preparar unidades que vão rodar numa sessão nova, sem a conversa.

### O que é uma unidade?

A lista de tarefas que produz uma entrega, no médio e no grande. Ela traz tudo de que precisa para
rodar numa sessão nova, sem o histórico da conversa. [Como funciona →](workflow.md)

### O que é uma lacuna?

O registro, no plano, de que uma unidade se mostrou insuficiente durante a execução. Claude para,
propõe o ajuste como `L-XX` e só segue com o seu sim.

## Executar e aprovar

### Como aprovo uma entrega?

Teste a entrega e rode `/decode-and-code:code aprovar <unidade ou plano>`. A aprovação só passa com
o teste verde. [code aprovar →](commands.md#code-aprovar)

### E se o teste não passar?

A entrega não se aprova. O relatório do `code` diz o que falhou. Se faltava algo na unidade, a
correção entra como lacuna, e o `code` roda de novo.

### Por que o Claude parou e pediu o meu sim?

Porque chegou numa aprovação (P2, P4, unidades ou P7), numa ação que não se desfaz, ou numa unidade
que não basta. O método nunca decide essas coisas por você.

### Por que a aprovação pede para responder com `/decode-and-code:<skill> <resposta>`?

Porque a permissão que deixa a skill rodar os comandos dela só vale no turno em que ela carrega. O
seu sim roda comandos, e respondendo pela skill eles não pedem permissão um a um.

### Escolhi a opção de escrever, dei Enter sem texto, e a skill parou. E agora?

O Claude Code trata a resposta vazia como recusa da pergunta, e a skill encerra o turno. Nada se
perde: responda com `/decode-and-code:<skill> <resposta>`, por exemplo
`/decode-and-code:setup Público`, e ela continua da pergunta em que parou.

### Como corrijo um defeito?

Com `/decode-and-code:diagnose <defeito>`. O diagnóstico reproduz o defeito e escreve um plano
mínimo, e o `code` começa pelo teste que falha antes do ajuste e passa depois.
[A correção →](workflow.md#a-correção)

### Quem faz o commit?

Quem executa, ao fim de cada tarefa: o relatório da entrega lista os commits. O push e o pull request
só vêm depois que você aprova a entrega.

## Personalizar

### Qual a diferença entre princípio, guideline e guardrail?

O **princípio** é a direção do projeto e carrega sempre. A **guideline** é uma diretriz técnica que
carrega quando Claude toca os arquivos de um caminho. O **guardrail** é uma regra imposta por hook,
que bloqueia a ação mesmo que Claude esqueça. [Personalização →](customization.md)

### Como sei se uma regra é princípio ou guideline?

Pergunte se uma equipe competente, trabalhando neste projeto, poderia rejeitá-la e ainda fazer bom
trabalho. Se não, é princípio. Se sim, é guideline.

### Como crio um guardrail? Como ele bloqueia?

Pelo `setup`, pelo `rethink` ou por um plano do tipo `rule`, sempre com dois casos que o provam: uma
chamada proibida e uma permitida. O hook `PreToolUse` lê `.claude/guardrails.json` a cada chamada de
ferramenta e nega a que casa com a regra, mostrando o nome dela. [Guardrail →](customization.md#guardrail)

### Posso editar as regras à mão?

Não. Princípios, guidelines e guardrails mudam só pelo `setup`, pelo `rethink` ou por um plano do
tipo `rule`, sempre com o seu sim. [As três portas →](customization.md#as-três-portas)

### O que viaja no plugin e o que fica no meu projeto?

No plugin viajam o mecanismo (skills, scripts e hooks) e o método, o codex. No projeto ficam as suas
regras, a foundation, os planos e o huddle. Nada do seu projeto viaja, e nada de outro projeto chega
ao seu.

### O projeto mudou de rumo. O que faço?

Rode `/decode-and-code:rethink <o que mudou>`. Ele revê cada princípio, guideline e guardrail, a
foundation e os planos abertos afetados. [rethink →](commands.md#rethink)

## Huddle

### O que é o huddle?

O espaço de conversa entre Claude e você, para os dois aprenderem juntos sobre o projeto. Cada pessoa
tem o seu, e nada nele vale como regra. [Huddle →](huddle.md)

### Quando o Claude escreve no huddle?

Só quando a resposta continua valendo depois que o plano fecha: um aprendizado sobre o projeto, uma
dúvida de fundo, a correção que você fez ao modo de trabalhar. Defeito, pendência e ideia de feature
vão para o `fix` ou o backlog. [Huddle →](huddle.md)

### Uma entrada do huddle vira regra?

Pode virar proposta. O huddle não grava princípio, guideline nem guardrail: a entrada fecha indicando
a porta que vai gravá-lo, o `rethink` ou um plano `rule`, e só com o seu sim.

## Atualizar

### Como atualizo o plugin?

Rode `/plugin marketplace update future-ride-today` e `/plugin update decode-and-code@future-ride-today`,
e reinicie o Claude Code. [Atualizar →](install.md#atualizar)

### Preciso migrar alguma coisa?

Só na passagem da 2.x para a 3.0. O aviso de abertura diz quando há algo a migrar, e o `setup`
conduz. [Migrar →](install.md#migrar-da-2x-para-a-30)

### Por que o Claude pede para ler um arquivo do plugin?

Quando você pergunta sobre o decode-and-code, o Claude consulta este README e as abas, que ficam na
pasta do plugin, fora do seu projeto. Ler fora do projeto pede a sua permissão. Aprove uma vez, e as
próximas dúvidas se respondem pela documentação.

### Onde está o método, se eu quiser ler?

No codex, dentro do plugin, em `skills/decode-and-code/codex/`. As skills o leem pelo título da seção.
