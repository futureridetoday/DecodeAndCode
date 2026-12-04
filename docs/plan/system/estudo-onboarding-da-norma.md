---
# about
name: estudo-onboarding-da-norma
type: doc
project: DecodeAndCode
description: "Proposta em discussão para o primeiro uso do DC: como a pessoa chega a princípios, guidelines e guardrails conectados ao projeto, em projeto novo e em projeto em andamento, por presets com facetas e pela escrita assistida"
tags: [setup, onboarding, norma, presets, facetas, estudo]

# history
author: "Bortoli e Claude"
created: 2026-12-01
status: draft
version: 0.7.0
updated: 2026-12-02

# system
scope: project
auto_load: false
dependencies: []
---

# Onboarding da norma: presets, facetas e escrita assistida

> **Estudo que sustenta o plano**
> [0027](../0027-add-norm-onboarding/0027-add-norm-onboarding.md), com a proposta (P2) e o plano
> técnico (P4) aprovados pelo humano em 2026-12-02. Onde os dois divergem, vale o plano: o gate B
> cortou da v1 o que está em *Próximos passos*. Nasce do setup do Brand Boost, em 2026-11-28, e dos itens `B-09`, `B-10` e
> `B-11` do [backlog](../_inbox/_backlog.md).
>
> **Autoria.** **[humano]** ideia ou decisão do humano; **[Claude]** recomendação ainda não
> confirmada; **[medido]** fato medido, com a fonte.

## Os dois problemas

**[humano]**

1. O DC não tem ferramentas, processos nem recursos adequados para **definir** princípios,
   guidelines e guardrails em projetos novos.
2. O DC não tem ferramentas, processos nem recursos adequados para **identificar** princípios,
   guidelines e guardrails em projetos que já estão em desenvolvimento.

**[humano]** Ler o projeto inteiro é inviável, e os poucos arquivos que o setup lê não trazem a
informação certa. Por isso a norma que ele propõe sai ruim e desconectada do projeto. No primeiro
uso, o DC precisa ajudar a pessoa a definir a norma.

**[humano]** A solução é definitiva e não depende de ferramenta de terceiros, como o AmFlow.

## O que já se sabe

- **[medido] O setup do Brand Boost terminou sem nenhum item de norma novo.** As seis sugestões foram
  rejeitadas: o princípio `skill-independe-do-motor`, o padrão de código, as guidelines `camadas` e
  `padrao-de-skill` e os guardrails `python310-explicito` e `plugin-sem-commands`. Cinco ficaram sem
  motivo declarado; a do princípio registra que a pessoa vai escrever os seus. A guideline `camadas`
  chegou a ser aprovada e foi rejeitada depois que o `criar-guideline` exigiu outro padrão de
  caminho. Fonte: `docs/plan/system/setup.md` do Brand Boost, seção *Decisões*.
- **[medido] O setup lê um recorte fixo:** os arquivos da tupla `FONTES` (`descoberta.py:21`), cada
  um até a linha 60 (`LINHAS_DO_TRECHO`, `descoberta.py:19`).
- **[medido] Ler tudo não cabe.** Ler o Brand Boost inteiro, sem `temp/`, custou 407.595 tokens: 117
  arquivos, 855.026 bytes, 0,477 token por byte, com só 68 conteúdos distintos (498.283 bytes). Numa
  janela de 200 mil tokens, a leitura não cabe. A correção que mandava ler tudo foi descartada pelo
  humano depois dessa medição.
- **[medido] A escrita assistida funciona para quem sabe o que quer.** O
  [0026](../0026-add-guided-norm-writing.md) entregou, no setup e no rethink, a escolha entre
  receber sugestões e escrever o item. No teste da entrega, numa cópia descartável do Brand Boost,
  um guardrail, um princípio e uma guideline foram descritos em palavras e gravados, e o Claude
  escreveu o regex sem pedi-lo. É a rota 1 desta proposta.
- **[medido] O mapa de recursos só enxerga o projeto.** Desde o
  [0025](../0025-fix-empty-resource-notice.md), o setup avisa quando não há recurso instalado no
  projeto e diz onde instalar.
- **[Claude] Hipóteses para as rejeições, não confirmadas:** fonte errada (a arquitetura descreve
  decisões de produto, não regras de trabalho); nível errado (decisões pontuais viraram guardrail);
  cedo demais (o código principal ainda não existia); e princípio que é da pessoa e não se descobre
  em artefato.

## A ideia: o setup vira um onboarding

