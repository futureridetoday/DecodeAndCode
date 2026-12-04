---
# about
name: bench-referencias-onboarding
type: doc
project: DecodeAndCode
description: "Bench das referências do estudo do onboarding da norma: o que cada uma confirma ou contesta nas hipóteses V1 a V8, os aprendizados e os candidatos a backlog de evolução do DC"
tags: [setup, onboarding, norma, bench, referencias, estudo]

# history
author: "Bortoli e Claude"
created: 2026-12-01
status: draft
version: 0.1.0
updated: ""

# system
scope: project
auto_load: false
dependencies: []
---

# Bench de referências do onboarding da norma

> **O que é.** A pesquisa das referências citadas no [estudo do onboarding da
> norma](estudo-onboarding-da-norma.md), feita em 2026-12-01 com o plano aprovado pelo humano. O
> objetivo não é catalogar: cada achado confirma, contesta ou refina uma hipótese do estudo (V1 a
> V8), ou vira candidato a backlog do DC.
>
> **Como.** Fonte primária primeiro (documentação oficial, repositório, relatório técnico). Livro e
> norma paga entram por resumo de terceiros, marcado. Todas as fontes foram acessadas em
> 2026-12-01; as citações são curtas, e o resto é resumo. Os PDFs do SEI e o worksheet de Mark
> Richards foram lidos localmente com `pdftotext`.
>
> **Marcas.** **[primária]** fonte oficial ou do próprio autor; **[secundária]** resumo de terceiros;
> **[Claude]** leitura ou recomendação nossa, não afirmação da fonte.

## Resultado das hipóteses

| # | Hipótese do estudo | Resultado | Por quê, em uma linha |
|---|---|---|---|
| V1 | Regras com condição sobre facetas geram a árvore sozinhas | **Confirmada em parte** | Kconfig mostra uma pergunta só quando a condição dela é verdadeira, e o FODA escolhe pelo que preocupa o usuário. Nenhuma das duas escolhe a próxima pergunta pela informação que ela traz: essa parte do motor é nossa e não tem precedente |
| V2 | Preset são respostas salvas | **Confirmada** | O *miniconfig* do Kconfig é um arquivo só com as respostas de interesse, e o motor completa o resto pelas dependências e pelos padrões |
| V3 | Pergunta de troca revela prioridade melhor que pergunta de importância | **Contestada em parte** | O ATAM confirma que a prioridade sai de importância e dificuldade, por votação. O *Mom Test* contesta a forma: pergunta hipotética ("você preferiria…?") gera resposta inflada; o que vale é o fato concreto do passado |
| V4 | Princípio com teste nasce de um cenário mensurável | **Confirmada** | No ATAM, cenário bem formado tem estímulo, ambiente e resposta mensurável, e os cenários priorizados viram casos de teste da análise |
| V5 | No máximo três características guiam o projeto | **Confirmada e refinada** | O worksheet de Richards: até 7 características que guiam, das quais se escolhem 3; as implícitas ficam à parte; o que não entrou vai para "outras consideradas" |
| V6 | A norma pode ser criada por entrevista antes do código | **Contestada em parte** | O Spec Kit cria a constituição a partir do que a pessoa digita no comando, ou infere do repositório; não há entrevista. Mas proíbe inventar padrão só para preencher o template, o que confirma o princípio do estudo |
| V7 | Instrução escopada por padrão de arquivo funciona; projeto em andamento se lê por inferência | **Confirmada** | O Kiro tem inclusão `fileMatch` com lista de globs, como o `paths:` das guidelines, e gera os arquivos de base analisando o repositório |
| V8 | A condição pode ser só igualdade e lista | **Contestada** | Kconfig, Backstage e FODA usam ao menos `=`, `!=`, negação, "e" e "ou", e o FODA precisa de "exige" e "exclui". Igualdade e lista não bastam |

## Por referência

### GitHub Spec Kit

