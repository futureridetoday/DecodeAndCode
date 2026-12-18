---
unit_id: 0032-01
unit_type: dev
state: verified
test: .claude/skills/decode-and-code/scripts/tests/test_huddle_destino.py
verified_at: 2026-12-18
approved_by: Bortoli Rafael
approved_at: 2026-12-18
---

# 0032-01 — huddle-memory-triage

## História

Realiza as quatro histórias do plano `0032`, que formam uma entrega só (plano, *Independência*):

- **H1.** Como usuário do DC, quero que Claude registre no huddle só o que continua valendo depois
  que o plano fecha, para que o huddle mostre como a memória do projeto se forma.
- **H2.** Como usuário do DC, quero que toda entrada nova declare o destino recomendado, para saber
  desde a abertura para onde a resposta vai.
- **H3.** Como usuário do DC, quero sair de cada entrada do huddle sabendo em que ela virou e onde
  ficou, para acompanhar a memória do projeto sem abrir arquivo.
- **H4.** Como usuário do DC, quero revisar a memória do Claude sobre o projeto, para que uma
  orientação substituída não continue valendo a partir dela.

Contexto medido no derive, em 2026-12-18, sobre o commit `d40c402` (já com o 0031): os cinco
gatilhos estão em `codex/concepts.md:199`; a seção *Code* manda o achado fora do escopo para
"um pedido novo ou uma entrada no huddle"; `.claude/skills/code/SKILL.md:83` diz "Achado fora do
escopo vira entrada no huddle"; `huddle.py` tem `TIPOS` e `EVIDENCIAS` (linhas 118 e 122) e
`abrir(arquivo, tipo, texto, autor, evidencia=None)` (linha 416); `_huddle_pauta` em `dc.py:686`
imprime só a primeira linha do corpo de cada aberta. A identidade do huddle já é o login do GitHub
confirmado (plano 0031) — esta unidade não a toca.

A proposta e o raciocínio da triagem estão no plano, `## Proposta`, itens 1 a 7: é de lá que sai o
texto do codex.

## Critério de aceite

