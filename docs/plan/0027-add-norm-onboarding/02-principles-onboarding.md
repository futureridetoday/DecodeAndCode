---
unit_id: 0027-02
unit_type: dev
state: verified
test: .claude/skills/decode-and-code/scripts/tests/test_norm_interview_skill.py
verified_at: 2026-12-02
approved_by: Bortoli Rafael
approved_at: 2026-12-02
---

# 0027-02 — principles-onboarding

## História

Fase 1:

- **H1.** Como pessoa que faz o setup, quero responder para que o projeto existe, as qualidades que o
  guiam e as trocas entre elas, para sair com princípios que são meus.
- **H2.** Como pessoa que faz o setup, quero rever as respostas e os itens antes de qualquer gravação,
  para aprovar o conjunto ou mudar uma resposta.

## Critério de aceite

1. No `SKILL.md` do `setup`, todo comando que grava norma ou foundation (`criar-principio`,
   `foundation-padrao`, `foundation-recurso`, `criar-guideline` e `adicionar-guardrail`) só aparece
   depois da etapa da revisão, que roda `interview-review`, e nesta ordem: princípios, foundation,
   guidelines e guardrails (`R-07`).
2. `dc.py explicar entrevista` imprime `procedures/norm-interview.md`, que traz as duas rotas, a forma da
   pergunta, as três regras da troca e o que fazer com o ciclo.
3. O `SKILL.md` do `setup` e o procedimento só citam comandos que existem, e o lint das skills, o de
   repetição e os do codex passam.
4. As seções `Setup` e `Princípio` do codex admitem a aprovação em pacote e os princípios que saem das
   trocas, e a seção `Entrevista` existe.
5. Escopo e stack só se perguntam quando o `descobrir` não os mostra, e somam até 2 perguntas (`R-03`).
6. Na aprovação da entrega, a pessoa percorre a rota de responder num projeto descartável, com o pacote
   local por `--plugin-dir`: sai com até 4 princípios novos, no teto de 5 com os existentes (`R-10`), e
   nada da norma está no disco antes do sim.

7. O `SKILL.md` do `setup` e o procedimento dizem que, no princípio que não passa no teste de equipe
   competente, a pessoa escolhe entre **Manter como princípio**, o padrão, e **Levar a guideline** (`L-04`).

A suíte inteira continua verde. Os critérios 1 a 4 e o 7 são do teste declarado; o 5 e o 6 se conferem na
conversa, com o usuário.

## Tarefas

- Escrever `test_norm_interview_skill.py`, vermelho antes do texto.
- Criar `procedures/norm-interview.md` e registrá-lo em `_PROCEDIMENTOS` como `entrevista`.
- Reescrever as etapas do `setup`, na ordem da seção *O fluxo do setup*.
- Em `procedures/suggestion-conversation.md`, dizer o que **Aprovar** faz em cada skill: no setup, põe o
  item no pacote da revisão; no rethink, grava na hora. Pôr `interview-answer` e `interview-review` na
  lista dos comandos que leem JSON.
- Mudar o codex: `Setup` em `stages.md`; `Princípio` e a seção nova `Entrevista` em `concepts.md`.
- Atualizar `README.md`, `docs/guide/commands.md` e `docs/guide/customization.md`, no que descrevem.
- Subir a versão do `setup` no frontmatter.
- Rodar `./scripts/test-python.sh`.

### O fluxo do setup

1. **Migração e pré-condições:** como hoje.
2. **Objetivo e perfil:** `setup-iniciar`, `descobrir`, e `interview-next --only-goal` até `fim`. Escopo e
   stack, só o que o inventário não mostra. `setup-perfil` recebe como objetivo a frase que junta as duas
   respostas, confirmada pela pessoa.
3. **Huddle:** como hoje.
4. **Rota:** a pessoa escolhe **Responder perguntas** ou **Escrever eu mesma**. A escrita continua
   disponível a qualquer momento.
5. **Qualidades e trocas,** só em quem responde: `interview-next` e `interview-answer`, uma pergunta por
   vez, até `fim`. Com `ciclo`, mostre-o e peça que a pessoa mude uma das trocas.
6. **Princípios,** para o pacote: um do objetivo e um por troca, cada um com enunciado, teste, origem
   `gerada` e as premissas. O teste traz o número da opção escolhida. Quem escreve usa *Escrever o item*,
   com origem `pessoa`. O que as instruções do time já afirmam se registra como `existente`. Cada um
   mostra o resultado do teste de equipe competente; no que não passa, a pessoa escolhe entre manter como
   princípio, o padrão, e levar a guideline (`L-04`).