**O que é.** Um kit de desenvolvimento guiado por especificação. A *constituição* é o arquivo
`.specify/memory/constitution.md`, criado uma vez por projeto pelo comando `/speckit-constitution`.

**O que a pesquisa mostrou:**

- **[primária] Template.** O template tem o nome do projeto, *Core Principles* com 5 slots (nome e
  descrição, sem campo de justificativa), duas seções livres, *Governance* e a linha de versão
  (*Version*, *Ratified*, *Last Amended*).
- **[primária] Criação.** O comando usa o que a pessoa escreveu no argumento e, onde faltar, infere
  do repositório (README, docs, constituição anterior). Não há entrevista. Os princípios precisam
  ser declarativos e testáveis, com MUST e SHOULD, e a justificativa aparece quando não é óbvia.
- **[primária] Evolução.** A constituição tem versão semântica: MAJOR quando um princípio sai ou é
  redefinido, MINOR quando entra um princípio, PATCH quando muda só a redação. Cada mudança gera um
  *Sync Impact Report* para revisão humana.
- **[primária] Uso posterior.** O plano confere a conformidade com a constituição em *gates*, que
  são checklists para o modelo, não bloqueio por código. Os templates dependentes leem a
  constituição na hora de rodar, sem cópia.
- **[primária] Projeto em andamento.** O guia de projetos existentes manda escrever princípios que
  já são verdade no repositório ou que o time concordou explicitamente em adotar, usando como
  evidência o README, as decisões de arquitetura, o guia de contribuição e o CI. E traz a frase
  "Do not invent standards merely to fill the constitution template". Também recomenda não
  documentar o sistema inteiro como primeiro passo.
- **[primária] Preset.** No Spec Kit, *preset* é uma camada de customização (templates,
  terminologia, padrões da organização), não um conjunto de respostas.

**Aprendizado [Claude].** É a referência mais próxima do DC e confirma três escolhas já feitas: o
teto de 5 princípios, a recusa de regra sem evidência e a leitura que consulta a norma sem copiá-la.
Ela não tem nada de entrevista nem de facetas, e é aí que a proposta do DC vai além. Duas ideias
para importar: versão semântica da norma, com um relatório do que mudou, e uma *Scope Guard* (o
comando de norma não implementa nada; o pedido de código vira intenção adiada).

**Fontes.** https://github.com/github/spec-kit;
https://github.com/github/spec-kit/blob/main/templates/commands/constitution.md;
https://github.com/github/spec-kit/blob/main/templates/constitution-template.md;
https://github.com/github/spec-kit/blob/main/spec-driven.md;
https://github.github.io/spec-kit/how-to/existing-projects.html.

### Kiro, steering

**O que é.** Arquivos markdown que dão ao agente o conhecimento persistente do projeto, em
`.kiro/steering/` (workspace) ou em `~/.kiro/steering/` (global).

**O que a pesquisa mostrou:**

- **[primária] Arquivos de base.** São três: `product.md` (propósito, público, objetivos),
  `tech.md` (stack e restrições) e `structure.md` (organização, nomes, decisões de arquitetura). São
  gerados por um botão no IDE, que analisa o repositório. A documentação não diz quais arquivos ele
  lê, e o fluxo é o mesmo para projeto novo e existente.
- **[primária] Inclusão.** Há quatro modos: `always`, o padrão; `fileMatch`, com um glob ou uma
  lista de globs; `manual`, chamado no chat; e `auto`, em que o agente decide pela descrição.
- **[primária] Camadas.** A instrução do workspace vence a global. O steering de equipe chega por
  MDM ou por um repositório central.
- **[primária] Boas práticas.** Um domínio por arquivo, nomes claros, o porquê das decisões e não
  só o quê, exemplos de código e revisão como código. Nenhum preset por tipo de projeto, só
  sugestões de arquivos comuns (API, testes, segurança).
- **[primária] Aprendizado com PR.** Na versão web, o agente aprende com os comentários de PR de quem
  criou a tarefa.