1. **Codex, seção *Huddle* (H1).** Traz o propósito (o ponto entre o chat e a memória escrita do
   projeto), a triagem em seis passos com o teste de fundo ("continua valendo depois que o plano
   fechar?") e a fronteira do passo 6, o vocabulário de destino (`D-01`), os dois caminhos, quem
   decide cada destino, como cada destino se grava (`D-05`) e as saídas de uma entrada (um destino,
   o descarte com motivo, ou aberta). A linha "Claude registra quando decidiu sozinho…" e a saída
   "decisão" não estão mais nela; "zero entradas é o resultado normal de uma etapa" está. As linhas
   da identidade pelo login (0031) ficam como estão.
2. **Fecho (H1).** `dc.py huddle-fecho` imprime a triagem: a saída contém os seis passos e não
   contém "decidiu sozinho".
3. **Achado fora do escopo (H1, `D-07`).** A seção *Code* do codex e o passo 7 da skill `code` dizem
   que o achado fora do escopo vira pedido novo, `fix` pela `diagnose` ou o backlog do projeto
   quando ele tem um, e, sem backlog, vai ao relatório como pedido ao usuário — nunca o huddle.
   `grep -n "entrada no huddle" .claude/skills/code/SKILL.md` não acha o achado fora do escopo.
4. **`huddle-abrir` sem destino (H2, `D-02`).** Sem `--destino`, ou com valor fora de `DESTINOS`,
   sai com código 1, imprime o vocabulário e não grava nada (o arquivo fica byte a byte igual, ou
   não é criado). Nunca código 2 do argparse.
5. **`huddle-abrir` com destino (H2, `D-02`).** Com `--destino guideline`, o corpo termina na linha
   `Destino: guideline`; com `--destino memória --evidencia L-03`, a ordem é texto, `Destino:` e
   `Evidência:`, nessa ordem, e a primeira linha não vazia do corpo continua sendo a do texto.
   Cada um dos sete valores de `DESTINOS` é aceito.
6. **Pauta (H2).** `dc.py huddle-pauta`, para uma aberta com `Destino: foundation`, imprime a linha
   da entrada com `destino: foundation`; para uma aberta sem `Destino:`, a linha sai como hoje.
7. **Lint (H2, `D-03`).** `huddle.lint_arquivo` aprova entrada sem `Destino:` e reprova entrada com
   `Destino:` fora de `DESTINOS`, com o id e o vocabulário na mensagem. O huddle deste repositório
   (`docs/plan/system/huddle/*.md`) continua passando em `dc.py huddle-lint` sem nenhuma edição.
8. **Esqueleto (`D-03`).** O arquivo que `huddle.iniciar` cria não diz mais "uma decisão de plano" e
   aponta os destinos do codex; o texto atual do esqueleto **não** entra em `ESQUELETO_ANTERIOR`, e
   `migracao.py` não reescreve um huddle criado antes desta unidade (teste: um arquivo com o
   esqueleto de hoje passa por `migracao` sem mudar).
9. **Skills que fecham a etapa (H2, `D-08`).** Em `decode`, `review-plan`, `derive`, `code` (o fecho
   e a entrada `revisitar` do `aprovar`), `diagnose`, `setup` e `rethink`, toda chamada de
   `huddle-abrir` leva `--destino <destino>`; nenhuma copia a triagem nem o vocabulário — elas
   apontam para o codex. `grep -rn "huddle-abrir" .claude/skills/*/SKILL.md` só acha chamadas com
   `--destino`, fora das listas de subcomandos e da referência de tipos.
10. **Skill `huddle`, início e `registrar` (H2, H3).** Ao começar sem argumento, depois do login, a
    skill oferece os dois caminhos pela ferramenta de perguntas e segue o escolhido. O `registrar`
    pergunta também o destino recomendado, dentro do vocabulário, e grava com `--destino`.
11. **Caminho 1 (H3, `D-04`, `D-05`).** Cada entrada fechada termina numa mensagem ao usuário com o
    destino e o lugar, e a linha de `## Fechadas` grava `<destino>: <onde ficou>` ou
    `descartada: <motivo>`. Foundation, princípio, guideline, guardrail, `CLAUDE.md` e método só se
    gravam com o sim do usuário, que pode trocar o destino recomendado; a memória do Claude se grava
    sem pedir, com o usuário informado na hora. `huddle-fechar` não ganha checagem nova.
12. **Caminho 2 (H4, `D-06`).** A skill lista cada memória do diretório de memória automática que a
    sessão informa, com o nome, o tipo e a descrição; edita ou remove uma memória só depois do
    pedido explícito do usuário para ela, e remover tira também a linha do `MEMORY.md`; não cria
    memória nova; sem memória automática na sessão, ou sem memória gravada, diz isso e encerra o
    caminho. Nenhum caminho de memória é montado por script, e não há subcomando novo no `dc.py`.
13. **Guias (H1, `L-01`).** `docs/guide/huddle.md` diz o que entra, o que não entra, os dois
    caminhos e quem decide cada destino; a seção *O huddle* do `README.md` e a seção *huddle* de
    `docs/guide/commands.md` não descrevem mais os gatilhos antigos nem a saída "decisão".
    `grep -rn "decidiu sozinho\|decidiu algo sozinho" README.md docs/guide` não acha nada.
14. **Uma fonte por fato (`D-08`).** O lint de repetição de `tests/test_lint_skill.py` passa: nenhuma
    skill copia o texto novo do codex.
15. `scripts/test-python.sh` verde, lint das skills e do codex inclusive.

O teste da unidade é `tests/test_huddle_destino.py` (critérios 2, 4 a 8). O 1, o 3 e o 9 a 13 se
conferem por leitura e pelos `grep` acima, com a saída no relatório; o 14 e o 15, pela suíte.

## Tarefas

1. Escrever `tests/test_huddle_destino.py` com os critérios 2 e 4 a 8 e rodá-lo vermelho; guardar a
   saída para o relatório. Isolar a configuração global do git como os testes do 0031 fazem
   (`GIT_CONFIG_GLOBAL` num arquivo temporário com `decode-and-code.github-login`,
   `GIT_CONFIG_NOSYSTEM=1`; ver `tests/test_huddle_identity.py`).
2. `huddle.py`: constante `DESTINOS` ao lado de `TIPOS` (`D-01`); `abrir(…, destino=None)` valida o
   valor quando dado e escreve `Destino:` antes de `Evidência:`; `_entradas` lê o `destino` como lê
   a `evidencia`; `lint_arquivo` reprova `Destino:` fora do vocabulário; `pauta` devolve o destino;
   o esqueleto (`_CONTEUDO_INICIAL`) troca "uma decisão de plano" pelos destinos do codex, sem
   tocar em `ESQUELETO_ANTERIOR`.
3. `dc.py`: `--destino` opcional no subparser de `huddle-abrir`, com o vocabulário no `help`;
   `_huddle_abrir` recusa a ausência com código 1 e o vocabulário; `_huddle_pauta` imprime o
   destino da aberta que o tem.
4. Ajustar os testes que chamam `huddle-abrir` pelo `dc.py` sem destino — `tests/test_dc.py` (por
   volta das linhas 814, 849, 1280 e 1296) e `tests/test_huddle_identity.py` (por volta das linhas
   200, 211, 558 e 576) — para passar `--destino`; ajustar `tests/test_huddle_esqueleto.py`
   (`test_pares_do_esqueleto_anterior`, ver `## Decisões e lacunas`, *Achado do derive*).
5. Codex: seção *Huddle* de `concepts.md` (critério 1) e a linha do achado fora do escopo na seção
   *Code* de `stages.md` (critério 3). Achar a seção pelo título com `dc.py codex <Título>`.
6. Skills: a linha de fecho de `decode`, `review-plan`, `derive`, `code`, `diagnose`, `setup` e
   `rethink` ganha `--destino <destino>`; a entrada `revisitar` do `aprovar` da `code` também; o
   passo 7 da `code` muda o achado fora do escopo (critério 3).
7. Skill `huddle`: a escolha do caminho no início; o caminho 1 com as saídas por destino (as cinco
   saídas de hoje viram os destinos de `D-05`, o descarte e o manter); o caminho 2 (critério 12); o
   `registrar` com o destino; a `description` do frontmatter acompanha (hoje diz "decide, promove a
   guideline ou guardrail, descarta ou mantém").
8. Guias: `docs/guide/huddle.md` (*Como funciona* e *A conversa*), `README.md` (*O huddle*) e
   `docs/guide/commands.md` (*huddle*) — critério 13.
9. Rodar `tests/test_huddle_destino.py` verde e `scripts/test-python.sh` inteiro; commitar.

## Arquivos

| Arquivo | O que muda |
|---|---|
| `.claude/skills/decode-and-code/scripts/huddle.py` | `DESTINOS`, `abrir`, `_entradas`, `lint_arquivo`, `pauta`, esqueleto |
| `.claude/skills/decode-and-code/scripts/dc.py` | `--destino` no `huddle-abrir`, recusa no handler, destino na pauta |
| `.claude/skills/decode-and-code/codex/concepts.md` | seção *Huddle* |
| `.claude/skills/decode-and-code/codex/stages.md` | seção *Code*: achado fora do escopo |
| `.claude/skills/huddle/SKILL.md` | os dois caminhos, fechamento com destino, revisão da memória, `registrar` com destino |
| `.claude/skills/code/SKILL.md` | achado fora do escopo; `--destino` no fecho e no `revisitar` |
| `.claude/skills/decode/SKILL.md` | `--destino` no fecho |
| `.claude/skills/review-plan/SKILL.md` | `--destino` no fecho |
| `.claude/skills/derive/SKILL.md` | `--destino` no fecho |
| `.claude/skills/diagnose/SKILL.md` | `--destino` no fecho |
| `.claude/skills/setup/SKILL.md` | `--destino` no fecho |
| `.claude/skills/rethink/SKILL.md` | `--destino` no fecho |
| `docs/guide/huddle.md` | o que entra, o que não entra, os dois caminhos, quem decide |
| `README.md` | seção *O huddle* (`L-01`) |
| `docs/guide/commands.md` | seção *huddle* (`L-01`) |
| `.claude/skills/decode-and-code/scripts/tests/test_huddle_destino.py` | novo |
| `.claude/skills/decode-and-code/scripts/tests/test_dc.py` | `--destino` nas chamadas de `huddle-abrir` |
| `.claude/skills/decode-and-code/scripts/tests/test_huddle_identity.py` | `--destino` nas chamadas de `huddle-abrir` |
| `.claude/skills/decode-and-code/scripts/tests/test_huddle_esqueleto.py` | o par antigo deixa de exigir o texto no esqueleto novo |

## Guidelines

| Guideline | Onde |
|---|---|
| Scripts | [scripts](../../../.claude/rules/scripts.md), seção *Scripts* |

## Recursos

| Recurso | Tipo | Onde entra |
|---|---|---|
| `huddle` | skill | os dois caminhos e o fechamento com destino |
| `code` | skill | o achado fora do escopo vai para o backlog ou para `fix` |
| `dc.py` (`huddle-abrir`, `huddle-fecho`, `huddle-pauta`) | script | o destino obrigatório; o fecho imprime a triagem; a pauta mostra o destino |

## Decisões e lacunas

Do plano `0032`, valem todas: `D-01` (vocabulário `memória`, `foundation`, `princípio`,
`guideline`, `guardrail`, `claude-md`, `método`; o descarte é saída, não destino), `D-02` (flag
opcional no argparse, recusa no handler com código 1; `Destino:` antes de `Evidência:`), `D-03`
(o lint aceita entrada antiga; o esqueleto atual fora de `ESQUELETO_ANTERIOR`), `D-04`
(`huddle-fechar` sem checagem nova), `D-05` (como cada destino se grava: memória sem pedir;
princípio, guideline e guardrail pelo `rethink` ou plano `rule`; foundation pelo `rethink` ou plano;
`CLAUDE.md` com o sim, no próprio huddle; método por `huddle-fechar <H-XX> método`), `D-06` (memória
do Claude Code: o diretório que a sessão informa, `MEMORY.md` como índice, o tipo em `metadata.type`;
`Read`, `Glob` e `Edit`, sem `dc.py` novo), `D-07` (trabalho identificado nunca vai ao huddle),
`D-08` (uma fonte por fato: a regra só no codex) e `D-09` (cumprida: o 0031 entrou no `dev` pelo
PR #120, merge `d40c402`). Riscos `R-01` a `R-03`.

**R-03 medido no derive.** São 19 arquivos: em 7 muda só a linha de fecho, em 3 testes só se
acrescenta `--destino` às chamadas; o trabalho de julgamento está no codex, na skill `huddle` e nos
três guias. Cabe numa sessão; a unidade não volta à revisão.

**Achado do derive — o teste do esqueleto.** `tests/test_huddle_esqueleto.py`,
`test_pares_do_esqueleto_anterior`, exige que o texto novo de cada par de `ESQUELETO_ANTERIOR`
esteja no esqueleto atual. O terceiro par tem como texto novo o parágrafo de hoje ("para uma decisão
de plano…"), que `D-03` manda trocar. O teste passa a conferir só que o texto antigo de cada par não
está no esqueleto atual; o par fica como está, e a migração de um huddle de antes do redesign
continua gravando o texto do par, que o lint aceita.

**L-01 — README e guia de comandos (proposta no derive, aprovada com as unidades).** O plano lista
só `docs/guide/huddle.md`, mas a seção *O huddle* do `README.md` ("Claude abre uma entrada quando
decidiu algo sozinho…", "cada entrada termina numa decisão…") e a seção *huddle* de
`docs/guide/commands.md` descrevem os gatilhos e as saídas que este plano tira. Entram na unidade
(critério 13), para a documentação não contradizer o codex.

Os huddles existentes não se editam (plano, *Fora do escopo*).

## Depende de

nada
