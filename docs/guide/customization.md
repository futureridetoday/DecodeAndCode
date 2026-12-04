# Personalização

[Início](../../README.md) · [Como funciona](workflow.md) · [Comandos](commands.md) ·
**Personalização** · [Huddle](huddle.md) · [Instalação](install.md) · [FAQ](faq.md)

O plugin traz o mecanismo e o método. As regras são do seu projeto: ficam nele, versionadas, e nunca
viajam com o plugin. São três camadas de regra, a foundation e os recursos do projeto.

| Camada | O que é | Onde fica | Como vale |
|---|---|---|---|
| Princípio | A direção do projeto, pela qual se julga cada decisão | uma seção em `.claude/rules/principles.md` | carrega em toda sessão |
| Guideline | Uma diretriz técnica para os arquivos de um caminho | um arquivo em `.claude/rules/<nome>.md`, com `paths:` | carrega quando Claude toca arquivos do caminho |
| Guardrail | Uma regra que não pode depender de Claude lembrar | uma regra em `.claude/guardrails.json` | um hook bloqueia a ação, qualquer que seja a decisão de Claude |
| Foundation | O padrão de código e o mapa de recursos do projeto | `docs/plan/system/foundation.md` | o decode e o derive a leem quando precisam |

## De onde vêm as regras do setup

No primeiro uso as regras não saem do nada. O plugin traz um **catálogo** de guidelines e guardrails
universais, e o `setup` pergunta o contexto do projeto — estágio, horizonte, quem o mantém, dados,
exposição e custo do erro — para saber quais valem. Cada regra mostra o que **evita**, em linguagem de
produto, e você a aprova ou rejeita antes de qualquer gravação.

- **Entra** é a regra que vale para as suas respostas e vai ao pacote; **sugerida** o Claude oferece
  uma por vez.
- **Gerada** é a guideline que o Claude propõe para o que o catálogo não cobre, citando a sua
  resposta. Guardrail nunca é gerado, nem no `setup` nem no `rethink`: vem do catálogo ou de você.
- **Já coberta** é o guardrail do catálogo cujo exemplo proibido um guardrail do projeto já barra. Ele
  aparece com o nome do que já existe, e você decide se ainda acrescenta algo.
- Cada regra aceita registra as respostas de que depende, em `docs/plan/system/setup.md`, e o setup
  anota a versão do catálogo que você viu.
- O catálogo não tem nada do seu projeto, e a regra gerada nunca volta a ele.

## As três portas

Princípios, guidelines e guardrails só mudam por três portas, todas com o seu sim:

- **O `setup`**, no primeiro uso.
- **O `rethink`**, depois de uma mudança de rumo, revendo o conjunto.
- **Um plano do tipo `rule`**, pelo `decode`, para mudar um item.

O huddle pode propor uma mudança, mas quem a grava é uma dessas portas. Ninguém edita as regras à
mão fora delas.

## Princípio

**O teste:** uma equipe competente, trabalhando neste projeto, poderia rejeitá-lo e ainda fazer bom
trabalho? Se **não**, é princípio. Se **sim**, é guideline.

- No máximo 5, e o ideal é 3. Cada um carrega em toda sessão.
- O primeiro sai do objetivo do projeto, que você declara no setup. Os demais podem sair das trocas
  que você faz entre qualidades na entrevista do setup, ou do que você diz que nunca pode ser violado.
- Cada princípio tem um **enunciado**, uma frase curta, e um **teste**: a condição verificável que
  uma mudança mostra para cumpri-lo. O teste nunca é "a mudança aproxima o projeto do objetivo".
- Criar um princípio é decisão deliberada e rara. Ele não muda por conveniência.

```markdown
## Marca nova não exige código novo

**Enunciado:** cada marca é configuração, não código.

**Teste:** adicionar uma marca muda só os tokens vindos do design.
```

**Não faça:** um arquivo novo por princípio (o lugar é uma seção de `principles.md`), nem um
princípio com `paths:`, que com escopo de arquivo vira guideline.

## Guideline

**Quando criar:** quando duas sessões fizeram a mesma coisa de formas diferentes porque nada dizia
qual era a certa. Uma guideline se cria por evidência de falha, não por elegância. No primeiro uso,
sem histórico, ela nasce da stack e do objetivo do projeto.

- **Um arquivo por guideline**, em `.claude/rules/`, com `paths:` apontando para os arquivos onde
  vale.