7. **Foundation, guidelines e guardrails,** para o pacote: a conversa de hoje, sem gravar.
8. **Revisão:** `interview-review` com o pacote. A saída vai inteira à pessoa, com **Aprovar tudo**,
   **Rever item a item** e **Mudar uma resposta**. Mudar uma resposta volta à etapa 5, e os itens que
   dependiam dela se refazem.
9. **Gravação:** depois do sim, um comando por item, na ordem da `R-07`, e `setup-registrar` logo depois
   de cada um, com as premissas. Item que o comando recusa volta à pessoa antes de mudar.
10. **Concluir:** como hoje.

Item rejeitado se registra na hora: registro não é norma.

### A pergunta de troca

- Toda opção diz o preço que paga, com número.
- A pergunta é sobre o que o produto faz, não sobre o código.
- São duas opções e o Outro. Um "depende de X" no Outro pode virar guideline com caminhos.

Exemplo, ficar no ar contra custo de operação: "Fora do ar até 4 h por mês, com servidor de uns R$ 50,
ou até 5 min por mês, com uns R$ 500?" A primeira dá "custo antes de disponibilidade", com o teste:
nenhuma mudança acrescenta infraestrutura redundante sem uma queda medida que a justifique.

### O que o codex passa a dizer

- **`Setup`:** a aprovação pode ser em pacote, depois de uma revisão que mostra as respostas e os itens;
  a norma e a foundation só se gravam depois dela; os demais princípios saem das trocas, na entrevista,
  ou do que o usuário diz que nunca pode ser violado.
- **`Princípio`:** os demais princípios podem sair das trocas.
- **`Entrevista`** (nova): perguntas com até quatro opções e o Outro, na ordem objetivo, contexto,
  qualidades e trocas; nenhuma pergunta que não decida uma regra, e nenhuma regra sem uma resposta que a
  justifique; o que é gerado cita a resposta, e guardrail nunca é gerado.

## Arquivos

| Caminho | O que muda |
|---|---|
| `.claude/skills/setup/SKILL.md` | as etapas e a lista de subcomandos |
| `.claude/skills/decode-and-code/procedures/norm-interview.md` | novo |
| `.claude/skills/decode-and-code/procedures/suggestion-conversation.md` | o que **Aprovar** faz e a lista de comandos |
| `.claude/skills/decode-and-code/scripts/dc.py` | `entrevista` em `_PROCEDIMENTOS` |
| `.claude/skills/decode-and-code/codex/stages.md` | `Setup` |
| `.claude/skills/decode-and-code/codex/concepts.md` | `Princípio` e `Entrevista` |
| `.claude/skills/decode-and-code/scripts/tests/test_norm_interview_skill.py` | novo: o teste declarado |
| `README.md` | o que o setup faz |
| `docs/guide/commands.md` | a seção do `setup` |
| `docs/guide/customization.md` | de onde saem os princípios |

## Guidelines

| Guideline | Onde |
|---|---|
| Scripts | [scripts](../../../.claude/rules/scripts.md), seção *Scripts* |

## Recursos

- `scripts` (guideline): no teste e no `dc.py`.
- `scripts/test-python.sh` (runner): no teste da entrega, com o lint das skills e o de repetição.

## Decisões e lacunas

- **D-10:** o pacote é um JSON fora do projeto, no scratchpad. Se a sessão cair antes do sim, ele se
  perde, e as respostas ficam: a skill retoma da revisão e refaz os itens.
- **D-14:** o passo a passo vai para o procedimento, para a skill não crescer. O codex não cita comando,
  caminho nem nome de skill, e cada seção tem no máximo 40 linhas, abre com *O que é* e fecha com *Ver
  também*.
- **Uma fonte por fato:** skill e procedimento citam a seção do codex pelo título. Trecho de 6 palavras
  repetido reprova no lint.
- **A faceta ainda não existe:** nesta unidade não há bloco de contexto, e o `Entrevista` do codex já o
  descreve. A `0027-03` o liga.
- **L-04:** o teste de equipe competente é orientação no codex. A skill diz o resultado como ele é, sem
  forçar a aprovação, e quem decide é a pessoa.
- **A skill fala o idioma da pessoa.** O texto do catálogo é pt-BR, e a skill o traduz ao perguntar.

## Depende de

- `0027-01`: os comandos `interview-next [--only-goal]`, `interview-answer` e `interview-review`, com os
  JSON descritos lá; `premissas` no `setup-registrar`; as origens `gerada` e `catálogo`; e as seções
  `## Respostas` e `## Premissas` do `setup.md`.
