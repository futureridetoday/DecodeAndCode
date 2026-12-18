# Comandos

[Início](../../README.md) · [Como funciona](workflow.md) · **Comandos** ·
[Personalização](customization.md) · [Huddle](huddle.md) · [Instalação](install.md) ·
[FAQ](faq.md)

São 8 comandos, todos no formato `/decode-and-code:<comando>`. O `code` tem também o modo `aprovar`.
Nenhum comando aprova por você: as aprovações P2, P4, a das unidades e a P7 são suas.

| Comando | Para quê | Roda em |
|---|---|---|
| [`setup`](#setup) | Preparar o projeto no primeiro uso | Opus, na conversa |
| [`decode <pedido>`](#decode) | Entrada e proposta (P1, P2) | Opus, na conversa |
| [`review-plan <plano>`](#review-plan) | Plano técnico (P3, P4) | Opus, na conversa |
| [`derive <plano>`](#derive) | Unidades do médio e do grande (P5) | Opus, na conversa |
| [`code <unidade ou plano>`](#code) | Executar uma entrega (P6) | Sonnet, numa sessão à parte |
| [`code aprovar <unidade ou plano>`](#code-aprovar) | Aprovar a entrega que você testou (P7) | Sonnet, numa sessão à parte |
| [`diagnose <defeito>`](#diagnose) | Corrigir um defeito (C1, C2) | Opus, na conversa |
| [`huddle [registrar <texto>]`](#huddle) | Conversar sobre o que está aberto, ou registrar | Opus, na conversa |
| [`rethink [o que mudou]`](#rethink) | Revisar as regras depois de uma mudança de rumo | Opus, na conversa |

**Respondendo a uma pergunta de aprovação.** Responda pela própria skill, por exemplo
`/decode-and-code:decode aprovo`. A permissão que deixa a skill rodar os comandos dela só vale no
turno em que ela carrega, e o seu sim roda comandos.

## setup

```
/decode-and-code:setup
```

O primeiro uso do método no projeto. Uma sugestão por vez, cada uma com **Aprovar**, **Editar** ou
**Rejeitar**. No setup, **Aprovar** põe o item num pacote: nada é gravado antes da revisão e do seu sim.

Depois do huddle, você escolhe a rota: **Responder perguntas** ou **Escrever eu mesma**, e a escrita
fica disponível a qualquer momento. Respondendo, você diz o contexto do projeto (estágio, horizonte,
quem o mantém, que dados trata, quem chega até ele e o que um erro custa), as qualidades que o guiam e
as trocas entre elas. Os princípios saem das qualidades e das trocas; as guidelines e os guardrails
universais, do contexto, cada um com a linha do que evita. A entrevista tem até 12 perguntas, e só se
pergunta o que decide alguma regra. Escrevendo, diz a regra com as suas
palavras, e o Claude a formula no formato do tipo.

1. **Pré-condições:** prepara as pastas e propõe habilitar o plugin no escopo do projeto. Num projeto
   que usava a 2.x, conduz a migração antes de tudo.
2. **Objetivo e perfil:** o objetivo, a medida de sucesso, e o escopo e a stack quando o projeto não
   os mostra.
3. **Huddle:** inicia o seu.
4. **Rota e perguntas:** a escolha da rota e, em quem responde, o contexto, as qualidades e as trocas.
5. **Pacote:** os princípios, a foundation, as guidelines e os guardrails, sem gravar. As regras do catálogo
   entram ou são sugeridas, uma por vez.
6. **Revisão:** as respostas e os itens, para **Aprovar tudo**, **Rever item a item** ou **Mudar uma
   resposta**.
7. **Gravação:** depois do sim, na ordem princípios, foundation, guidelines e guardrails.
8. **Fecho:** a explicação do método, o registro da versão do catálogo que você viu e o encerramento.

**Projeto em andamento.** Com código no projeto, o Claude lê sinais dele (autores no git, tags, CI,
deploy e dependências) e propõe a resposta de cada faceta como hipótese, citando o sinal; você confirma ou
corrige. Antes da revisão, cada regra que o código consegue conferir é confrontada com os arquivos que o
git não ignora, e você vê quantas ocorrências há, em `arquivo:linha`, nunca o trecho. Para a regra violada,
você escolhe **Adotar com plano de correção** ou **Descartar**. A primeira registra "correção pendente", e
o setup recomenda um `decode` para cada uma, sem criar plano. Regra sem conferência automática o setup
avisa que não se confere sozinha. Quando um guardrail do projeto já barra o que um guardrail do
catálogo barraria, você vê o nome dele ao lado, e decide se o do catálogo ainda acrescenta algo.

O que já existe no projeto é registrado como existente, e o setup segue só com o que é novo. É
retomável: o que já foi decidido não volta. O estado fica em `docs/plan/system/setup.md`.

Escreve só em `.claude/settings.json`, `.claude/rules/`, `.claude/guardrails.json`, na foundation,
no `setup.md` e no seu huddle. **Nunca** no `CLAUDE.md` nem no `AGENTS.md`.

## decode

```
/decode-and-code:decode <pedido>
```

A porta de entrada de todo trabalho.

- **Entrada.** Junta o pedido, declara o tipo com o motivo e propõe o objetivo numa frase, e espera a
  sua confirmação.
- **Proposta.** Lê a foundation, as rules e os guardrails, e escreve a proposta em
  `docs/plan/_inbox/<nome>.md`, com os gates de necessidade real e de mínimo viável respondidos.
- **Pedido de automação no Claude Code.** O mínimo viável é o primeiro degrau que resolve: nada,
  instrução, hook, skill ou agent.
- **Tipo com caminho próprio.** Se o tipo tem um, como o `fix`, o decode segue pelo comando dele.
- **Aprovação.** No seu sim (P2), registra a aprovação e indica a revisão.

Exemplo: "quero que os testes rodem a cada edição de `.py`" vira um `chore`. O gate de mínimo viável
escolhe um hook, porque o comportamento precisa ser garantido.

## review-plan

```
/decode-and-code:review-plan docs/plan/_inbox/<nome>.md
```

Transforma a proposta aprovada em plano técnico, no mesmo arquivo:

- as histórias, cada uma com o critério de aceite;
- a independência: por que é um plano e não dois;
- as decisões e os riscos, sem nenhuma decisão em aberto;
- as tarefas, no pequeno, ou a tabela de unidades, no médio e no grande;
- no grande, a fase de cada história e o `## Teste do plano inteiro`.

Confere as fontes e os recursos citados, e avisa se outro plano em andamento muda o mesmo
comportamento. Roda os lints do plano. No seu sim (P4), o plano recebe número e sai do `_inbox`.

## derive

```
/decode-and-code:derive docs/plan/<NNNN-nome>
```

Só no médio e no grande, e só quando você o chama. Escreve uma unidade por linha da tabela de
unidades, cada uma com o que a Definition of Ready pede. Cita as guidelines dos caminhos, roda os
lints, projeta o backlog e grava o `_handoff.md`, que leva a execução a uma sessão nova. Você aprova
as unidades juntas.

## code

```
/decode-and-code:code <NNNN-nn>
```

```
/decode-and-code:code docs/plan/<NNNN-nome>.md
```

Executa uma unidade, pelo id `NNNN-nn`, ou as tarefas de um plano pequeno, pelo caminho. Roda numa
sessão à parte, sem o histórico da conversa, como faria alguém que chega agora.

1. Confere a entrada: a unidade está completa, e as unidades de que ela depende já tiveram a entrega
   aprovada.
2. Lê a unidade e as guidelines dela.
3. Escreve o teste e o código pelo critério de aceite, tocando só os arquivos declarados, e commita
   ao fim de cada tarefa.
4. Roda o teste e projeta o estado.
5. Devolve um relatório:
   - os arquivos alterados;
   - os commits, um por tarefa;
   - a saída do teste;
   - uma afirmação medida por outro caminho;
   - as divergências e as lacunas.

Se a unidade não basta, para e propõe o ajuste como lacuna. Antes do que não se desfaz, pede o seu
sim. O push e o pull request ficam para depois da sua aprovação.

## code aprovar

```
/decode-and-code:code aprovar <NNNN-nn ou caminho do plano pequeno>
```

Depois que você testou a entrega. Grava a sua aprovação (P7) e projeta o backlog e o índice de
planos. A entrega só se aprova com o teste verde. Quando a aprovação fecha o plano e a proposta
declarou quando conferir a hipótese, abre no huddle uma entrada `revisitar` com a data.

## diagnose

```
/decode-and-code:diagnose <defeito>
```

O caminho da correção. Reproduz o defeito, escreve o plano mínimo em `docs/plan/_inbox/` e o leva à
sua aprovação (C2), que dá o número ao plano. Depois, o `code` começa pelo teste que reproduz o
defeito. Se não há defeito, ou o ajuste não é pequeno, propõe trocar o tipo e voltar ao `decode`.

## huddle

```
/decode-and-code:huddle
```

```
/decode-and-code:huddle registrar <texto>
```

Sem argumento, oferece dois caminhos: conversar sobre as entradas abertas, uma por vez, ou revisar
a memória do Claude sobre o projeto. Com `registrar`, abre uma entrada em seu nome; a skill pergunta
o tipo, o destino recomendado e, se quiser, a evidência. Só roda quando você o chama. [Como o huddle funciona →](huddle.md)

## rethink

```
/decode-and-code:rethink <o que mudou>
```

Depois de uma mudança de rumo. Sem argumento, ele pergunta o que mudou: **o objetivo**, **o contexto**
(estágio, quem mantém, dados, exposição ou custo do erro), **a stack** ou **o jeito de trabalhar**.
Exige o setup concluído. Só roda quando você o chama.

1. Reescreve o perfil, se o objetivo, o escopo ou a stack mudou. Se o projeto tem as respostas da
   entrevista, você as vê todas e escolhe quais mudaram. Cada uma volta com as opções do catálogo, e o
   `rethink` lista os itens que dependiam dela.
2. Revisa cada princípio, guideline e guardrail existente: **Manter**, **Editar** ou **Arquivar**,
   com o motivo. Os itens que dependiam da resposta que mudou vêm primeiro.
3. Revisa a foundation: o padrão de código e o mapa de recursos.
4. Sugere princípios e guidelines novos, ou deixa você escrevê-los com a ajuda do Claude. Guardrail
   novo vem só do catálogo ou escrito por você: o `rethink` não o inventa. Mostra só as regras do
   catálogo que valem para o projeto e que você ainda não decidiu. Se o setup foi feito antes da
   entrevista, oferece a entrevista aqui, sem refazer o setup.
5. Lista os planos abertos que citam um item retirado.
6. Aponta as instruções do time que contradizem a mudança, para você editar.

Cada decisão fica em `docs/plan/system/rethink.md`. Arquivar nunca apaga: o item vai para
`.claude/archive/`, com o motivo, e o nome fica reservado.

O `rethink` não atualiza o plugin. Atualizar a versão do método é outra coisa
([Instalação](install.md#atualizar)).
