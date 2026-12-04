---
plan_id: "0027"
status: done
plan_type: feature
format_version: 2
plan_size: grande
approved_by: Bortoli Rafael
approved_at: 2026-12-02
---

# O setup vira um onboarding: a norma nasce das respostas da pessoa

## Objetivo

No primeiro uso, a pessoa, técnica ou não, sai do setup com princípios, guidelines e guardrails que
ela aprovou, cada um ligado a uma resposta dela, em projeto novo ou em andamento.

## Proposta

O desenho completo e as onze decisões do humano estão no
[estudo do onboarding](../system/estudo-onboarding-da-norma.md), e o fluxo, tarefa a tarefa, no board
[Mapa do onboarding do DC](https://claude.ai/artifact/3XSywGDTkjMRF8qhkkQFrN). Esta proposta diz o
que entra no plano e o que o gate B cortou.

### Problema e de quem é

O problema é de quem instala o DC. Em projeto novo, o DC não ajuda a **definir** a norma; em projeto
em andamento, não ajuda a **identificá-la**. Hoje cada sugestão sai de um recorte fixo de arquivos,
que não diz o que a pessoa quer do projeto. No setup do Brand Boost, em 2026-11-28, as seis sugestões
foram rejeitadas e nenhum item de norma foi gravado. Ler o projeto inteiro não resolve: custou 407.595
tokens, o que não cabe numa janela de 200 mil. É o item `B-09` do [`_backlog.md`](../_inbox/_backlog.md).

A escrita assistida (plano `0026`) atende quem já sabe a norma que quer. Falta o caminho de quem não
sabe.

### Hipótese e MVP

**Hipótese:** acreditamos que partir das respostas da pessoa, em vez dos arquivos, para quem faz o
setup, vai resultar em norma aceita. Teremos confiança para seguir quando pelo menos 60% dos itens
propostos forem aceitos, somando dois setups: um projeto novo e uma cópia descartável do Brand Boost.
**Ponto de verificação:** o segundo desses setups, até 2027-03-31. Os 60% são proposta do Claude, sem
medição anterior além do 0 de 6.

**MVP:** a entrevista universal, com um catálogo só de regras que servem a qualquer projeto e a tela
de revisão. Sem domínio, sem preset.

### Solução conceitual

- **Duas rotas.** A pessoa escolhe entre escrever a norma com a ajuda do Claude, como hoje, e
  responder a uma entrevista. As duas passam pelo objetivo e pela foundation, e a escrita fica
  disponível a qualquer momento.
- **A entrevista.** São até 12 perguntas em quatro blocos: objetivo, contexto, qualidades e trocas.
  Toda pergunta tem até quatro opções e o Outro, com texto livre.
- **De onde vem cada regra.** Do catálogo, do Claude ancorado numa resposta citada, ou da pessoa. O
  Claude gera princípio e guideline, nunca guardrail.
- **Projeto em andamento.** O código responde o que consegue, e a pessoa, o resto. Cada regra se
  confere só nos caminhos dela. Se o código a viola, a pessoa a adota com um plano de correção ou a
  descarta.
- **A revisão antes de gravar.** Uma tela mostra as respostas e as regras que elas geram, com uma
  linha sobre o que cada regra evita. A pessoa aprova o pacote, revê item a item ou muda uma
  resposta. Só depois se gravam a norma e a foundation.
- **Depois do setup.** Cada regra guarda a resposta que a justificou, e o projeto guarda a versão do
  catálogo. Com isso, o rethink sabe o que reavaliar quando uma resposta muda e que regras são novas.
- **O codex muda no mesmo plano.** A seção *Setup* pede hoje uma sugestão por vez e tira os demais
  princípios do que nunca pode ser violado. Os dois trechos passam a admitir a aprovação em pacote e
  os princípios que saem das trocas.

**Fontes técnicas.** O [bench de referências](../system/bench-referencias-onboarding.md) diz o que
cada uma confirma ou contesta:

- Kconfig do kernel Linux (pergunta por condição, regra que entra e regra só sugerida):
  <https://docs.kernel.org/kbuild/kconfig-language.html>;
- Backstage Software Templates (revisão antes de executar):
  <https://backstage.io/docs/features/software-templates/>;
- ATAM, do SEI (objetivo, qualidades, cenários):
  <https://www.sei.cmu.edu/library/architecture-tradeoff-analysis-method-collection/>;
- worksheet de Mark Richards (três qualidades que guiam, implícitas à parte):
  <https://www.developertoarchitect.com/lessons/lesson112.html>.

### Apetite

Grande: são quatro entregas em sequência, e cada uma já serve a quem usa. A revisão mede o porte.

### Métricas de sucesso

- **Itens aceitos no setup:** hoje 0 de 6 (Brand Boost); alvo, 60% ou mais; mede-se pelas linhas
  `aceita` e `rejeitada` do `setup.md`.
- **Regras sem resposta que as justifique:** hoje não se registra; alvo, 0; mede-se pela premissa
  gravada com cada regra do catálogo ou gerada.
- **Perguntas da entrevista:** hoje não há entrevista; alvo, até 12; mede-se pelas respostas
  registradas no `setup.md`.

### Requisitos não funcionais e restrições

- **R-01:** o motor roda em Python 3.10, só com a stdlib, e o catálogo é JSON em
  `.claude/skills/decode-and-code/catalog/`, dentro do pacote.
- **R-02:** nada depende de ferramenta ou serviço de terceiros.
- **R-03:** a entrevista tem até 12 perguntas, 11 em produção; escopo e stack somam até 2, só quando o
  código não os mostra.
- **R-04:** toda pergunta da entrevista tem até 4 opções e o Outro.
- **R-05:** guardrail vem só do catálogo e da pessoa.
- **R-06:** regra gerada cita a resposta, é marcada como gerada e só se grava com aprovação.
- **R-07:** norma e foundation só se gravam depois da revisão, nesta ordem: princípios, foundation,
  guidelines e guardrails.
- **R-08:** o catálogo não tem nada específico de um projeto, e regra de projeto nunca volta a ele.
- **R-09:** o setup nunca lê o repositório inteiro, só as fontes, os sinais das facetas e os caminhos
  de cada regra.
- **R-10:** o projeto fica com até 5 princípios, o teto do codex.
- **R-11:** o `setup.md` de quem já concluiu o setup continua válido.

### Fases de entrega

1. **Princípios.** A pessoa responde o objetivo, as qualidades e as trocas, revisa, e sai com a
   foundation e até 4 princípios com teste.
2. **Guidelines e guardrails.** A pessoa responde as facetas e recebe as regras do catálogo universal
   e as guidelines geradas, com o que cada uma evita.
3. **Projeto em andamento.** O código responde parte das facetas, e cada regra se confronta com ele
   antes da revisão.
4. **Rethink.** Quando uma resposta muda ou o catálogo ganha versão, a pessoa vê só as regras
   afetadas.

### Riscos

- **Valor: o catálogo universal sair genérico demais.** É o defeito que a proposta quer corrigir. A
  defesa é que nenhuma regra entra sem resposta que a justifique, e o sinal da hipótese o mede.
- **Valor: resposta inflada.** O bench contesta pergunta hipotética. A defesa é pôr preço com número
  em cada opção da troca; a âncora no passado (`C-08`) foi descartada pelo humano.
- **Usabilidade: 12 perguntas cansarem.** Em projeto em andamento, o código responde parte delas.
- **Usabilidade: aprovar em pacote sem ler.** A linha do que cada regra evita e a revisão item a item
  reduzem o risco, e não o eliminam.
- **Técnica: guardrail errado do catálogo bloqueia ação em todo projeto que o usa.** Cada guardrail do
  catálogo leva o exemplo proibido e o permitido, como o `adicionar-guardrail` já exige.
- **Técnica: projeto com o setup concluído.** É o caso do Brand Boost. O plano técnico define por onde
  ele entra na entrevista.
- **Negócio: curadoria.** O catálogo passa a ser conteúdo que quem mantém o plugin precisa manter.

### Fora

- O catálogo de domínio, os presets e os parâmetros, como o link do design system. O primeiro domínio
  candidato é recurso para o Claude.
- O motor que escolhe a próxima pergunta pela que mais decide regras. Com seis facetas, a ordem do
  catálogo basta: o script só pula a pergunta cuja condição é falsa ou que não decide regra alguma.
- Recomendar recurso a instalar, que dependia do preset.
- `B-12` a `B-15` do backlog, que valem sem o onboarding.
- Publicar presets fora do plugin.

### Para o plano técnico

- Onde ficam as qualidades implícitas e as "outras consideradas"; recomendação: no `setup.md`, com as
  facetas.
- O que cada faceta implica; recomendação: uma tabela no catálogo.
- Os nomes dos comandos novos e o campo da força da regra.
- Se `como_conferir` é um padrão que o script roda ou uma instrução que o Claude segue.

## Gates

- **A, necessidade real.** Passa. O problema é de quem faz o setup agora, com seis sugestões
  rejeitadas e nenhuma norma gravada no Brand Boost. O sinal sai do `setup.md`, que já registra cada
  decisão.
- **B, mínimo viável.** Passa, com cortes. Os degraus, em ordem:
  - *nada* e *instrução* não bastam: a escrita assistida já existe e só serve a quem sabe a norma que
    quer, e casar resposta com condição é determinismo, que fica em script;
  - *hook* não cabe, porque a conversa acontece uma vez, conduzida;
  - *skill* resolve, e é a `setup` que já existe. Não há skill nem agent novo.

  **O B cortou:** o catálogo de domínio, os presets, os parâmetros, a recomendação de recurso e a
  escolha dinâmica da próxima pergunta. O rethink fica, na última fase, porque o `C-05` e o `C-12` são
  requisitos do humano; ele é o primeiro a sair se o plano precisar encolher.

## Aprovação da proposta

Aprovada por Bortoli Rafael em 2026-12-02.

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `scripts` | guideline | no motor e nos comandos novos do `dc.py` |
| `scripts/test-python.sh` | runner | no teste de cada entrega, com o lint das skills e o de repetição |

## Histórias

As cinco primeiras são do caminho de quem faz o setup; as duas últimas, de quem já o concluiu.

**H1. (fase 1)** Como pessoa que faz o setup, quero responder para que o projeto existe, as qualidades
que o guiam e as trocas entre elas, para sair com princípios que são meus.

- **Critério:**
  - `interview-next` devolve a próxima pergunta em JSON, com até 4 opções, e `fim` quando não há mais;
  - `interview-answer` grava a resposta no `setup.md` e troca a anterior da mesma pergunta;
  - com três qualidades marcadas, saem três trocas, uma por par; com duas, uma; com uma, nenhuma;
  - respostas em ciclo (A antes de B, B antes de C, C antes de A) são acusadas, com o ciclo à vista;
  - na rota de escrever, só se perguntam o objetivo e a medida de sucesso.

**H2. (fase 1)** Como pessoa que faz o setup, quero rever as respostas e os itens antes de qualquer
gravação, para aprovar o conjunto ou mudar uma resposta.

- **Critério:**
  - `interview-review` mostra as respostas e os itens na ordem princípios, foundation, guidelines e
    guardrails, cada um com a origem e o que o justifica;
  - recusa item de catálogo ou gerado sem premissa, ou com premissa que não está nas respostas;
  - recusa guardrail gerado, e princípios que, somados aos existentes, passam de 5;
  - a skill `setup` só chama os comandos que gravam norma ou foundation depois da revisão aprovada.

**H3. (fase 2)** Como pessoa sem domínio técnico, quero responder sobre o contexto do projeto e receber
guidelines e guardrails com o que cada um evita, para aprovar sabendo o que aprovo.

- **Critério:**
  - para cada combinação de respostas dos casos de teste, `interview-rules` devolve exatamente as
    regras cuja condição vale, separadas em `entra` e `sugerida`;
  - toda faceta decide ao menos uma regra do catálogo, e toda regra tem `evita`;
  - todo guardrail do catálogo nega o exemplo proibido e libera o permitido;
  - a faceta cuja condição é falsa, ou que não decide regra alguma em aberto, não se pergunta.

**H4. (fase 2)** Como pessoa que faz o setup, quero que o Claude proponha guideline para o que o
catálogo não cobre, citando a minha resposta, para a norma não ser genérica.

- **Critério:** `setup-registrar` aceita as origens `catálogo` e `gerada`, exige `premissas` nas duas,
  recusa `gerada` em guardrail, e o lint do `setup.md` aprova as linhas.

**H5. (fase 3)** Como pessoa com um projeto em andamento, quero que o código responda o que consegue e
que cada regra se confronte com ele, para não adotar regra que o projeto já viola sem saber.

- **Critério:**
  - `descobrir` imprime os sinais das facetas, lidos de um repositório git real nos testes;
  - `interview-rules --check` lista as ocorrências de cada regra como `arquivo:linha`, até 20 por
    regra, só em arquivos que o git não ignora e que casam com os caminhos da conferência;
  - regra violada pede a decisão de adotar com plano de correção ou descartar.

**H6. (fase 4)** Como pessoa cujo projeto mudou, quero ver só os itens que dependiam da resposta que
mudou, e as regras novas do catálogo, para rever pouco.

- **Critério:**
  - ao trocar uma resposta, `interview-answer` lista os itens que a têm como premissa;
  - `interview-rules --new` lista as regras cuja condição vale e que o projeto ainda não decidiu, com a
    versão do catálogo em que entraram; a regra já rejeitada não aparece.

**H7. (fase 4)** Como pessoa que concluiu o setup antes deste plano, quero responder à entrevista pelo
rethink, para chegar à norma sem refazer o setup.

- **Critério:** com um `setup.md` sem respostas, o passo dos itens novos do rethink oferece a
  entrevista; `setup-lint` aprova esse `setup.md` antes e depois dela.

## Independência

É um plano só. A fase 1 sozinha deixa o sistema válido e útil, mas as outras não são úteis sem ela:
as facetas, a conferência no código e o rethink usam as respostas, a revisão e as premissas que ela
cria. O objetivo é único, e a dependência é em sequência.

Concorrência: o `_planos.md` não tem plano em desenvolvimento. Dos rascunhos do `_inbox/`,
`apply-plugin-review` toca as mesmas skills, e `add-judgment-protocol` cria uma camada que o catálogo
não usa. Os dois seguem sem aprovação. O `B-15` (regra anti-enchimento) muda o mesmo trecho do codex,
e quem o abrir depois parte do texto deste plano.

## Decisões e riscos

**Decisões:**

- **D-01, dois scripts novos.** `catalog.py` lê e valida o catálogo e avalia as condições;
  `interview.py` cuida das respostas, da próxima pergunta, das trocas e da revisão. Os comandos do
  `dc.py` são cinco: `interview-next`, `interview-answer`, `interview-rules` (com `--check` e
  `--new`), `interview-review` e `catalog-seen`. É a pendência dos nomes.
- **D-02, um arquivo de catálogo.** `catalog/universal.json`, com `versao` (inteiro), `perguntas`,
  `facetas`, `qualidades`, `implica` e `regras`. Cada regra tem `nome`, `tipo`, `desde`, `forca`
  (`entra` ou `sugerida`), `vale_quando`, `evita` e `proposta`, e pode ter `como_conferir`. O formato
  é validado ao ler, sem comando de lint (o `C-01` foi descartado). Campo desconhecido recusa.
- **D-03, as respostas moram no `setup.md`.** Seção nova `## Respostas`, com a linha `Catálogo: versão
  N` e a tabela `| chave | valores | origem | data |`; `origem` é `pessoa` ou `código`. As qualidades
  que guiam, as implícitas e as outras consideradas são linhas dela. É a pendência do `C-07`.
- **D-04, as premissas moram numa seção nova.** `## Premissas`, com `| chave | respostas |`. A tabela
  de `## Decisões` continua com 6 colunas, e por isso o `setup.md` antigo segue válido (`R-11`). As
  duas seções novas nascem na primeira escrita, e o lint só as confere quando existem.
- **D-05, resposta trocada.** A nova substitui a antiga. Trocar o objetivo apaga a medida de sucesso, e
  trocar as qualidades apaga as trocas que perderam o par. Os itens afetados só são listados.
- **D-06, as implícitas.** A tabela é esta, e mora em `implica`. A qualidade implícita não entra nas
  candidatas.

  | Resposta | Torna implícita |
  |---|---|
  | Dados pessoais ou sensíveis | privacidade e segurança |
  | Dados de pagamento | segurança e dados corretos |
  | Credenciais de terceiros | segurança |
  | Exposição pública na internet | segurança |
  | Estágio de produção | ficar no ar |
  | Dano irreversível | dados corretos |

- **D-07, as regras da versão 1.** São onze, e cada faceta decide ao menos uma:

  | Regra | Tipo | Força | Vale quando |
  |---|---|---|---|
  | `test-with-change` | guideline | entra | estágio é MVP ou produção |
  | `reversible-migration` | guideline | entra | estágio é produção |
  | `pinned-dependencies` | guideline | entra | horizonte é anos, ou estágio é produção |
  | `decision-record` | guideline | sugerida | horizonte é anos, ou estágio é produção |
  | `change-through-pr` | guideline | entra | quem mantém é time ou vários times |
  | `no-personal-data-in-logs` | guideline | entra | dados pessoais ou de pagamento |
  | `validate-external-input` | guideline | entra | exposição é usuários conhecidos ou pública |
  | `no-swallowed-errors` | guideline | sugerida | o erro custa dinheiro ou reputação, ou é irreversível |
  | `confirm-destructive-action` | guideline | entra | o dano é irreversível |
  | `no-literal-secret` | guardrail | entra | dados não é só "nenhum" |
  | `no-destructive-sql` | guardrail | sugerida | o dano é irreversível |

- **D-08, os caminhos da guideline universal.** A regra traz `paths` quando eles são conhecidos, como
  `**/migrations/**/*`. Sem eles, o Claude os propõe a partir do `descobrir`, e a pessoa os vê na
  revisão. Regra de processo, como `change-through-pr`, usa `**/*`. Caminho que ainda não existe se
  grava com `aguardando: true`, que já existe.
- **D-09, `como_conferir` é padrão que o script roda.** É `{paths, viola}`, com `viola` em regex, e
  `paths` nunca é `**/*`. A regra sem ele não se confere sozinha, e a skill diz isso à pessoa. Só entra
  onde o regex é confiável: na versão 1, `no-swallowed-errors` e `no-literal-secret`.
- **D-10, o pacote da revisão.** Até a aprovação, os itens ficam num JSON fora do projeto, e o
  `interview-review` o lê. No setup, o **Aprovar** da rota de escrever põe o item nesse pacote; no
  rethink, continua gravando na hora. Depois do sim, a skill roda os comandos que já existem, um por
  item, na ordem da `R-07`.
- **D-11, o primeiro uso e o código.** O `descobrir` ganha os sinais das facetas: número de autores no
  `git log` (só o número, nunca nome ou e-mail), CI, deploy, tags e dependências. O script não
  classifica. O Claude propõe a resposta como hipótese, e a pessoa confirma.
- **D-12, projeto com o setup concluído.** Entra pelo rethink, no passo dos itens novos, quando o
  `setup.md` não tem `## Respostas`. Nenhuma porta nova.
- **D-13, regra nova.** É a que vale e não está em `setup-decididas`; `desde` só informa a versão.
  `catalog-seen` grava a versão vista, no fim do setup e do rethink.
- **D-14, o texto do método.** O codex muda em *Setup* (a aprovação em pacote, a gravação depois da
  revisão e a origem dos demais princípios), *Princípio* e *Rethink*, e ganha as seções *Entrevista* e
  *Catálogo da norma* em `concepts.md`. O passo a passo vai para `procedures/norm-interview.md`,
  impresso por `dc.py explicar entrevista`, para a skill não crescer. Mudam também `README.md` e
  `docs/guide/` (`commands.md` e `customization.md`), no que descrevem.

**Riscos:**

- **Sessão interrompida antes do sim.** O pacote da D-10 se perde; as respostas ficam no `setup.md`.
  Aceito: a skill retoma da revisão e refaz os itens a partir delas.
- **Guideline `**/*` pesa em toda sessão e em toda unidade.** São duas na versão 1, `change-through-pr` e
  `decision-record`, com corpo de uma ou duas linhas.
- **Regex de segredo com falso positivo.** O detector casa só formatos conhecidos, como chave privada e
  prefixos de token, e o permitido inclui o exemplo com variável de ambiente.
- **Lint de repetição do codex.** Skill e procedimento citam a seção pelo título.
- **Duas unidades mudam a skill `setup`.** A ordem em sequência resolve, e a `03` parte do texto da `02`.

## Unidades

| # | Unidade | Entrega | Histórias |
|---|---|---|---|
| 01 | `interview-engine` | `interview.py`, a parte de perguntas do catálogo e os comandos `interview-next`, `interview-answer` e `interview-review`, com as seções novas do `setup.md` | habilita H1 e H2 |
| 02 | `principles-onboarding` | a skill `setup` conduz as duas rotas até os princípios e a foundation, com a revisão antes de gravar; codex, procedimento e guia | H1, H2 |
| 03 | `universal-catalog` | `catalog.py`, as facetas, as implícitas e as onze regras; `interview-rules`, `catalog-seen` e as origens novas; a skill monta guidelines e guardrails | H3, H4 |
| 04 | `code-check` | os sinais no `descobrir`, o `--check` e a decisão sobre a regra violada | H5 |
| 05 | `rethink-catalog` | os itens afetados, o `--new` e a entrevista no rethink | H6, H7 |

## Teste do plano inteiro

Dois setups do começo ao fim, com o plugin construído do checkout: um projeto novo e uma cópia
descartável do Brand Boost sem o `setup.md`. Depois, um rethink em cada um, com o estágio trocado.

- **Fase 1:** cada setup termina com princípios que citam respostas, e nada da norma no disco antes do
  sim (`R-07`, `R-10`).
- **Fase 2:** as regras gravadas são as que as respostas pedem; nenhum guardrail gerado (`R-05`, `R-06`).
- **Fase 3:** na cópia do Brand Boost, a conferência lista ocorrências, e o contexto não recebe o
  repositório inteiro (`R-09`).
- **Fase 4:** o rethink mostra só os itens que dependiam do estágio.
- **Em todas:** até 12 perguntas, mais 2 de escopo e stack (`R-03`), com até 4 opções e o Outro
  (`R-04`); nenhum serviço de terceiros (`R-02`); o catálogo no pacote, em JSON, lido pelo Python 3.10
  (`R-01`), sem dado de projeto (`R-08`); e um `setup.md` antigo aprovado pelo `setup-lint` (`R-11`).

O sinal da hipótese, 60% dos itens aceitos, se mede nos dois setups com as respostas do humano. Ele não
reprova o plano: vai para o huddle.

**Resultado (2026-12-04).** Feito por Bortoli Rafael, com o pacote construído de `dev`, e conferido por
Claude nos arquivos gravados. As quatro fases passaram nos dois projetos; o rethink do projeto novo
trocou o estágio pelo Outro, e o do Brand Boost trocou o objetivo. O teste achou as `L-09` a `L-14`,
corrigidas antes da aprovação; as `L-13` e `L-14` estão cobertas por teste, sem um rethink real depois
da correção. O sinal ficou em 71% (5 de 7) no projeto novo e 100% (6 de 6) no Brand Boost. Aprovação
final por Bortoli Rafael em 2026-12-04.

## Lacunas

As `L-01` a `L-03` foram achadas no derive, em 2026-12-02, e o destino de cada uma foi aprovado com as
unidades. A `L-04` foi achada no teste da entrega da `02`, e Bortoli Rafael a aprovou em 2026-12-02. As
`L-05` e `L-06` vieram do huddle de 2026-12-03 (`H-31` e `H-32`), aprovadas por Bortoli Rafael na conversa. A `L-07` foi achada no teste da entrega da `03`, e Bortoli Rafael a aprovou em 2026-12-03. As `L-09` a
`L-11` foram achadas no P8, no setup do projeto novo, e Bortoli Rafael as aprovou em 2026-12-04. As `L-12` a `L-14` foram achadas no P8,
no setup do Brand Boost e nos rethinks, e Bortoli Rafael as aprovou em 2026-12-04.

| # | Lacuna | Destino |
|---|---|---|
| L-01 | A tabela de *Unidades* põe `catalog.py` na `03`, mas a `01` já precisa ler e validar as perguntas do catálogo | `catalog.py` nasce na `01`, com a leitura e a validação; a `03` acrescenta facetas, condições e regras |
| L-02 | A tabela põe as origens `catálogo` e `gerada` na `03`, mas a fase 1 já grava princípio gerado, com premissa | As origens e o campo `premissas` nascem na `01`; a `03` confere o critério da H4 pelo `dc.py` |
| L-03 | Pela D-13, regra nova é a que não está em `setup-decididas`, que lê o `setup.md`; o rethink só registra no `rethink.md`, e a regra aceita nele voltaria como nova | Na `05`, a regra do catálogo e a gerada se registram também pelo `setup-registrar` |
| L-04 | A `02` pede um princípio por troca e não diz o que fazer com o que não passa no teste de equipe competente, que no codex é orientação | Na `02`, a skill mostra o resultado honesto do teste, e a pessoa escolhe entre manter como princípio, o padrão, e levar a guideline, com os caminhos onde vale |
| L-05 | Na revisão do setup, **Mudar uma resposta** volta à etapa 4 e nada manda regravar o perfil: trocar o objetivo ali deixa `## Perfil` com o antigo e `## Respostas` com o novo. A `05` já escreve o passo no rethink | Na `03`, a skill `setup` diz em **Mudar uma resposta** que, se o objetivo mudou, o `setup-perfil` roda de novo — a mesma frase da `05` |
| L-06 | O `interview-review` mostra o id da resposta (`vender-ou-captar`), não o texto da opção, e a saída vai inteira para a pessoa ler antes do sim; com as facetas da `03`, os ids se multiplicam | Na `03`, a revisão mostra o texto da opção, lido do catálogo; o id fica só onde não há opção, como a resposta livre |
| L-07 | A skill manda a proposta do item como objeto, e o `interview-review` a imprime como dict do Python (`{'nome': ...}`), regex do guardrail inclusive; a pessoa aprova lendo esse texto | Na `03`, a revisão mostra a proposta em objeto campo a campo; a proposta em texto fica como está |
| L-09 | As opções do objetivo não se entendem sem conhecer o método: "Validar uma ideia" é amplo, "Automatizar trabalho interno" não diz o que é, e quem é de negócio não sabe qual escolher | Na `01`, a pergunta vira "O que este projeto precisa fazer pelo negócio?", as opções ganham rótulo novo, ordem nova e uma `descricao` opcional, que a skill mostra como descrição da opção; os ids ficam |
| L-10 | No setup, a qualidade escrita no Outro ("Experiência sexy") foi enquadrada à força em qualidades do catálogo, com a frase "a entrevista trabalha com uma lista fechada": o procedimento resume a `lista` em "enquadra o Outro", e o motor já aceita `outro: <texto>` | Na `01`, a spec diz para que serve a `lista`; na `02`, o procedimento da entrevista diz que a `lista` só reconhece a qualidade do catálogo que a pessoa escreveu, e o resto se grava como ela escreveu |
| L-11 | A qualidade "Rapidez percebida" não diz o que o projeto de quem é de negócio busca; o que se queria nomear é o impacto da experiência | Na `01`, `rapidez-percebida` sai e entra `experiencia-wow`, "Experiência WOW", com a descrição "Causa um grande impacto na experiência do usuário." e a mesma posição por objetivo; a qualidade também aceita `descricao`. Quem precisar da rapidez percebida a escreve no Outro |
| L-12 | No setup do Brand Boost, o guardrail `no-literal-secret` do catálogo entrou ao lado do `chave-de-api-no-codigo`, que o projeto já tinha e que barra a mesma chave `AKIA…`: nada confere se um guardrail do catálogo já está coberto | Na `03`, o `interview-rules --check` acrescenta `coberta_por` ao guardrail cujo exemplo proibido um guardrail do projeto já barra, e o procedimento manda mostrar isso à pessoa, que decide |
| L-13 | O rethink não tem caminho para trocar o estágio: a primeira pergunta oferece objetivo, stack e jeito de trabalhar, e a das respostas que mudaram mostra só quatro; sem comando que devolva a pergunta de uma chave já respondida, o agente leu o JSON do catálogo para achar as opções | Na `01`, `interview-next --chave <chave>` devolve a pergunta de qualquer chave com pergunta própria, respondida ou não; na `05`, o rethink oferece **Mudou o contexto** e agrupa as chaves na pergunta das respostas que mudaram |
| L-14 | No rethink do projeto novo, o agente sugeriu um guardrail próprio (`no-card-field`) e o gravou pelo `rethink-record`, fora do `setup.md`: o passo 4 manda sugerir itens para as três camadas, contra a `R-05` | Na `05`, o passo 4 sugere só princípios e guidelines; guardrail novo vem do catálogo ou da pessoa |

## Aprovação das unidades

Aprovadas por Bortoli Rafael em 2026-12-02.

## Backlog

<!-- backlog:start -->
| Unidade | Título | Estado |
|---|---|---|
| [0027-01](01-interview-engine.md) | interview-engine | `verified` |
| [0027-02](02-principles-onboarding.md) | principles-onboarding | `verified` |
| [0027-03](03-universal-catalog.md) | universal-catalog | `verified` |
| [0027-04](04-code-check.md) | code-check | `verified` |
| [0027-05](05-rethink-catalog.md) | rethink-catalog | `verified` |

5 de 5 derivadas · 5 verificadas · atualizado em 2026-12-04
<!-- backlog:end -->

