# Huddle

[Início](../../README.md) · [Como funciona](workflow.md) · [Comandos](commands.md) ·
[Personalização](customization.md) · **Huddle** · [Instalação](install.md) · [FAQ](faq.md)

O huddle é o ponto entre o chat e a memória escrita do projeto: o espaço de conversa entre Claude e
você, para os dois aprenderem juntos sobre o projeto. Quem aprende é o projeto. O que se resolve
vira registro que os agentes leem, e você acompanha por aqui como essa memória evolui.

## Como funciona

- **Um huddle por pessoa**, identificada pelo login do GitHub, que você confirma uma vez por
  usuário do computador: a `/decode-and-code:huddle` propõe o login (pelo `gh`, se você o tiver) e
  só o grava com o seu sim. Fica em `docs/plan/system/huddle/<seu-login>.md`, versionado.
- **Só o plugin grava no huddle**, e só no seu arquivo: a edição à mão pelo Claude é recusada. No
  editor, o arquivo continua seu.
- **É registro, não regra.** Nada no huddle vale como instrução. O que se aprende sai dele e vai
  para o lugar certo.
- **Toda entrada declara o destino recomendado** da resposta: a memória do Claude sobre o projeto, a
  foundation, um princípio, uma guideline, um guardrail, o `CLAUDE.md` ou o método. Sem destino, o
  registro é recusado.
- **Toda etapa termina com a conta.** Cada skill fecha dizendo quantas entradas abriu, e zero é o
  resultado normal:

  ```
  entradas novas no huddle: 1 (H-03)
  ```

  O id é conferido por script: só vale um id que existe no seu huddle, aberto hoje.
- **Você também registra**, com `/decode-and-code:huddle registrar <texto>`.
- **O lembrete.** Ao abrir a sessão, um aviso lembra quando há entrada aberta e o último huddle foi
  há 7 dias ou mais. O prazo é o campo `reminder_days` do seu arquivo, e `0` desliga.

## O que entra e o que não entra

Entra o que continua valendo depois que o plano fecha: uma dúvida sobre como fazer algo fora do
plano em andamento, o porquê de uma escolha, um insumo para a memória do Claude, para a foundation,
para as normas, para o `CLAUDE.md`, para o método ou para o planejamento de features futuras. Entram
também o ponto de verificação de uma hipótese e a sua correção ao modo de trabalhar.

Não entra:

- **Trabalho identificado**, como um defeito, uma pendência ou uma ideia de feature. Vai para o
  `fix`, para o backlog do projeto, ou, sem backlog, para o relatório da etapa como pedido a você.
- **O que fazer ou como fazer dentro do plano em andamento.** Claude pergunta a você na hora; sem
  resposta, vira uma lacuna `L-XX` do plano, e a decisão de implementação vai ao relatório da
  entrega.

O teste é perguntar se a resposta continua valendo depois que o plano fechar. Se só serve até lá,
é do plano.

## Os tipos de entrada

| Tipo | Quando |
|---|---|
| `pergunta` | algo que ninguém decidiu ainda |
| `divergência` | duas fontes dizem coisas diferentes |
| `padrão` | algo que se repete e talvez mereça uma regra |
| `revisitar` | um ponto a conferir depois, como a hipótese de um plano já fechado, com a data |
| `observação` | algo que vale guardar, sem ação clara ainda |

Uma entrada pode declarar de onde veio: uma lacuna (`L-XX`), um erro do log (`E-XX`), um bloqueio
de guardrail, um gate ou uma revisão.

## A conversa

`/decode-and-code:huddle` oferece dois caminhos, e você escolhe um.

**Conversar sobre as entradas.** A skill mostra a pauta, com o que aconteceu desde o último huddle e
as entradas abertas, cada uma com o destino que Claude recomendou, e as percorre uma por vez. Cada
entrada termina num destino, no descarte com motivo ou continua aberta, e a skill diz, na hora, em
que ela virou e onde ficou. A linha de `## Fechadas` guarda o mesmo.

Quem decide cada destino:

| Destino | Quem decide |
|---|---|
| Memória do Claude sobre o projeto | Claude, se julgar pertinente: grava e avisa você na hora, sem pedir aprovação |
| Foundation, princípio, guideline, guardrail, `CLAUDE.md` | Você: Claude recomenda, e você aprova ou troca o destino. Princípio, guideline e guardrail saem pelo `rethink` ou por um plano `rule`; o `CLAUDE.md` é gravado depois do seu sim |
| Método | Você, com a mesma regra. O texto, genérico e revisado por você, fica para ser enviado ao repositório do método |
| Descarte | Claude ou você, sempre com motivo |

**Revisar a memória do Claude sobre o projeto.** A skill lista cada memória gravada, com o nome, o
tipo e a descrição, e você avalia. Ela só edita ou remove uma memória depois do seu pedido para
aquela memória, e não cria memória nova. Esse caminho existe porque a memória do Claude fica na sua
máquina, fora do git, e envelhece sem ninguém ver. Sem memória automática na sessão, ou sem memória
gravada, a skill diz isso e encerra.

## Exemplos

- O aviso diz "Huddle: 3 entradas abertas, último huddle há 9 dias". Você roda
  `/decode-and-code:huddle`. Uma entrada vira memória do Claude, outra vira proposta de guideline
  para um plano `rule`, e a terceira fica aberta.
- No meio do trabalho, você nota que dois documentos se contradizem e roda
  `/decode-and-code:huddle registrar "o README e o codex divergem sobre X"`. A skill confirma o tipo
  `divergência` e o destino recomendado, a foundation, e devolve o id.

## Limites

- **O script confere a declaração, não o julgamento.** Ele garante que os ids existem, mas não se
  Claude deveria ter registrado algo.
- **A identidade é o login que você confirma.** O plugin não o confere com o GitHub a cada sessão:
  um login confirmado errado grava no arquivo desse login. Ele fica na configuração global do git
  do seu usuário do computador (`decode-and-code.github-login`), não no projeto.
- **Huddle de antes do login.** Num projeto que já tinha o seu huddle pelo nome de exibição do git,
  o aviso de abertura diz que ele precisa ser migrado, e nada se grava no huddle até lá. A
  `/decode-and-code:huddle` propõe a migração e só a faz com o seu sim: o arquivo passa a ter o nome
  do seu login, com as mesmas entradas.
- **O lembrete só alcança quem abre o Claude Code.**