**[humano]** O setup evolui para um onboarding, como a abertura de conta num banco. O obstáculo é o
domínio técnico de quem usa: parte das pessoas define guidelines e guardrails com precisão, com base
no código; a outra parte tem dificuldade de defini-los de um jeito que ajude o projeto. Por isso o
fluxo tem duas rotas:

- **Rota 1, escrever com a ajuda do Claude.** A pessoa preenche os princípios, as guidelines e os
  guardrails, e o Claude ajuda. Pede domínio técnico.
- **Rota 2, presets com árvore de decisão.** A pessoa escolhe um preset, e o Claude pede para
  especificar mais, sempre com opções, até poder recomendar guidelines e guardrails genéricos,
  tirados das stacks usadas nesse tipo de projeto. São genéricos, mas adequados para o início do
  planejamento.

**[humano] Exemplo da rota 2**, com três presets iniciais: desenvolvimento web, recurso para o
Claude e aplicativo iOS.

| Passo | O Claude pede | Opções | Escolha |
|---|---|---|---|
| 1 | O preset | Desenvolvimento web; recurso para o Claude; aplicativo iOS | Desenvolvimento web |
| 2 | O tipo de projeto web | Sistemas e SaaS; website; landing page | Landing page |
| 3 | O foco | Experiência: motion avançado, com áudio e vídeo; conversão: equilibra experiência e performance para facilitar a compra | Conversão |
| 4 | A base da interface | Design system próprio; sem design system, mas com definições de marca para UI | Design system próprio |
| 5 | O link do design system | — | — |

**[humano] Por que duas rotas.** Não há como mapear tudo o que pode ser desenvolvido. Quem não
encontra um preset adequado escreve a própria norma com a ajuda do Claude. A exceção seria um
princípio que sirva para tudo: no lugar do preset, o Claude pergunta até descobrir o que vai ser
desenvolvido.

## Refinamentos acordados

**[humano]** Aprovados em 2026-12-01:

- **Em projeto em andamento, o preset é hipótese, e o código confirma ou contesta.** As facetas que
  dá para detectar, como stack, framework, linter e configuração, se respondem sozinhas. Cada regra
  se confronta com o código só nos caminhos dela: se o código já a segue, ela entra como guideline
  com evidência; se a viola, a pessoa decide entre adotá-la, com um plano de correção, ou
  descartá-la. A leitura deixa de ser para descobrir e passa a ser para conferir, o que cabe no
  orçamento de contexto.
- **Toda regra diz o que evita**, numa linha, para quem não é técnico aprovar sabendo o que aprova.
  A aprovação é por pacote, com revisão item a item opcional.
- **O preset também recomenda recursos**, como um MCP do Figma ou uma skill de UI quando há design
  system.
- **Facetas no lugar de uma árvore com folhas**, com a ideia da árvore refinada, que é a seção
  seguinte.

## O modelo: facetas, parâmetros, regras e presets

**[Claude]** O exemplo da rota 2 mistura peças de natureza diferente. Separadas, cada uma tem um
papel:

| Peça | O que é | No exemplo |
|---|---|---|
| Faceta | Uma escolha que decide quais regras valem | web; landing page; conversão; design system próprio |
| Parâmetro | Um valor que preenche uma regra já escolhida | o link do design system |
| Regra | O item de norma, com a condição em que vale, o que evita e como conferir no código | "imagem sempre com dimensão declarada" |
| Preset | Respostas salvas: um atalho, não um pacote de regras | "Landing page de conversão" |

Cada regra declara em que condição vale, e a árvore sai daí:

```json
{
  "facetas": {
    "dominio": {"pergunta": "O que você vai construir?", "opcoes": ["web", "recurso-claude", "ios"]},
    "tipo_web": {"quando": {"dominio": ["web"]}, "opcoes": ["saas", "ecommerce", "website", "landing-page"]},
    "prioridade": {"quando": {"dominio": ["web"]}, "opcoes": ["experiencia", "conversao"]},
    "design_system": {"quando": {"dominio": ["web", "ios"]}, "opcoes": ["proprio", "marca", "nenhum"]}
  },
  "regras": [
    {
      "nome": "imagem-com-dimensao",
      "tipo": "guideline",
      "vale_quando": {"todos": [{"prioridade": ["conversao"]}, {"nao": {"estagio": ["exploracao"]}}]},
      "evita": "Imagem sem dimensão desloca o layout e derruba a conversão.",
      "como_conferir": "<img> sem width e height"
    },
    {
      "nome": "componente-pelo-design-system",
      "tipo": "guideline",
      "vale_quando": {"design_system": ["proprio"]},
      "pede": ["link_design_system"]
    }
  ]
}
```

