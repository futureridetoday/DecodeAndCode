# decode-and-code

**Claude entende o problema antes de escrever código, e segue as regras do seu projeto do pedido à
entrega.**

[Início](README.md) · [Como funciona](docs/guide/workflow.md) · [Comandos](docs/guide/commands.md) ·
[Personalização](docs/guide/customization.md) · [Huddle](docs/guide/huddle.md) ·
[Instalação](docs/guide/install.md) · [FAQ](docs/guide/faq.md)

Plugin do Claude Code. Você traz um pedido, e Claude devolve primeiro uma proposta e depois um plano
com critério de aceite, tudo para a sua aprovação. Só então ele constrói, com o teste declarado
antes do código e a entrega aprovada por você.

## O problema

Quem usa Claude Code num projeto de verdade conhece estes três sintomas:

- **O pedido vira código cedo demais.** A solução sai antes de alguém perguntar de quem é o problema
  e qual é a menor versão que resolve.
- **A regra do projeto se perde.** O que foi combinado numa sessão não chega na próxima, e a decisão
  é tomada de novo, às vezes diferente.
- **A entrega não tem critério.** "Pronto" é quando o código roda, e não quando faz o que foi
  pedido.

## Como o decode-and-code resolve

| Problema | O que o DC faz |
|---|---|
| Código antes do entendimento | **Mindset de produto, do plano ao código.** Antes de propor, Claude pergunta de quem é o problema, qual é a hipótese e o que fica de fora. No código, entrega o mínimo que gera valor e se consegue verificar. O método mora no *codex*, que viaja no plugin |
| Regra que se perde entre sessões | **As regras do seu projeto, sempre presentes.** Princípios, guidelines e guardrails que você define e que valem em toda sessão, carregados no momento certo ou impostos por hook |
| Reinventar o que o projeto já tem | **Os recursos do projeto em cada fase.** As skills, os servidores MCP e as instruções que o projeto já tem entram pelo nome no planejamento e são usados no código, nunca copiados |
| Entrega sem critério | **Teste antes, aprovação depois.** Cada entrega nasce com o critério de aceite e o teste que o confere. Está pronta quando o teste passa e você aprova |
| O que ninguém decidiu ainda | **O huddle.** A memória escrita do projeto: o que se aprende sobre ele fica registrado para qualquer agente ler, e você acompanha como essa memória evolui |

## O que é seu e o que é do plugin

O plugin traz o **mecanismo** e o **método**. As **regras** são do seu projeto e ficam nele. Cada
camada tem um teste que diz onde uma regra mora:

| Camada | O que é | O teste | Exemplo |
|---|---|---|---|
| **Princípio** | A direção do projeto, pela qual se julga cada decisão. No máximo 5, o ideal é 3, carregados sempre | Uma equipe competente poderia ignorá-lo e ainda fazer bom trabalho? Se sim, não é princípio | "Código é custo: só existe se eliminar dor real e mensurável" |
| **Guideline** | Uma diretriz técnica que vale para os arquivos de um caminho | Ela vale só para parte do código? Então é guideline, carregada quando Claude toca naqueles arquivos | "Em `src/api/**`, toda rota valida a entrada com o schema" |
| **Guardrail** | Uma regra que não pode depender de Claude lembrar | Se Claude esquecer, o dano é inaceitável? Então é guardrail, e um hook bloqueia a ação | "Nunca escrever em `.env`" |

Além das três, a **foundation** registra o padrão de código e o mapa dos recursos do projeto: só
entra o que está instalado no projeto, em `.claude/skills/`, `.claude/commands/`, `.claude/agents/` ou
`.mcp.json`; o que está só no seu `~/.claude/` ou num plugin do usuário fica de fora. O
`setup` monta tudo isso com você: pode conduzir uma entrevista de perguntas fechadas, em que os
princípios saem das suas respostas, e só grava depois de uma revisão e do seu sim.
[Como personalizar →](docs/guide/customization.md)

## O huddle

O huddle é o ponto entre o chat e a memória escrita do projeto. Cada pessoa tem o seu, e nada nele
vale como regra: é registro.

Entra nele só o que continua valendo depois que o plano fecha. O trabalho do plano em andamento, os
defeitos e as ideias de feature têm outro lugar. Toda entrada declara o destino recomendado da
resposta, e toda etapa termina dizendo quantas entradas abriu, que muitas vezes são zero. Você
também registra as suas.