**Aprendizado [Claude].** Confirma o escopo por caminho (V7) e o porquê de cada regra. O
`product`, `tech` e `structure` do Kiro equivalem ao perfil do DC mais o padrão de código, o que
mostra que essa parte o setup já cobre. O steering de equipe por repositório central é o
precedente do catálogo de organização. E o aprendizado com comentário de PR é uma fonte de evidência
para projeto em andamento que o DC ainda não usa.

**Fontes.** https://kiro.dev/docs/steering/; https://kiro.dev/docs/specs/;
https://kiro.dev/docs/hooks/; https://kiro.dev/docs/getting-started/first-project/.

### Feature models (FODA, Kang et al., 1990)

**O que é.** O método de análise de domínio do SEI que introduziu o *feature model*: uma árvore de
características com obrigatórias, opcionais e alternativas, mais regras de composição.

**O que a pesquisa mostrou:**

- **[primária] Regras de composição.** O que o diagrama não expressa vai em regras: "requires" para
  o que precisa vir junto e "mutually exclusive with" para o que não pode vir junto.
- **[primária] Escolha pelo que preocupa.** O relatório diz que a seleção de opcionais e alternativas
  não é arbitrária: ela segue os objetivos e as preocupações do usuário final. O exemplo é o
  comprador de carro preocupado só com consumo, que leva câmbio manual e o menor motor.
- **[primária] Evolução.** Uma nota registra que, na publicação, um carro passou a oferecer os dois
  câmbios ao mesmo tempo: alternativas deixam de ser exclusivas com o tempo.
- **[secundária] Análises.** Detectar modelo vazio (nenhuma configuração válida) e característica
  morta (que nenhuma configuração alcança). A semântica é uma fórmula booleana.

**Aprendizado [Claude].** A faceta do DC deve ser uma preocupação de quem usa, não uma opção
técnica: a pergunta é "o que importa", e a regra técnica sai da resposta. Do lado do catálogo, as
análises de modelo vazio e de característica morta viram um lint: regra que nenhuma combinação de
respostas ativa e condição que se contradiz.

**Fontes.** https://www.sei.cmu.edu/library/feature-oriented-domain-analysis-foda-feasibility-study/
(relatório CMU/SEI-90-TR-21, lido em PDF); https://en.wikipedia.org/wiki/Feature_model [secundária].

### Kconfig

**O que é.** A linguagem de configuração do kernel Linux, navegada pelo `make menuconfig`.

**O que a pesquisa mostrou:**

- **[primária] Visibilidade.** Uma opção só aparece quando a expressão de `depends on` dela é
  verdadeira, e os filhos só aparecem se o pai estiver visível.
- **[primária] Padrão.** O padrão só vale se a pessoa não respondeu, e o primeiro padrão visível
  ganha. Por política, o padrão é desligado, para não inchar o build.
- **[primária] `select` e `imply`.** `select` força uma opção sem olhar as dependências dela, e a
  documentação aponta o abuso disso como armadilha. `imply` é a versão fraca, que sugere sem forçar.
- **[primária] Respostas parciais.** Um *miniconfig* guarda só as respostas de interesse, e o motor
  completa o resto.
- **[primária] Evolução.** O atributo `transitional` migra nomes antigos, e a documentação avisa que
  reaproveitar uma configuração antiga não garante uma configuração boa na versão nova.
- **[primária] Limites.** Não há resolução recursiva de dependência nem semântica formal única. A
  expressão aceita `=`, `!=`, comparações, `!`, `&&` e `||`.

**Aprendizado [Claude].** Confirma V2 (preset como respostas parciais que o motor completa) e
contesta V8 (precisa de "não", "e" e "ou"). Três lições para o motor: padrão desligado, que é o
"nenhuma regra sem resposta"; separar a regra que impõe da que sugere, como `select` e `imply`; e
proibir regra que force outra sem checar a condição dela.

**Fontes.** https://docs.kernel.org/kbuild/kconfig-language.html;
https://docs.kernel.org/kbuild/kconfig.html.