A forma da condição é a decidida na pergunta 2, em *Perguntas decididas*.

**[Claude] O motor.** Um script escolhe como próxima pergunta a faceta que mais decide regras ainda
em aberto, e as perguntas param quando nenhuma resposta muda mais o resultado. Casar resposta com
condição é determinismo, e por isso fica em script; o Claude formula a pergunta e interpreta a
resposta livre. O parâmetro só é pedido quando uma regra escolhida precisa dele: o link do design
system aparece porque `componente-pelo-design-system` entrou.

**[Claude] O que se ganha:**

- uma regra serve a vários ramos: `imagem-com-dimensao` vale para landing page, e-commerce e SaaS de
  conversão sem se repetir;
- regra nova não mexe na árvore;
- a árvore encurta sozinha, porque só pergunta o que decide alguma coisa;
- preset custa uma linha;
- em projeto em andamento, as facetas detectadas respondem parte das perguntas, e `como_conferir`
  confronta a regra com o código.

## Um princípio que serve para tudo

**[Claude]** É a resposta à exceção que o humano levantou. O motor aplica um princípio que vale para
qualquer projeto:

> **Nenhuma pergunta que não decida uma regra. Nenhuma regra sem uma resposta que a justifique.**

Com catálogo, o script aplica o princípio. Sem catálogo, num domínio que ninguém mapeou, o Claude o
aplica pelo julgamento: entrevista até entender o projeto, e cada regra que gera cita a resposta de
onde veio. Regra sem resposta que a sustente não entra. É o que barra a sugestão genérica.

Duas peças tornam essa entrevista útil para quem não é técnico:

- **Facetas universais**, que valem para qualquer software e não dependem de catálogo.
- **Perguntas de troca, não de importância.** "Segurança é importante?" tem sempre a mesma resposta.
  "Carregar em 1,5 s com animação simples ou em 4 s com vídeo de fundo?" revela a prioridade, e a
  pessoa responde sobre o comportamento do produto, não sobre código. A resposta já vira princípio
  com teste: "conversão antes de espetáculo; a página carrega em menos de 2,5 s no 4G".
  **O bench contestou essa forma em parte (V3):** pergunta hipotética gera resposta inflada, e o
  ponto de partida melhor é o fato concreto do passado, com a troca só como confirmação. **[humano]**
  O candidato que mudava a técnica de entrevista nesse sentido (`C-08`) foi descartado em 2026-12-02.

O desenho das duas está em *A entrevista universal*, adiante.

Com isso, a regra tem três origens, que se misturam numa sessão só:

| Origem | Quem produz | Confiança |
|---|---|---|
| Catálogo | Regra curada, com condição em facetas | Alta |
| Gerada | O Claude, ancorada numa resposta citada | Média, marcada como gerada |
| Escrita | A pessoa, com a ajuda do Claude (rota 1, plano 0026) | Da pessoa |

**[humano]** As duas rotas ficam, e a escrita está disponível a qualquer momento. A geração ancorada
está confirmada, para princípio e guideline (pergunta 8).

## Requisitos vindos do bench

**[humano]** Decididos em 2026-12-02, item a item, a partir dos candidatos do
[bench de referências](bench-referencias-onboarding.md). O onboarding passa a exigir:

| # | Requisito | De onde vem |
|---|---|---|
| C-02 | Antes de gravar, uma tela de revisão mostra as respostas e as regras que elas geram, e a pessoa pode voltar e mudar qualquer resposta | Backstage |
| C-03 | O catálogo tem duas forças de regra: a que entra sempre que a condição vale e a que só é sugerida | Kconfig (`select` e `imply`) |
| C-05 | O catálogo tem versão, e o rethink lista as regras novas desde a versão que o projeto usou | Kconfig |
| C-07 | As qualidades seguem o formato do worksheet: até 7 candidatas, 3 que guiam, implícitas registradas e "outras consideradas" guardadas | Ford e Richards |
| C-09 | A entrevista segue a ordem: objetivo do negócio, depois qualidades, depois cenários | ATAM |
| C-12 | Quando a resposta de uma faceta muda, o rethink reavalia as regras que dependiam dela | ATAM |

Descartados: o lint do catálogo (`C-01`), o princípio na forma de cenário (`C-06`) e a pergunta
ancorada no passado (`C-08`). Foram para o backlog, por valerem sem o onboarding, `B-12` a `B-15`.