```
entradas novas no huddle: 1 (H-03)
```

Quando vocês conversam, você escolhe entre conversar sobre as entradas e revisar a memória do Claude
sobre o projeto. Cada entrada termina num destino, que Claude diz onde ficou, ou num descarte com
motivo.
[Como o huddle funciona →](docs/guide/huddle.md)

## Começo rápido

1. **Instale**, no Claude Code:

   ```
   /plugin marketplace add futureridetoday/DecodeAndCode@main
   ```

   ```
   /plugin install decode-and-code@future-ride-today
   ```

2. **Prepare o projeto** com `/decode-and-code:setup`. Ele inicia o seu huddle e monta, com você, os
   princípios, a foundation, as guidelines e os guardrails, e só os grava depois de uma revisão.
3. **Traga um pedido** com `/decode-and-code:decode <pedido>`.

[Instalação completa, escopo de projeto e atualização →](docs/guide/install.md)

## Comandos (8)

| Comando | Quando usar |
|---|---|
| `/decode-and-code:setup` | Primeiro uso no projeto, ou quando o aviso de abertura pede |
| `/decode-and-code:decode <pedido>` | Para começar qualquer trabalho: vira proposta para a sua aprovação |
| `/decode-and-code:review-plan <plano>` | Proposta aprovada: vira plano técnico, com histórias e critérios |
| `/decode-and-code:derive <plano>` | Plano médio ou grande aprovado: prepara as unidades |
| `/decode-and-code:code <unidade ou plano>` | Executa uma unidade, ou as tarefas de um plano pequeno |
| `/decode-and-code:code aprovar <unidade ou plano>` | Você testou a entrega e a aprova |
| `/decode-and-code:diagnose <defeito>` | Algo que deveria funcionar não funciona |
| `/decode-and-code:huddle [registrar <texto>]` | Conversar sobre as entradas abertas, ou registrar uma |
| `/decode-and-code:rethink [o que mudou]` | O projeto mudou de rumo, e as regras precisam acompanhar |

O `code aprovar` é um modo do `code`; por isso são 8 comandos e 9 linhas.
[Cada comando em detalhe →](docs/guide/commands.md)

## Quero…

| Quero… | Vá para |
|---|---|
| entender o caminho do pedido à entrega | [Como funciona](docs/guide/workflow.md) |
| saber o que cada comando faz e grava | [Comandos](docs/guide/commands.md) |
| criar um princípio, uma guideline ou um guardrail | [Personalização](docs/guide/customization.md) |
| entender o huddle | [Huddle](docs/guide/huddle.md) |
| instalar, atualizar ou migrar da 2.x | [Instalação](docs/guide/install.md) |
| uma resposta rápida | [FAQ](docs/guide/faq.md) |

## Quando usar e quando não usar

**Use** para qualquer mudança que você revisaria antes de ir para o repositório: uma feature, uma
correção, uma limpeza ou uma regra nova do projeto. O tamanho do plano acompanha o pedido. Um pedido
pequeno vira uma lista de tarefas, sem cerimônia.

**Não use** para uma pergunta sobre o código, para uma mudança de uma linha que você já sabe qual é,
ou para um experimento que não vai para o repositório. Nesses casos, fale direto com o Claude.

## Como saber que está funcionando

- Ao abrir a sessão, um aviso lembra o que está pendente: o setup, o huddle atrasado ou uma migração.
- Antes de qualquer código, aparece uma proposta em `docs/plan/_inbox/` esperando o seu sim.
- Claude para e pergunta nas aprovações, e não segue sem você.
- Um guardrail barra a ação e diz qual regra a barrou.
- Cada etapa termina com `entradas novas no huddle: N`.

## Evidência

- O método nasceu de uma skill medida em uso: 15 de 15 unidades executadas em sessões novas, sem
  uma pergunta sobre o conteúdo da unidade.
- Antes da 3.0, o plugin rodou numa cópia de um projeto real que já usava o método, da migração ao
  code. Os erros que esse teste achou foram corrigidos antes da release.
- Antes da 3.1, a entrevista do setup rodou num projeto novo e num projeto real, cada um seguido de um
  `rethink`. Das regras sugeridas, quem respondeu aceitou 5 de 7 no primeiro e 6 de 6 no segundo, e
  os erros achados foram corrigidos antes da release.

## Licença e contribuição

[MIT](LICENSE). Para rodar os testes e manter o plugin, veja [Contribuir](CONTRIBUTING.md).
