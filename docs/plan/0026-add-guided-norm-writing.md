---
plan_id: "0026"
status: done
plan_type: feature
format_version: 2
plan_size: pequeno
approved_by: "Bortoli Rafael"
approved_at: "2026-11-29"
test: .claude/skills/decode-and-code/scripts/tests/test_setup.py
state: verified
verified_at: 2026-11-29
---

# A pessoa escreve a própria norma, com a ajuda do Claude, no setup e no rethink

## Objetivo

A pessoa escreve cada princípio, guideline ou guardrail do próprio jeito, e o Claude ajuda a
formular, aplica o teste do tipo e grava pelo `dc.py`.

## Proposta

### Problema e de quem é

O problema é de quem faz o setup ou o rethink e já sabe qual norma quer. Hoje o setup e o rethink só
partem de sugestão do Claude: a pessoa aprova, edita ou rejeita, mas não começa do próprio texto.
No setup do Brand Boost, em 2026-11-28, as seis sugestões foram rejeitadas. Foram uma de princípio,
uma de padrão de código, duas de guideline e duas de guardrail (`docs/plan/system/setup.md` do
projeto, *Decisões*). Sobre os princípios, a pessoa registrou que vai escrevê-los ela mesma. O setup
terminou sem nenhum item de norma gravado. É o item `B-10` do [`_backlog.md`](_inbox/_backlog.md).

### Hipótese e MVP

**Hipótese:** com a opção de escrever, a pessoa sai do setup ou do rethink com a norma que quer, em
vez de sair sem nenhuma. **Sinal:** linhas `aceita` com origem `pessoa` no `setup.md` ou `criado` no
`rethink.md`. No Brand Boost hoje: 0 itens aceitos de 6.

**MVP:** uma opção a mais na conversa que o setup e o rethink já conduzem, sem skill nova e sem
mudar o processo de sugestão.

### Solução conceitual

- **A escolha.** No começo das etapas de princípios, guidelines e guardrails (setup 3, 5 e 6;
  rethink 4), a pessoa escolhe entre receber as sugestões do Claude, como hoje, e escrever o item
  ela mesma.
- **A escrita.** A pessoa diz a regra com as próprias palavras, pelo texto livre. O Claude a
  transforma no formato do tipo:
  - princípio: nome, enunciado e teste;
  - guideline: nome, descrição, caminhos e corpo;
  - guardrail: a regra, com o exemplo proibido e o permitido.

  O Claude aplica o teste do tipo, como já faz com as próprias sugestões. Se o item não passa, diz
  por quê e propõe o tipo certo: o que não passa no teste de equipe competente vira guideline, e o
  que não se checa por regex vira guideline. Quando falta algo, como os caminhos ou o caso
  permitido, o Claude pergunta, uma coisa por vez, como na *Edição guiada* que já existe.
- **A aprovação.** A versão formulada volta com as mesmas três opções de hoje: **Aprovar**,
  **Editar** e **Rejeitar**. Nada se grava antes do sim, e a gravação usa os comandos que já existem
  (`criar-principio`, `criar-guideline`, `adicionar-guardrail`).
- **O registro.** No setup, o item escrito pela pessoa se registra com a origem nova `pessoa`, para o
  sinal da hipótese ser medível. No rethink, a decisão `criado` que já existe basta.
- **Onde mora.** O procedimento *Conversa de uma sugestão* (`procedures/suggestion-conversation.md`),
  que o setup e o rethink já imprimem por `dc.py explicar conversa`. A regra fica num lugar só.

**Fontes técnicas:** as seções *Princípio*, *Guideline*, *Guardrail*, *Setup* e *Rethink* do codex,
e o procedimento *Conversa de uma sugestão*. Nenhuma referência externa.

### Apetite

Pequeno: uma mudança de procedimento, três etapas do setup, um passo do rethink e um valor a mais
num vocabulário fechado (`ORIGENS`, `setup.py:23`).

### Riscos

- **Projeto com o setup já concluído.** É o caso do Brand Boost. Para escrever a norma, a pessoa usa
  o rethink, que pede uma mudança de rumo declarada. "A norma não foi escrita no setup" precisa
  servir como essa mudança, e o rethink não pode recusá-la. A revisão confere isso.
- **Guardrail escrito por quem não escreve regex.** O Claude escreve o detector e o par
  proibido/permitido a partir da descrição, e o `adicionar-guardrail` já recusa a regra que não
  nega o proibido. O risco é de usabilidade, não de regra errada gravada.

### Fora

- Mudar o processo de identificação das sugestões (`B-09`), por decisão do humano em 2026-11-29.
- Uma skill ou um comando próprio para escrever a norma fora do setup e do rethink, que seria uma
  quarta porta e mudaria a regra do codex (*Rethink*).
- Escrever o padrão de código e os recursos da foundation: esta proposta cobre só as três camadas.

## Gates

- **A, necessidade real.** Passa. O problema é de quem faz o setup agora. Está medido no Brand Boost:
  seis sugestões rejeitadas e nenhuma norma gravada. O pedido do humano registra a falta.
- **B, mínimo viável.** Passa no degrau *instrução*. O comportamento é uma conversa conduzida pela
  skill, sem nada que um hook precise garantir, e o que já existe (sugestão, *Edição guiada*,
  comandos de gravação) não resolve, porque sempre parte de uma sugestão do Claude. **O B cortou:**
  a skill própria, que seria um degrau acima e uma porta nova, e qualquer mudança no processo de
  sugestão.

## Aprovação da proposta

Aprovada por Bortoli Rafael em 2026-11-29.

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `scripts` | guideline | na mudança em `setup.py` |
| `scripts/test-python.sh` | runner | no teste da entrega, com o lint das skills e o de repetição |