## A entrevista universal

**[Claude]** Desenho de 2026-12-02 para a parte que funciona sem catálogo de domínio: as facetas
universais e as perguntas de troca. Segue a ordem do `C-09` e o formato do `C-07`.

### A forma da resposta

**[humano]** Toda pergunta tem até quatro opções, de **a** a **d**, e a **e** é sempre **Outro**, que
libera a pessoa para escrever a própria resposta.

**[Claude]** É o limite da ferramenta de perguntas, que aceita quatro opções e acrescenta o Outro
sozinha; o formato da faceta limita `opcoes` a quatro. A resposta em Outro que cabe numa opção
existente se enquadra nela, com a confirmação da pessoa. A que não cabe vira um valor novo, e as
regras que saem dele têm origem **gerada** e citam a resposta. O valor novo fica no projeto e não
volta ao catálogo (pergunta 5).

### Os quatro blocos

| Bloco | O que pergunta | O que produz |
|---|---|---|
| 0. Objetivo | Para que o projeto existe e como se sabe que deu certo | O primeiro princípio, como o codex pede (*Princípio*), e a âncora que toda regra gerada cita |
| 1. Contexto | As facetas universais | As regras do catálogo universal: guidelines e guardrails |
| 2. Qualidades | O worksheet do `C-07` | As 3 qualidades que guiam e as implícitas |
| 3. Trocas | Um par entre as 3 que guiam por pergunta | A ordem entre elas e os princípios com teste |

### Bloco 0: objetivo

Duas perguntas, que substituem a de objetivo do `setup-perfil` (pergunta 6). **Para que existe:** validar uma ideia com usuários reais; vender ou captar contato;
automatizar trabalho interno; ser um produto que se opera e cobra; Outro. **Como se sabe que deu
certo:** as opções dependem da resposta anterior. Para "vender ou captar contato", por exemplo: taxa
de conversão, vendas por mês, custo por cliente, contatos captados, Outro.

### Bloco 1: facetas universais

| Faceta | Opções | O que decide, por exemplo | O código responde? |
|---|---|---|---|
| Estágio | exploração; MVP com usuários reais; produção | Na exploração, desliga a exigência de teste em todo PR; em produção, liga a migração reversível | Em parte: deploy, CI, releases |
| Horizonte | semanas; meses; anos | Em anos, versão de dependência fixa e registro de decisão | Não |
| Quem mantém | só eu; eu e agentes; time; vários times | Em time, PR com revisão e descrição | Sim: autores no `git log` |
| Dados, várias escolhas | nenhum; pessoais ou sensíveis, saúde e biometria incluídas, como na LGPD; pagamento; credenciais de terceiros | Log sem dado pessoal; guardrail contra segredo literal no código | Em parte: dependências e schema |
| Exposição | uso interno; usuários conhecidos; público na internet | Validação de toda entrada externa | Em parte: configuração de deploy |
| Custo do erro | corrige no próximo deploy; custa dinheiro ou reputação; dano irreversível | No irreversível, ação destrutiva com confirmação e caminho de volta | Não |

Toda faceta tem também a opção Outro. O horizonte só se pergunta fora de produção, porque produção
já implica anos.

- **O que o código não mostra é o que a pessoa precisa dizer.** É a resposta ao problema 2: em
  projeto em andamento, o código responde parte das facetas e a entrevista pergunta o resto, que só
  a pessoa sabe. O horizonte e o custo do erro sempre se perguntam.
- **Faceta também tira regra.** Na exploração, várias regras ficam desligadas: é a subtração
  aplicada à norma.

### Bloco 2: qualidades

A lista fica em linguagem de produto, não nos termos da ISO/IEC 25010: rapidez percebida, ficar no
ar, segurança, privacidade, facilidade de mudar, facilidade de usar, custo de operação, tempo até
lançar, dados corretos e aguentar crescimento.

- **Implícitas são piso, não direção.** Saem das facetas, não da pessoa: dados de pagamento tornam
  segurança e dados corretos implícitas. Viram guideline e guardrail do catálogo, nunca princípio.
- **Candidatas saem do objetivo.** O Claude mostra até quatro, cada uma citando a resposta de onde
  veio, e a pessoa marca até três. No Outro, ela cita qualquer qualidade da lista ou uma de fora. As
  não marcadas vão para "outras consideradas". Fica dentro do `C-07`, que pede até sete.

### Bloco 3: trocas