### Backstage Software Templates

**O que é.** Os templates de criação de projeto do Backstage, definidos em YAML, com o formulário em
JSON Schema.

**O que a pesquisa mostrou:**

- **[primária] Perguntas.** Cada passo de `parameters` é um JSON Schema renderizado como página.
- **[primária] Condição.** Um campo aparece por `dependencies` com `if`/`then`, e um passo inteiro
  aparece por `when`. Valor de passo escondido sai das respostas finais.
- **[primária] Revisão.** Antes de executar, a pessoa vê uma tela de revisão e pode voltar e mudar
  qualquer resposta. "Start Over" refaz com as mesmas respostas.
- **[primária] Limite.** O campo que controla um `when` precisa ser validado num passo anterior sem
  condição, senão a pessoa consegue pular passos. A documentação não trata de versão de template nem
  de atualizar projetos já criados.
- **[primária] "Golden path".** O termo não aparece na documentação lida. O site fala em padronizar
  as ferramentas com as boas práticas da organização.

**Aprendizado [Claude].** A tela de revisão é a peça que falta no onboarding: antes de gravar, a
pessoa vê as respostas e as regras que elas geram, e pode voltar. A ressalva sobre o campo de
controle vale para o motor: faceta que decide outras precisa ser respondida antes.

**Fontes.** https://backstage.io/docs/features/software-templates/;
https://backstage.io/docs/features/software-templates/writing-templates;
https://backstage.io/docs/features/software-templates/input-examples;
https://backstage.io/docs/overview/what-is-backstage.

### ATAM e cenários de atributo de qualidade (SEI)

**O que é.** O método de avaliação de arquitetura do SEI, com nove passos.

**O que a pesquisa mostrou:**

- **[primária] Ordem.** Primeiro, os *business drivers* em linguagem de negócio, apresentados por
  quem decide (passo 2). Depois, a árvore de utilidade, que desce dos atributos de qualidade até
  cenários (passo 5). Depois, o grupo inteiro de stakeholders levanta e vota cenários (passo 7), e
  os mais votados viram casos de teste da análise (passo 8).
- **[primária] Cenário bem formado.** Deixa claro o estímulo, as condições do ambiente e a
  manifestação mensurável ou observável da resposta. Exemplo do relatório: latência de 100 ms como
  a medida de resposta importante.
- **[primária] Prioridade.** Cada cenário recebe importância e dificuldade, de baixa a alta
  (relatório de 2002).
- **[primária] Pontos de sensibilidade e de troca.** Ponto de sensibilidade é a propriedade crítica
  para atingir uma resposta de qualidade. Ponto de troca é o que afeta mais de um atributo. Um
  não-risco só continua não-risco enquanto as premissas não mudam.
- **[primária] Variante leve.** O *Quality Attribute Workshop* (QAW) serve antes de a arquitetura
  existir. Não foi lido por inteiro.

**Aprendizado [Claude].** Confirma V4: o princípio do DC pode ter a forma de um cenário (estímulo,
ambiente, resposta mensurável), e o teste do princípio é a resposta mensurável. E dá a ordem da
entrevista: objetivo do negócio primeiro, depois as qualidades, depois os cenários. A ideia de que
um não-risco depende de premissas vale para o rethink: quando a resposta de uma faceta muda, as
regras que dependiam dela se reavaliam.

**Fontes.** https://www.sei.cmu.edu/library/architecture-tradeoff-analysis-method-collection/;
relatórios CMU/SEI-2000-TR-004, CMU/SEI-98-TR-008 e CMU/SEI-2002-TN-005, lidos em PDF;
https://en.wikipedia.org/wiki/Architecture_tradeoff_analysis_method [secundária].

### ISO/IEC 25010

**O que é.** O modelo de qualidade de produto de software.

**O que a pesquisa mostrou:**