- **A `description` diz quando ela vale.** É o texto que o modelo lê para decidir se ela é relevante.
- **Cada caminho casa ao menos um arquivo que existe.** Um caminho que ainda não existe se grava
  marcado como aguardando.
- **Pode nomear os recursos do projeto** que valem naqueles caminhos.
- **Uma arquitetura que o projeto adota**, como a Clean Architecture, entra como guideline.
- **O que já está imposto não vira guideline:** se o `CLAUDE.md`, o `AGENTS.md` ou um linter já
  impõe, a guideline não repete.

```markdown
---
name: api-validation
description: Vale ao criar ou editar rotas da API.
paths:
  - src/api/**/*.ts
---

Toda rota valida a entrada com o schema antes de tocar o banco.
```

Desligar uma guideline sem apagá-la é movê-la para `.claude/rules-off/`.

**Para conferir que ela carrega:** abra uma sessão nova e toque um arquivo do caminho. O log de
ativação, em `.claude/log/eventos.jsonl`, mostra cada instrução carregada e o motivo. Uma guideline
que carrega só no início da sessão, sem casar caminho, está com o escopo errado.

## Guardrail

**Quando criar:** quando um incidente mostrou o limite que faltava. No primeiro uso, ele nasce de uma
decisão explícita do time que desvia do padrão da stack. O guardrail formaliza o que o trabalho
**já respeita**: se o código ainda viola a regra, conserte o código antes.

Uma regra tem quatro partes:

| Campo | O que é |
|---|---|
| `nome` | o identificador curto, que aparece na recusa |
| `ferramenta` | regex contra o nome da ferramenta, como `Write` ou `Bash` |
| `detector` | regex contra o conteúdo da chamada. É o que separa a chamada proibida da permitida |
| `mensagem` | o motivo mostrado na recusa |

**A precisão do `detector` é o ponto.** Frouxo demais bloqueia trabalho legítimo; estreito demais
deixa passar o que devia pegar. Por isso todo guardrail entra com dois casos que o provam: uma
chamada **proibida**, que ele precisa negar, e uma **permitida**, que ele precisa liberar. A regra só
é gravada se separa os dois.

A primeira regra cujos dois regex casam decide a recusa. Uma regra malformada faz o guardrail
**falhar aberto**: libera tudo e avisa. Guardrail que trava o trabalho por defeito próprio é
obstáculo, não proteção.

**Não faça:** guardrail para o que é guideline. Guardrail nega uma ação; guideline orienta como
fazer. Se não dá para checar por regex, é guideline.

## Foundation e recursos do projeto

A **foundation** registra o que o DC precisa para trabalhar como alguém do time e que não tem outro
lugar:

- **o padrão de código** do projeto, ou o nome do recurso onde ele já mora;
- **o mapa de recursos:** as skills, os servidores MCP e as instruções que o projeto já tem.

Cada recurso tem a **permissão de uso**, que você dá no setup: se Claude pode chamá-lo sem perguntar
ou se só você o roda. Quando ações do mesmo recurso têm riscos diferentes, um guardrail separa a de
risco.

O DC usa cada recurso **pelo nome e nunca copia o conteúdo**, porque o recurso continua evoluindo no
projeto. Cada plano registra, numa tabela, os recursos que usa. Depois do setup, só o `rethink`
inclui um recurso no mapa ou o retira dele.

## Editar e arquivar

- **Editar** é mudar o texto ou o caminho de um item que continua valendo. Ele mantém o nome e o
  lugar, e a versão nova só entra se passa no lint.
- **Arquivar** é tirar um item que deixou de valer. Ele vai para `.claude/archive/` com a data, o
  autor e o motivo, e o nome fica reservado. Arquivar nunca apaga: planos antigos podem citar o item,
  e a unidade que cita um item arquivado passa a mostrar quando e por que ele saiu.
- **Trazer de volta** usa o mesmo nome. Um guardrail precisa de um par proibido e permitido novo.
- **Renomear** é arquivar e criar outro.

**Regras do catálogo depois do setup.** Uma regra do catálogo volta a ser oferecida pelo `rethink`
quando ela vale para as suas respostas e você ainda não a decidiu: seja porque o catálogo ganhou a regra,
seja porque uma resposta mudou. A regra que você rejeitou não volta como nova; ela só reaparece quando o
`rethink` revisita o que foi rejeitado. Quem fez o setup antes da entrevista a responde pelo `rethink`.

Fora de uma mudança de rumo, um ajuste pontual entra por um plano do tipo `rule`. Depois de uma
mudança de rumo, use o `rethink`.
