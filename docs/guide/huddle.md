# Huddle

[Início](../../README.md) · [Como funciona](workflow.md) · [Comandos](commands.md) ·
[Personalização](customization.md) · **Huddle** · [Instalação](install.md) · [FAQ](faq.md)

O huddle é o espaço de conversa entre Claude e você, para os dois aprenderem juntos sobre o projeto.
As regras guardam o que já foi decidido. O huddle guarda o resto: a pergunta em aberto, a
contradição contornada, o padrão que uma sessão sozinha não revela.

## Como funciona

- **Um huddle por pessoa**, identificada pelo nome no git. Fica em
  `docs/plan/system/huddle/<seu-nome>.md`, versionado.
- **É registro, não regra.** Nada no huddle vale como instrução. O que se aprende sai dele e vai
  para o lugar certo.
- **Claude registra quando:**
  - decidiu sozinho algo que muda o que quem usa vê;
  - duas fontes discordam;
  - contornou um problema em vez de corrigir;
  - rejeitou uma alternativa por uma premissa que pode mudar;
  - você o corrigiu.
- **Toda etapa termina com a conta.** Cada skill fecha dizendo quantas entradas abriu, mesmo que
  nenhuma:

  ```
  entradas novas no huddle: 1 (H-03)
  ```

  O id é conferido por script: só vale um id que existe no seu huddle, aberto hoje.
- **Você também registra**, com `/decode-and-code:huddle registrar <texto>`.
- **O lembrete.** Ao abrir a sessão, um aviso lembra quando há entrada aberta e o último huddle foi
  há 7 dias ou mais. O prazo é o campo `reminder_days` do seu arquivo, e `0` desliga.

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

`/decode-and-code:huddle` mostra a pauta, com o que aconteceu desde o último huddle e as entradas
abertas, e as percorre uma por vez. Cada entrada termina de um destes jeitos:

- **decidida**, com o lugar onde a decisão ficou, como as decisões de um plano;
- **proposta**, quando vira uma regra nova: um princípio, uma guideline ou um guardrail. O huddle não
  grava a regra. Ele fecha a entrada indicando a porta que vai gravá-la, o `rethink` ou um plano
  `rule`;
- **levada ao método**, quando é sobre o próprio decode-and-code. O texto, revisado por você, fica
  para ser enviado ao repositório do método;
- **descartada**, com o motivo;
- **mantida aberta**, para outra conversa.

## Exemplos

- O aviso diz "Huddle: 3 entradas abertas, último huddle há 9 dias". Você roda
  `/decode-and-code:huddle`. Uma entrada vira decisão no plano em andamento, outra vira proposta de
  guideline para um plano `rule`, e a terceira fica aberta.
- No meio do trabalho, você nota que dois documentos se contradizem e roda
  `/decode-and-code:huddle registrar "o README e o codex divergem sobre X"`. A skill confirma o tipo
  `divergência` e devolve o id.

## Limites

- **O script confere a declaração, não o julgamento.** Ele garante que os ids existem, mas não se
  Claude deveria ter registrado algo.
- **A identidade vem do nome no git.** Duas pessoas com o mesmo nome dividem o arquivo, e quem muda
  de nome ganha um arquivo novo.
- **O lembrete só alcança quem abre o Claude Code.**