- **[secundária] Características.** Nove: adequação funcional, eficiência de desempenho,
  compatibilidade, capacidade de interação, confiabilidade, segurança, manutenibilidade,
  flexibilidade e *safety*, com 40 subcaracterísticas.
- **Não verificado.** O que mudou da versão de 2011, onde ficou o modelo de qualidade em uso e se há
  orientação de priorização. A página oficial da ISO recusou o acesso.

**Aprendizado [Claude].** Serve de espinha da taxonomia das qualidades, mas 9 características com 40
subcaracterísticas são demais para quem não é técnico. Para a pergunta, a lista de Richards, com
definição em linguagem simples, funciona melhor; a ISO fica por trás, para o catálogo.

**Fontes.** https://iso25000.com/index.php/en/iso-25000-standards/iso-25010 [secundária].

### Ford e Richards, *Fundamentals of Software Architecture*

**O que é.** Livro sobre arquitetura de software. O conteúdo do livro não foi lido: a página da
editora recusou o acesso. O que segue vem do site do próprio Mark Richards.

**O que a pesquisa mostrou:**

- **[primária] Worksheet de características.** As instruções: identificar no máximo 7
  características que guiam o projeto, escolher as 3 principais, tratar à parte as implícitas
  (viabilidade de custo e prazo, segurança, manutenibilidade, observabilidade), que viram
  principais quando são preocupação crítica, e listar em "outras consideradas" as que não entraram.
  O worksheet traz a definição de cada característica em uma linha, e características compostas,
  como agilidade (manutenibilidade, testabilidade e implantabilidade).
- **[primária] Katas.** Exercício em grupos de 3 a 5 pessoas. Um moderador faz o papel de cliente,
  e as fases são preparação, discussão, revisão pelos pares e votação.

**Aprendizado [Claude].** Confirma e refina V5. O formato dá ao onboarding uma forma pronta para as
qualidades: até 7 candidatas, 3 que guiam, as implícitas registradas e as descartadas guardadas
como "outras consideradas". Cabe no teto de princípios do DC.

**Fontes.** https://www.developertoarchitect.com/lessons/lesson112.html (worksheet, lido em PDF);
https://www.developertoarchitect.com/lessons/lesson102.html;
https://fundamentalsofsoftwarearchitecture.com/katas/.

### *The Mom Test* (Rob Fitzpatrick)

**O que é.** Livro sobre como conversar com clientes sem ouvir só o que se quer ouvir. O livro não
foi lido; o que segue vem de resumos.

**O que a pesquisa mostrou:**

- **[secundária] As três regras.** Falar da vida da pessoa, não da sua ideia; perguntar sobre fatos
  específicos do passado, não sobre generalidades nem sobre o futuro; falar menos e ouvir mais.
