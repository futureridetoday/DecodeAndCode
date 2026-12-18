# Como funciona

[Início](../../README.md) · **Como funciona** · [Comandos](commands.md) ·
[Personalização](customization.md) · [Huddle](huddle.md) · [Instalação](install.md) ·
[FAQ](faq.md)

Do pedido à entrega, Claude passa por etapas fixas, e você aprova cada passagem importante. O método
inteiro está no **codex**, que viaja no plugin. As skills o leem pelo título da seção, sem copiar.
Esta página resume. Quando ela e o codex diferem, vale o codex.

## O caminho de um pedido

| Etapa | O que acontece | Comando | Quem aprova |
|---|---|---|---|
| Entrada | Claude declara o tipo do pedido, com o motivo, e propõe o objetivo numa frase | `decode` | você confirma os dois |
| P1, decode | Claude escreve a **proposta**: o problema e de quem é, a hipótese, o mínimo que resolve, os riscos e o que fica de fora | `decode` | **P2**, você |
| P3, revisão | A proposta vira **plano técnico**: histórias com critério de aceite, porte, independência, decisões e tarefas ou unidades | `review-plan` | **P4**, você. O plano recebe número |
| P5, derive | No médio e no grande, cada unidade fica pronta para rodar numa sessão nova, sem a conversa | `derive` | você aprova as unidades juntas |
| P6, code | Claude escreve o teste e o código pelo critério de aceite | `code` | — |
| P7, entrega | Você testa a entrega | `code aprovar` | **P7**, você |
| P8 | No grande, o teste do plano inteiro | — | aprovação final |

No pequeno e no médio, a aprovação da entrega (P7) já é a aprovação final.

## O mindset de produto, do plano ao código

O decode começa pelo problema e não pela solução. As perguntas que ele sempre faz vêm de referências
de produto conhecidas:

- De quem é o problema, e o que a pessoa quer realizar? (Jobs to Be Done)
- O problema foi entendido antes de escolher a solução? (Double Diamond)
- Qual é a hipótese, e como saberemos que deu certo? (Lean Startup)
- Valor, usabilidade, viabilidade técnica e de negócio estão cobertos? (os quatro riscos de Cagan)
- Quanto vale gastar, e o que fica de fora? (Shape Up)
- Dá para resolver sem código, e qual é a menor versão?

A proposta só vai à sua aprovação se passa em dois gates: **necessidade real** (o problema é de
alguém agora, e a hipótese tem sinal mensurável) e **mínimo viável** (é a menor versão que resolve, e
o que ficou de fora está escrito).

No código, a mesma disciplina continua:

- **Critério e teste antes do código.** Cada entrega nasce com o critério de aceite e o teste que o
  confere. O code não começa sem os dois.
- **Sessão nova, sem a conversa.** A unidade traz tudo de que precisa: a história, o critério, as
  tarefas, os arquivos, as guidelines dos caminhos, os recursos do projeto e as unidades de que
  depende. Isso se chama Definition of Ready.
- **Só o que foi pedido.** O code toca só os arquivos declarados. O que encontrar fora do escopo vira
  um pedido novo, um `fix` ou um item do backlog, nunca trabalho a mais nem entrada no huddle.
- **Parar em vez de improvisar.** Se a unidade não basta, Claude para e propõe o ajuste como
  **lacuna** (`L-XX`), registrada no plano. Antes de qualquer ação que não se desfaz, pede o seu sim.
- **O estado vem do teste.** Se a unidade está pronta é o teste que diz, por script. Ninguém escreve
  isso à mão.
- **Um commit por tarefa, o push depois do seu sim.** O code commita ao fim de cada tarefa e entrega
  um relatório. O push e o pull request só vêm depois que você aprova a entrega.

## Os recursos do projeto em cada fase

O projeto já tem skills, servidores MCP e instruções. O DC os usa pelo nome e nunca copia o conteúdo,
porque o recurso continua evoluindo no projeto.

- **No decode**, Claude lê a foundation, as rules e os guardrails, e registra no plano, numa tabela,
  os recursos que vai usar.
- **No derive**, cada unidade cita os recursos e as guidelines dos caminhos que toca.
- **No code**, Claude usa esses recursos, o padrão de código e as guidelines que carregam ao tocar
  os arquivos.

Um recurso sem permissão de uso, ou que só você roda, Claude pede para você rodar.

## O porte do plano

| Porte | Quando | Como se executa |
|---|---|---|
| Pequeno | Uma entrega que cabe na mesma sessão | Uma lista de tarefas, sem derive |
| Médio | Uma entrega que pede sessão nova | Uma unidade, com derive |
| Grande | Duas ou mais entregas | Uma unidade por entrega, com derive e teste do plano inteiro |

Primeiro se contam as entregas; depois, se a entrega única cabe na sessão. Na dúvida, vale o menor.
A revisão define o porte, e quando ele difere do que a proposta estimava, você vê a diferença no P4.

No **grande**, a proposta também traz as métricas de sucesso, as restrições numeradas (`R-NN`) e as
fases de entrega. Cada restrição precisa de dono: uma unidade, ou o teste do plano inteiro.

No médio e no grande, o **handoff** leva o plano a uma sessão nova e diz a ordem das unidades. Uma
unidade só começa depois que as unidades que ela cita em `## Depende de` tiveram a entrega aprovada.
As que não dependem uma da outra podem andar em paralelo.

## Os tipos de pedido

| Tipo | O trabalho | O que aceita a entrega |
|---|---|---|
| `feature` | capacidade nova | o teste de cada entrega, que verifica os critérios das histórias |
| `fix` | corrigir um defeito | o teste que reproduz o defeito, vermelho antes e verde depois |
| `remove` | tirar o que não se usa | os testes passam, e o código diminui |
| `refactor` | mudar a forma sem mudar o comportamento | os testes passam sem alterar teste existente |
| `rule` | mudar princípio, guideline ou guardrail | a sua aprovação |
| `chore` | produzir um artefato de apoio | o artefato existe e funciona |
| `spike` | responder a uma pergunta | a resposta registrada, sem código de produção; nunca grande |

Um defeito é um comportamento especificado que não se cumpre. Na dúvida entre `fix` e outro tipo, o
plano começa como `fix`, e o diagnóstico confirma.

## A correção

O tipo `fix` tem um caminho mais curto, sem proposta, conduzido pelo comando `diagnose`:

1. **C1, diagnóstico.** Claude reproduz o defeito e escreve o plano mínimo.
2. **C2.** Você aprova o plano mínimo.
3. **C3, code.** Começa pelo teste que reproduz o defeito, que falha antes do ajuste.
4. **C4.** O mesmo teste passa depois do ajuste. Você aprova.

## Onde ficam os planos

Todos os planos ficam juntos em `docs/plan/`, ou na pasta configurada no projeto.

- **A proposta** nasce em `docs/plan/_inbox/`.
- **Na aprovação P4**, o plano recebe um número de 4 dígitos e passa para a raiz dos planos.
- **O formato depende do porte:** o pequeno é um arquivo; o médio e o grande são uma pasta, com o
  plano e as unidades.
- **O índice `_planos.md`** lista os planos aprovados, com a situação de cada um, calculada por
  script.
- **Em `docs/plan/system/`** ficam a foundation e o huddle.

Um plano escrito antes da 3.0, sem `format_version`, continua lido pela regra antiga. Ele só é
atualizado quando você quer revisá-lo, derivá-lo ou executá-lo.