As 3 qualidades que guiam formam 3 pares, um por pergunta, e as três respostas dão a ordem completa.
Se as respostas formarem um ciclo, A antes de B, B antes de C e C antes de A, o Claude mostra o ciclo
e pede que a pessoa o quebre: é sinal de qualidade mal entendida.

A pergunta se constrói por três regras, que atacam a resposta inflada do V3 sem voltar ao `C-08`:

1. **Toda opção diz o preço que paga, com número.** Nenhuma sai de graça.
2. **A pergunta é sobre o que o produto faz**, não sobre o código.
3. **São duas opções e o Outro.** Um "depende de X" no Outro faz de X uma condição, e o que sai pode
   ser uma guideline com caminhos em vez de princípio.

Exemplo, ficar no ar contra custo de operação: "Fora do ar até 4 h por mês, com servidor de uns
R$ 50, ou até 5 min por mês, com uns R$ 500?" A primeira dá o princípio **custo antes de
disponibilidade**, com o teste: nenhuma mudança acrescenta infraestrutura redundante sem uma queda
medida que a justifique.

O resultado são 4 princípios, 1 do objetivo e 3 das trocas, dentro do teto de 5 do codex.

### Contagem e premissas

- **Até 12 perguntas** num projeto novo: 2 de objetivo, 6 facetas, 1 de qualidades e 3 trocas. Em
  produção são 11, porque o horizonte não se pergunta. Em projeto em andamento, o código responde
  parte das facetas, e o total cai.
- **Reavaliação por premissa (`C-12`).** Sai do desenho: cada regra guarda a faceta ou a resposta
  que a justificou, e o rethink sabe o que reavaliar quando ela muda.

## Decisões que o desenho força

**[Claude]**

- **Onde moram os presets.** Os genéricos podem viajar no plugin, porque são mecanismo, como um
  template, e não a instância de um projeto (*nada específico de projeto viaja no plugin*). Com o
  formato aberto, uma organização pode publicar os seus presets fora do plugin, e o DC ganha um
  ecossistema sem conhecer ninguém.
- **Versão.** O `setup.md` do projeto registra o preset e as facetas escolhidas. Quando o preset
  evoluir, o rethink oferece as regras novas.

## Perguntas decididas

**[humano]** Fechadas em 2026-12-02.

1. **O tamanho do catálogo da v1.** O catálogo universal: regras que dependem só das facetas do
   bloco 1, que servem a qualquer projeto, o Brand Boost incluído. O primeiro domínio entra depois,
   e o candidato é recurso para o Claude, o único com norma escrita por gente para comparar, a do
   DecodeAndCode e a do AmFlow.
2. **A forma da condição e do catálogo.** Estrutura em JSON, não expressão em texto. A folha
   `{faceta: [valores]}` é verdadeira quando a resposta, ou uma delas em faceta de várias escolhas,
   está na lista; as folhas se combinam por `todos`, `algum` e `nao`, que cobrem o "e", o "ou" e o
   "não" que o bench pediu (V8). O script percorre a estrutura e valida o formato ao ler. Vale para o
   `quando` da faceta e o `vale_quando` da regra. A primeira decisão dizia YAML sem parser, o que não
   se sustenta: a stdlib não lê YAML, e o `pyyaml` já foi descartado (`regioes.py`). O humano quer o
   motor em Python 3.10 e aceitou JSON se fosse a melhor opção. **[medido]** em 2026-12-02, no Python
   3.10.20: `json` está na stdlib e `tomllib` não; 300 regras (244 KB) leram em 0,47 ms por
   `json.loads` e em 7,34 ms por `ast.literal_eval`; avaliar as 300 condições levou 0,34 ms. O custo
   do JSON é não ter comentário e ser menos legível. A pasta é `.claude/skills/decode-and-code/catalog/`,
   que já entra no pacote.
3. **O teto de perguntas até o primeiro rascunho.** 12, a contagem da entrevista universal, em vez
   de cortar faceta. A primeira decisão, 11, usou a conta de um projeto em produção e deixou o
   horizonte de fora; o humano a corrigiu para 12 no mesmo dia.
4. **Quem escreve guardrail.** Só o catálogo e a pessoa; o Claude não gera guardrail. Guardrail
   bloqueia ação e o erro sai caro, e com o catálogo universal os guardrails do piso já vêm curados.
5. **Se a regra escrita ou gerada num projeto volta ao catálogo.** Nunca. O catálogo cresce só por
   curadoria de quem mantém o plugin, sem passar por regra de projeto.