- **[secundária] Dados ruins.**
  - Elogios.
  - Enrolação: o genérico ("sempre", "nunca"), a promessa ("eu faria") e o hipotético ("eu
    poderia").
  - Ideias e pedidos.

  O antídoto é ancorar num caso concreto e, diante de uma ideia, perguntar a motivação por trás.
- **[secundária] Compromisso.** A conversa termina bem quando a pessoa cede algo que valoriza: tempo,
  reputação ou dinheiro.

**Aprendizado [Claude].** É a referência que mais corrige o estudo. "Carregar em 1,5 s com animação
simples ou em 4 s com vídeo de fundo?" é uma pergunta hipotética, e a resposta pode sair inflada.
Funciona melhor ancorar no concreto: "o que aconteceu da última vez que uma página de vocês ficou
lenta?", "como vocês resolvem isso hoje?". A pergunta de troca continua útil, mas como confirmação
depois do fato concreto, não como ponto de partida. E quando a pessoa pede um guardrail específico,
vale perguntar o motivo antes de formular.

**Fontes.** https://mtlynch.io/book-reports/the-mom-test/ [secundária];
https://www.shortform.com/blog/what-is-the-mom-test/ [secundária];
https://www.momtestbook.com/teachers [primária, só a estrutura dos capítulos].

## Candidatos a backlog

**[Claude]** Cada candidato diz o que muda no DC e de onde vem. **[humano]** A coluna *Destino* é a
decisão do humano, tomada item a item em 2026-12-02: entrar no [backlog](../_inbox/_backlog.md),
virar requisito do [onboarding](estudo-onboarding-da-norma.md) ou ser descartado.

| # | O que muda no DC | De onde vem | Destino |
|---|---|---|---|
| C-01 | **Lint do catálogo de presets:** regra que nenhuma combinação de respostas ativa, condição que se contradiz e ciclo entre regras | FODA (modelo vazio, característica morta); Kconfig (dependência recursiva) | Descartado |
| C-02 | **Tela de revisão antes de gravar:** as respostas e as regras que elas geram, com a opção de voltar e mudar qualquer resposta | Backstage | Requisito do onboarding |
| C-03 | **Duas forças de regra no catálogo:** a que entra sempre que a condição vale e a que só é sugerida | Kconfig (`select` e `imply`) | Requisito do onboarding |
| C-04 | **Versão semântica da norma do projeto, com relatório do que mudou** a cada setup e rethink | Spec Kit (versão e *Sync Impact Report*) | Backlog, `B-12` |
| C-05 | **Versão do catálogo:** o rethink lista as regras novas desde a versão que o projeto usou | Kconfig (`transitional`, aviso sobre configuração antiga) | Requisito do onboarding |
| C-06 | **Princípio na forma de cenário:** estímulo, ambiente e resposta mensurável, em que a resposta mensurável é o teste do princípio | ATAM | Descartado |
| C-07 | **Qualidades pelo formato do worksheet:** até 7 candidatas, 3 que guiam, as implícitas registradas e "outras consideradas" guardadas | Ford e Richards | Requisito do onboarding |
| C-08 | **Pergunta ancorada no fato concreto do passado**, com a pergunta de troca só como confirmação; e motivo antes de formular o que a pessoa pede | *The Mom Test* | Descartado |
| C-09 | **Ordem da entrevista:** objetivo do negócio, depois qualidades, depois cenários | ATAM | Requisito do onboarding |
| C-10 | **Evidência de projeto em andamento:** comentários de revisão de PR, decisões de arquitetura, guia de contribuição e CI | Kiro (aprende com PR); Spec Kit (guia de projetos existentes) | Backlog, `B-13` |
| C-11 | **Camadas de norma:** a da organização embaixo, a do projeto por cima, e o projeto vence | Kiro (global, workspace e equipe); Spec Kit (presets da organização) | Backlog, `B-14` |
| C-12 | **Reavaliação por premissa:** quando a resposta de uma faceta muda, o rethink reavalia as regras que dependiam dela | ATAM (não-risco depende de premissa) | Requisito do onboarding |
| C-13 | **Regra anti-enchimento escrita no setup:** não inventar padrão para preencher a norma | Spec Kit ("Do not invent standards…") | Backlog, `B-15` |

## Lacunas da pesquisa

- **Spec Kit:** o template do plano, onde ficam os *gates* da constituição, não foi lido.
- **FODA:** as análises automatizadas (Benavides et al., 2010) e a configuração em estágios
  (Czarnecki et al., 2004) não foram lidas.
- **Kconfig:** o comportamento exato de `olddefconfig` diante de uma opção nova não foi confirmado.
- **ATAM:** a forma de seis partes do cenário (fonte, estímulo, ambiente, artefato, resposta e
  medida) não apareceu nos relatórios lidos, que falam em estímulo, ambiente e resposta mensurável.
  O QAW não foi lido por inteiro.
- **ISO/IEC 25010:** só fonte secundária; o histórico da revisão de 2023 não foi confirmado.
- **Ford e Richards:** o livro não foi lido; a tabela que traduz preocupação de negócio em
  característica não foi encontrada em texto.
- ***The Mom Test*:** só resumos de terceiros.
