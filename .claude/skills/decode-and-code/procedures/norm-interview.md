---
# about
name: norm-interview
type: knowledge
project: ""
description: Passo a passo da entrevista da norma que o setup conduz — as duas rotas, a forma da pergunta, as regras da troca, o ciclo e a gravação depois da revisão
tags: [procedimento, setup, entrevista]

# history
author: Claude
created: 2026-12-02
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

# Entrevista da norma

Procedimento, não método: o que a entrevista é e o que ela exige está no codex (*Entrevista*,
*Princípio* e *Setup*). Aqui fica o como. O texto do catálogo é pt-BR, e a skill o traduz para o idioma
da pessoa ao perguntar.

## As duas rotas

Depois do huddle, a pessoa escolhe pela ferramenta de perguntas: **Responder perguntas** ou
**Escrever eu mesma**. A escolha vale para o setup, e a escrita continua disponível a qualquer momento.

- **Responder perguntas:** a skill conduz as qualidades e as trocas, gera os princípios a partir das
  respostas e leva os itens à revisão.
- **Escrever eu mesma:** não há qualidades nem trocas. A pessoa escreve cada item como em *Escrever o
  item*, do procedimento `conversa`, com origem `pessoa`. O que as instruções do time já afirmam entra
  como `existente`.

Nas duas rotas nada se grava antes da revisão.

## A forma da pergunta

Uma pergunta por vez, pela ferramenta de perguntas, e o Outro sempre à mão. O comando
`interview-next` devolve a pergunta, e a skill a mostra no idioma da pessoa. Toda opção é resposta a
algo que o produto faz ou vive, nunca ao código.

- Objetivo e medida de sucesso: `interview-next --only-goal` até `fim`. Escopo e stack se perguntam só
  quando o inventário do `descobrir` não os mostra, e somam até duas perguntas.
- Qualidades e trocas: `interview-next` até `fim`. Em `qualidades`, `lista` enquadra o Outro. Com o
  objetivo em Outro, `opcoes` vem vazia, e a skill formula até quatro.
- Cada resposta vai por `interview-answer`, com o JSON `{chave, valores, origem}`; `consideradas` entra
  quando a skill mesma formulou as opções. `origem` é `pessoa`, no que ela respondeu, mesmo escolhendo
  uma opção do catálogo, ou `código`, no que foi lido do projeto.
- Resposta recusada volta à pessoa com o motivo, e a pergunta se repete.

## As três regras da troca

A troca vem de `interview-next` com as duas qualidades em `opcoes`, e a skill escreve a pergunta.

1. O preço de cada opção vai escrito, e com número.
2. A pergunta é sobre o que o produto faz, não sobre o código.
3. São duas opções e o Outro. Um "depende de X" no Outro pode virar guideline com caminhos.

Exemplo, ficar no ar contra custo de operação: "Fora do ar até 4 h por mês, com servidor de uns R$ 50,
ou até 5 min por mês, com uns R$ 500?" A primeira dá "custo antes de disponibilidade", com o teste:
nenhuma mudança acrescenta infraestrutura redundante sem uma queda medida que a justifique.

## O ciclo

Quando as trocas se contradizem em ciclo, `interview-answer` o mostra e `interview-next` devolve
`ciclo` no lugar de `fim`. A skill mostra o ciclo à pessoa e pede que ela mude uma das trocas; só então
a entrevista segue. `interview-review` recusa enquanto o ciclo existir.

## Os princípios do pacote

Um do objetivo e um por troca. Cada item leva enunciado, teste, origem `gerada` e as premissas, que
são as chaves das respostas que o justificam. O teste traz o número da opção escolhida. O pacote é um
JSON no scratchpad da sessão, fora do projeto; se a sessão cair antes do sim, ele se perde e as
respostas ficam: a skill retoma da revisão e refaz os itens.

Cada princípio traz o resultado do teste de equipe competente da seção *Princípio*. A skill o diz como
ele é, sem forçar a aprovação: se uma equipe boa poderia escolher a ordem contrária, não passa, e isso é
comum no que vem de troca. A pessoa então escolhe, pela ferramenta de perguntas:

- **Manter como princípio**, o padrão: a troca vale para o projeto todo.
- **Levar a guideline**: o item pede os caminhos onde vale e segue com as guidelines do pacote.

Os princípios novos, somados aos que o projeto já tem, respeitam
o teto da mesma seção.

## A revisão e a gravação

1. `interview-review` recebe o pacote, com os itens na ordem princípios, foundation, guidelines e
   guardrails. A saída vai inteira à pessoa, sem resumo, no texto da pergunta com
   **Aprovar tudo**, **Rever item a item** e **Mudar uma resposta**.
2. **Mudar uma resposta** volta às qualidades e às trocas, e os itens que dependiam dela se refazem.
3. Depois do sim, um comando por item, na mesma ordem, e `setup-registrar` logo depois de cada um,
   com as premissas. O item que o comando recusa volta à pessoa antes de mudar.
4. Item rejeitado se registra na hora: registro não é norma.
