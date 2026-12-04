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
version: 1.3.0
updated: "2026-12-03"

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
`interview-next` devolve a pergunta, e a skill a mostra no idioma da pessoa: o `texto` da opção é o
rótulo, e a `descricao`, quando há, vai como descrição da opção. Toda opção é resposta a algo que o
produto faz ou vive, nunca ao código.

- Objetivo e medida de sucesso: `interview-next --only-goal` até `fim`. Escopo e stack se perguntam só
  quando o inventário do `descobrir` não os mostra, e somam até duas perguntas.
- Contexto, qualidades e trocas: `interview-next` até `fim`. O contexto vem primeiro, entre a medida de
  sucesso e as qualidades. Em `qualidades`, o Outro grava o que a pessoa escreveu: se o texto é uma
  qualidade da `lista`, vai o id dela; senão, vai `outro: <texto>`, como a pessoa escreveu. Na dúvida,
  a skill pergunta uma vez se é aquela qualidade da `lista`, e nunca a encaixa à força. As qualidades
  que o contexto já garante não aparecem ali. Com o objetivo em Outro, `opcoes` vem vazia, e a skill
  formula até quatro.
- Cada resposta vai por `interview-answer`, com o JSON `{chave, valores, origem}`; `consideradas` entra
  quando a skill mesma formulou as opções. `origem` é `pessoa`, no que ela respondeu, mesmo escolhendo
  uma opção do catálogo, ou `código`, no que foi lido do projeto.
- Resposta recusada volta à pessoa com o motivo, e a pergunta se repete.

## O bloco de contexto

As facetas são seis perguntas sobre o projeto: estágio, horizonte, quem o mantém, dados, exposição e
custo do erro. Cada uma decide ao menos uma regra do catálogo. O `interview-next` só devolve a faceta cuja
pergunta vale com as respostas de agora e que decide alguma regra ainda em aberto, e por isso o horizonte
some quando o estágio é produção. A entrevista toda tem até 12 perguntas, e `dados` aceita mais de uma
opção; `nenhum` não combina com outra.

A resposta de uma faceta pode tornar implícita uma qualidade, como `seguranca` para quem trata dados de
pagamento. O `interview-answer` regrava a linha `implicitas`, e a qualidade deixa de ser perguntada. Se a
pessoa já a tinha marcado, `qualidades` e as trocas se apagam e a pergunta volta. A resposta de uma faceta
cuja pergunta deixou de valer também se apaga.

## As duas forças

`interview-rules` devolve `entra` e `sugerida`, cada item com o `evita` e as `premissas`: as facetas
respondidas de que a regra depende. A regra em aberto, que ainda espera uma resposta, não aparece.

- **`entra`:** vai ao pacote da revisão, e a pessoa a rejeita ali, se quiser.
- **`sugerida`:** a skill a oferece, uma por vez, antes de pô-la no pacote.

Toda regra mostra o `evita` na revisão, em linguagem de produto: a pessoa aprova sabendo o que aprova. A
`proposta` da guideline sem `paths` pede os caminhos do `descobrir`.

## O projeto em andamento

Com código no projeto, o `descobrir` traz *Sinais das facetas*: autores distintos no git, tags, arquivos
de CI e de deploy e dependências. O script mede e não classifica. A skill propõe a resposta da faceta como
hipótese, citando o sinal, e a pessoa confirma; a resposta confirmada se grava com origem `código`.
Horizonte e custo do erro sempre se perguntam.

`interview-rules --check` confronta cada regra que tem `como_conferir` com os arquivos que o git não
ignora e que casam com os `paths` dela. A saída acrescenta `conferida` e, quando `true`, `ocorrencias`
(`arquivo:linha`, até 20) e `total`; fora de um repositório git, ou na regra sem `como_conferir`, sai
`conferida: false`, e a skill diz à pessoa que essa regra não se confere sozinha. O script nunca imprime o
trecho casado, e a skill nunca lê o repositório inteiro no contexto.

No guardrail, a saída acrescenta `coberta_por` quando um guardrail que o projeto já tem barra o exemplo
proibido dele. A skill mostra o nome de cada um ao lado da proposta, e a pessoa decide se o do catálogo
ainda acrescenta algo; se não, ele se registra como `rejeitada`, com o motivo.

Regra violada vai à pessoa com o `total` e as ocorrências, e ela escolhe: **Adotar com plano de
correção** põe a regra no pacote, e o `detalhe` do `setup-registrar` leva "correção pendente: N
ocorrências", ou "1 ocorrência" quando é uma só; **Descartar** registra `rejeitada`, com o motivo. Ao concluir, a skill lista as regras com
correção pendente e recomenda um `decode` para cada uma.

## A regra gerada

Para o que nenhuma regra do catálogo alcança, a skill propõe uma guideline com origem `gerada`, e nunca
um guardrail. As `premissas` citam a resposta de onde veio, inclusive a do Outro. A regra fica só no
projeto. `setup-registrar` exige `premissas` nas origens `catálogo` e `gerada`.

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

## A entrevista pelo rethink

O `rethink` entra na entrevista de duas formas, sem porta nova.

- **Projeto com setup anterior, sem `## Respostas`:** no passo dos itens novos, a skill oferece a
  entrevista. Com o sim, ela segue as perguntas como no setup (`interview-next` e `interview-answer`), e os
  itens vão à `interview-review`. Só depois do sim da pessoa se grava, e `completed_at` não muda.
- **Projeto com respostas:** `interview-answer` grava a resposta trocada e imprime, sob `Itens afetados:`,
  uma linha `chave — resultado` por item que a tinha como premissa, inclusive o que dependia de uma
  resposta apagada pela troca. Resposta igual à anterior não lista nada. A lista não decide nada: o destino
  de cada item é da pessoa, no passo dos existentes.

`interview-rules --new` devolve a mesma saída de `interview-rules`, só com as regras cuja condição vale e
que não estão em `setup-decididas`, aceitas ou rejeitadas; `desde` informa a versão do catálogo em que a
regra entrou. Combina com `--check`. A regra rejeitada que volta a valer segue o *O rejeitado volta* da
skill, fora do `--new`. A regra aceita no rethink vai para o `rethink-record` e para o `setup-registrar`, com
as `premissas`; sem o segundo, ela voltaria como nova. Ao concluir, `catalog-seen` grava a versão vista.