## Histórias

**H1.** Como pessoa que faz o setup, quero escrever eu mesma cada princípio, guideline ou guardrail,
com a ajuda do Claude, para sair do setup com a norma que quero quando as sugestões não servem.

- **Critério:**
  - o procedimento *Conversa de uma sugestão* descreve a escolha entre receber sugestões e escrever
    o item, e o caminho da escrita: o texto livre da pessoa, a formulação no formato do tipo, o teste
    do tipo, a proposta do tipo certo quando o item não passa, uma pergunta por vez para o que falta,
    e as três opções de hoje antes de gravar pelos comandos que já existem;
  - as etapas 3, 5 e 6 do setup oferecem a escolha no começo de cada etapa e apontam o procedimento,
    sem repetir o texto dele;
  - `setup-registrar` aceita a origem `pessoa`, o lint do `setup.md` aprova a linha com ela, e uma
    origem fora do vocabulário continua recusada.

**H2.** Como pessoa que já concluiu o setup, quero escrever itens novos pelo rethink, para não
depender de refazer o setup.

- **Critério:**
  - o passo 4 do rethink oferece a mesma escolha e aponta o mesmo procedimento;
  - o item escrito pela pessoa se registra como `criado`, que o `rethink-record` já aceita.

## Independência

É um plano e não dois. Só H1 entregue já é útil, mas H2 depende do procedimento que H1 escreve, e as
duas mudam a mesma conversa: separá-las criaria dependência entre planos.

**Concorrência:** o `0025-fix-empty-resource-notice`, em desenvolvimento, também muda
`setup/SKILL.md` e `rethink/SKILL.md`, mas em outras etapas (a 4 do setup e o passo 3 do rethink) e
outro comportamento: o aviso de projeto sem recurso. Não concorrem pela definição do codex. O
cuidado é de execução: quem executar o segundo parte do arquivo como o primeiro o deixou.

## Decisões e riscos

- **D-01.** O procedimento *Conversa de uma sugestão* é a fonte única do caminho da escrita. O setup e
  o rethink só oferecem a escolha e apontam o procedimento, para o lint de repetição não acusar
  regra em dois lugares.
- **D-02.** A origem `pessoa` entra só no setup (`ORIGENS`, `setup.py:23`). O rethink não registra
  origem, e a decisão `criado` já cobre o item escrito.
- **D-03.** A escolha é por etapa, não por item. Depois de cada item escrito, a skill oferece três
  saídas: **Escrever outro**, **Ver sugestões** e **Próxima etapa**. Quem escreveu os seus também pode
  ver as sugestões.
- **D-04.** O teto de princípios da seção *Princípio* conta os escritos pela pessoa como conta os
  sugeridos. Nada muda no teto.
- **D-05.** O rethink não muda no passo 0. O risco da proposta não se confirma: `rethink.start`
  recusa só a mudança vazia (`rethink.py:71`), então "a norma não foi escrita no setup" é aceita como
  a mudança declarada.
- **Risco de usabilidade no guardrail.** Quem descreve o guardrail não escreve regex: o Claude
  escreve o detector e o par proibido e permitido, e o `adicionar-guardrail` já recusa a regra que
  não nega o proibido. Fica para o teste da entrega conferir que a conversa não pede regex à pessoa.

## Lacunas

| # | Lacuna | Destino |
|---|---|---|
| L-01 | **Medido** no teste da entrega, em 2026-11-29. O ambiente foi uma cópia descartável do Brand Boost, com o pacote local carregado por `--plugin-dir` numa sessão headless nova, e Claude fez o papel da pessoa. Foram escritos e gravados como `criado` um guardrail, um princípio e uma guideline, e em nenhum momento se pediu regex à pessoa. Depois de cada item escrito, porém, a skill ofereceu só "o próximo item" ou "concluir": **Ver sugestões** nunca apareceu (D-03). No procedimento, as três saídas estão numa frase solta depois de *Registro* (`suggestion-conversation.md:65`), fora da lista numerada que a skill seguiu passo a passo | **Resolvida em 2026-11-29**, com o ajuste aprovado pelo humano: as três saídas viram o passo 5 da lista de *Escrever o item*, e **Ver sugestões** passa o resto da etapa ao modo de sugestões. **Remedido** com o mesmo harness, numa cópia nova, até o primeiro item: depois do guardrail gravado, a skill ofereceu **Escrever outro**, **Ver sugestões** e **Concluir**, que é a *Próxima etapa* no passo 4, o último do rethink. `scripts/test-python.sh` verde, com 1.130 testes |

## Tarefas

- [x] Acrescentar a `test_setup.py` o caso de `registrar` com a origem `pessoa`, gravando e passando
  no lint do `setup.md`, e rodá-lo vermelho (`dc.py verificar <plano> --dry-run`).
- [x] Acrescentar `pessoa` a `ORIGENS` em `setup.py` e rodar o teste verde.
- [x] Escrever em `procedures/suggestion-conversation.md` a escolha e o caminho da escrita (H1, D-01,
  D-03).
- [x] Ajustar as etapas 3, 5 e 6 de `.claude/skills/setup/SKILL.md`, com `pessoa` no vocabulário de
  origem, e o passo 4 de `.claude/skills/rethink/SKILL.md` (H1, H2).
- [x] Conferir se `docs/guide/` e o `README.md` descrevem a conversa do setup e do rethink; atualizar
  só o que descrevem.
- [x] Rodar `scripts/test-python.sh` inteiro, verde, e o `dc.py verificar <plano>`.