6. **O objetivo do `setup-perfil`.** Funde-se com o bloco 0 e se pergunta uma vez só. Escopo e stack
   ficam junto da detecção e só se perguntam quando o código não os mostra: até 2 perguntas a mais em
   projeto novo, fora do teto de 12, que conta só a entrevista.
7. **Onde entra a foundation.** Depois das trocas e antes de montar as regras, o que mantém a ordem
   do codex (*Setup*) e deixa a guideline nomear um recurso do mapa.
8. **Se o Claude gera regra.** Sim, princípio e guideline, ancorados numa resposta citada, marcados
   como gerados e gravados só com aprovação.
9. **O que a rota 1 pula.** Só as facetas, as qualidades e as trocas. As duas rotas passam pelo
   objetivo e pela foundation. **[medido]** Sem o objetivo, o setup não fecha: `perfil` recusa o
   perfil a que falte qualquer uma das quatro linhas (`setup.py:116`).
10. **Quando a foundation se grava.** Na gravação final, com o resto da norma, e não no sim de cada
    item, como hoje. Nenhuma norma se grava antes da tela de revisão (`C-02`). Na gravação, a ordem é
    a do codex: princípios, foundation, guidelines e guardrails.
11. **A aprovação em pacote e o codex.** A aprovação em pacote fica, e o mesmo plano muda o codex,
    que hoje pede "uma sugestão por vez" (*Setup*, em `stages.md`). Muda também o trecho que tira os
    demais princípios "do que o usuário diz que nunca pode ser violado": na rota 2, eles saem das
    trocas.

### Fechadas pelo plano técnico

**[humano]** Aprovadas com o plano `0027`, que traz o texto de cada uma em *Decisões e riscos*:

- onde ficam as qualidades, as implícitas e as outras consideradas (`C-07`): `D-03`;
- o que cada resposta torna implícita: `D-06`;
- os nomes dos comandos novos: `D-01`;
- o campo da força da regra (`C-03`): `D-02`.

## Referências

Pesquisadas em 2026-12-01. O que cada uma confirma ou contesta, os aprendizados e os candidatos a
backlog estão no [bench de referências](bench-referencias-onboarding.md).

| Referência | O que traz para esta proposta | Situação |
|---|---|---|
| Feature models (FODA, Kang et al., 1990) | A faceta é uma preocupação de quem usa; regras de "exige" e "exclui" | Confirmada |
| Kconfig do kernel Linux (`make menuconfig`) | Pergunta visível por condição, padrão desligado, respostas parciais | Confirmada |
| Backstage Software Templates | Formulário condicional e tela de revisão antes de executar | Confirmada; "golden path" não aparece na documentação |
| ATAM e cenários de atributo de qualidade (SEI) | Cenário com estímulo, ambiente e resposta mensurável; prioridade por importância e dificuldade | Confirmada |
| ISO/IEC 25010 | Nove características de qualidade, como taxonomia | Só fonte secundária |
| Ford e Richards | Até 7 características, 3 que guiam, implícitas à parte | Confirmada pelo worksheet do autor; livro não lido |
| *The Mom Test* (Rob Fitzpatrick) | Fato concreto do passado, não hipótese | Só resumos; corrige a forma das perguntas de troca |
| GitHub Spec Kit (`/constitution`) | Norma com 5 princípios, versão semântica, nada inventado para preencher | Confirmada; sem entrevista |
| Steering do Kiro | Inclusão por padrão de arquivo, porquê de cada regra, camadas de norma | Confirmada |

`/init` do Claude Code, regras do Cursor, instruções do Copilot e `AGENTS.md` ficaram fora da
pesquisa, por decisão do humano.

## Próximos passos

**[Claude]**

1. Executar as unidades do plano `0027` (`code`), uma por sessão, a partir do handoff dele.

Feitos em 2026-12-02: a triagem dos candidatos do bench, o desenho da entrevista universal, as
perguntas decididas, a proposta do `decode`, do tipo `feature`, o plano técnico e as unidades derivadas.

**[humano]** Com a aprovação da proposta, ficam fora da v1 o catálogo de domínio, os presets, os
parâmetros, a recomendação de recurso a instalar e a escolha dinâmica da próxima pergunta, descrita
em *O motor*. Na v1, o script segue a ordem do catálogo e pula a pergunta cuja condição é falsa ou que
não decide regra alguma. A entrada `H-28` do huddle revê esse corte no primeiro catálogo de domínio.
