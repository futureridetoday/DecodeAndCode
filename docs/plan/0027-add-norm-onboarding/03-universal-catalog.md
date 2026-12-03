---
unit_id: 0027-03
unit_type: dev
state: verified
test: .claude/skills/decode-and-code/scripts/tests/test_catalog.py
verified_at: 2026-12-03
approved_by: Bortoli Rafael
approved_at: 2026-12-03
---

# 0027-03 — universal-catalog

## História

Fase 2:

- **H3.** Como pessoa sem domínio técnico, quero responder sobre o contexto do projeto e receber
  guidelines e guardrails com o que cada um evita, para aprovar sabendo o que aprovo.
- **H4.** Como pessoa que faz o setup, quero que o Claude proponha guideline para o que o catálogo não
  cobre, citando a minha resposta, para a norma não ser genérica.

## Critério de aceite

1. Para cada combinação de respostas dos casos de teste, `interview-rules` devolve exatamente as regras
   cuja condição vale, separadas em `entra` e `sugerida`. Há ao menos um caso verdadeiro e um falso por
   regra.
2. Toda faceta decide ao menos uma regra, e toda regra tem `evita`.
3. Todo guardrail do catálogo nega o exemplo proibido e libera o permitido, pela mesma prova do
   `adicionar-guardrail`; toda guideline do catálogo com `paths` é aceita por `criar-guideline` com
   `aguardando: true`.
4. A faceta cuja condição é falsa, ou que não decide regra alguma em aberto, não se pergunta.
5. A entrevista inteira tem até 12 perguntas, e 11 em produção (`R-03`); cada faceta tem até 4 opções
   (`R-04`).
6. Responder uma faceta regrava a linha `implicitas` de `## Respostas` pela tabela de `implica`, e a
   qualidade implícita não aparece nas candidatas.
7. Condição malformada, faceta desconhecida na condição, opção fora da faceta, força fora de `entra` e
   `sugerida` e guardrail sem o par recusam ao carregar, com o nome da regra.
8. Pelo `dc.py`, `setup-registrar` com origem `catálogo` ou `gerada` exige `premissas`, recusa `gerada`
   em guardrail (`R-05`, `R-06`), e `setup-lint` aprova as linhas.
9. `catalog-seen` grava em `## Respostas` a versão do catálogo vista.
10. O catálogo não tem nome de projeto: a verificação do pacote passa (`R-08`).
11. Na skill `setup`, **Mudar uma resposta** manda rodar o `setup-perfil` de novo quando o objetivo muda
    (`L-05`).
12. `interview-review` mostra em `## Respostas` o texto de cada opção escolhida, lido do catálogo, e o
    valor como gravado só onde ele não é opção do catálogo (`L-06`).
13. `interview-review` mostra a proposta que chega como objeto campo a campo, nunca como dict do
    Python; a proposta em texto fica como está (`L-07`).

A suíte inteira continua verde. Na aprovação da entrega, a pessoa percorre a entrevista completa num
projeto descartável e confere que cada regra mostrada diz o que evita.

## Tarefas

- Escrever `test_catalog.py`, vermelho antes do código.
- Em `catalog.py`, validar `facetas`, `implica` e `regras`, e avaliar condição com três valores:
  verdadeira, falsa e em aberto (falta resposta).
- Preencher `facetas`, `implica` e `regras` em `universal.json`.
- Em `interview.py`, o bloco das facetas entre a medida de sucesso e as qualidades, o apagamento da
  resposta cuja pergunta deixou de valer, as implícitas, e `regras`.
- Em `dc.py`, `interview-rules` e `catalog-seen`; os dois em `SUBCOMANDOS` de `test_dc.py`.
- Na skill `setup`, perguntar as facetas, montar guidelines e guardrails a partir do `interview-rules`,
  propor guideline gerada para o que o catálogo não cobre e rodar `catalog-seen` ao concluir.
- Na skill `setup`, em **Mudar uma resposta**, a frase da `L-05`.
- Em `interview.py`, `revisar` mostra o texto da opção (`L-06`).
- Em `interview.py`, `revisar` mostra a proposta em objeto campo a campo (`L-07`).
- Em `procedures/norm-interview.md`, o bloco de contexto, as duas forças e a regra gerada.
- A seção `Catálogo da norma` em `concepts.md`; `docs/guide/customization.md` e `docs/guide/commands.md`.
- Rodar `./scripts/test-python.sh`.

### Contratos

- **Condição:** folha `{faceta: [ids]}`, verdadeira quando uma das respostas está na lista, e os nós
  `{todos: [...]}`, `{algum: [...]}` e `{nao: ...}`. Uma folha tem uma faceta só. Resposta `outro:` não
  está em lista alguma.
- **Faceta:** `{chave, pergunta, varias, opcoes}`, com `quando` opcional.
- **`implica`:** lista de `{quando, qualidades}`, com `quando` em condição.
- **Regra:** `{nome, tipo, desde, forca, vale_quando, evita, proposta}`, com `como_conferir` opcional, que
  a `0027-04` usa. A `proposta` da guideline é `{descricao, corpo}`, com `paths` opcional; a do guardrail,
  `{regra, proibido, permitido}`, na forma do `adicionar-guardrail`.
- **`interview-rules`** imprime `{"entra": [...], "sugerida": [...]}`. Cada item é a regra sem
  `vale_quando`, mais `premissas`: as facetas citadas na condição que têm resposta.
- **Em aberto:** a regra cuja condição ainda depende de resposta que falta. Não olha `## Decisões`.

### Facetas

| Chave | Pergunta | Opções | Condição |
|---|---|---|---|
| `estagio` | Em que estágio o projeto está? | `exploracao`, `mvp`, `producao` | — |
| `horizonte` | Por quanto tempo ele precisa durar? | `semanas`, `meses`, `anos` | `nao` estágio `producao` |
| `quem-mantem` | Quem o mantém? | `so-eu`, `eu-e-agentes`, `time`, `varios-times` | — |
| `dados` (várias) | Que dados ele trata? | `nenhum`, `pessoais`, `pagamento`, `credenciais` | — |
| `exposicao` | Quem chega até ele? | `interno`, `conhecidos`, `publico` | — |
| `custo-do-erro` | O que um erro custa? | `proximo-deploy`, `dinheiro-ou-reputacao`, `irreversivel` | — |

`nenhum` em `dados` não combina com outro valor.

### Implícitas

| Resposta | Torna implícita |
|---|---|
| `dados: pessoais` | `privacidade`, `seguranca` |
| `dados: pagamento` | `seguranca`, `dados-corretos` |
| `dados: credenciais` | `seguranca` |
| `exposicao: publico` | `seguranca` |
| `estagio: producao` | `ficar-no-ar` |
| `custo-do-erro: irreversivel` | `dados-corretos` |

### Regras

Todas com `desde: 1`.

| Regra | Tipo | Força | Vale quando | `paths` | O que pede |
|---|---|---|---|---|---|
| `test-with-change` | guideline | entra | estágio `mvp` ou `producao` | — | mudança de comportamento vem com o teste dela |
| `reversible-migration` | guideline | entra | estágio `producao` | `**/migrations/**/*` | toda migração tem caminho de volta |
| `pinned-dependencies` | guideline | entra | horizonte `anos`, ou estágio `producao` | `**/package.json`, `**/requirements*.txt`, `**/pyproject.toml` | versão de dependência fixada, com lockfile quando há |
| `decision-record` | guideline | sugerida | horizonte `anos`, ou estágio `producao` | `**/*` | decisão difícil de desfazer fica registrada com o porquê |
| `change-through-pr` | guideline | entra | `quem-mantem` `time` ou `varios-times` | `**/*` | mudança entra por PR, com descrição e revisão |
| `no-personal-data-in-logs` | guideline | entra | dados `pessoais` ou `pagamento` | — | log e mensagem de erro não levam dado pessoal nem de pagamento |
| `validate-external-input` | guideline | entra | exposição `conhecidos` ou `publico` | — | entrada externa é validada antes do uso |
| `no-swallowed-errors` | guideline | sugerida | custo do erro `dinheiro-ou-reputacao` ou `irreversivel` | — | erro capturado é tratado, registrado ou relançado |
| `confirm-destructive-action` | guideline | entra | custo do erro `irreversivel` | — | ação destrutiva pede confirmação e tem caminho de volta |
| `no-literal-secret` | guardrail | entra | dados `pessoais`, `pagamento` ou `credenciais` | — | barra chave privada e prefixo de token conhecido em `Write` e `Edit` |
| `no-destructive-sql` | guardrail | sugerida | custo do erro `irreversivel` | — | barra `DROP TABLE`, `DROP DATABASE`, `TRUNCATE` e `DELETE` sem `WHERE` em `Write`, `Edit` e `Bash` |

`evita` é uma linha em linguagem de produto, sem termo de código. Exemplo: "Um erro que some em silêncio
aparece semanas depois, como prejuízo que ninguém sabe explicar."

## Arquivos

| Caminho | O que muda |
|---|---|
| `.claude/skills/decode-and-code/catalog/universal.json` | facetas, implícitas e regras |
| `.claude/skills/decode-and-code/scripts/catalog.py` | validação completa e condições |
| `.claude/skills/decode-and-code/scripts/interview.py` | facetas, implícitas, regras, o texto das opções (`L-06`) e a proposta campo a campo (`L-07`) na revisão |
| `.claude/skills/decode-and-code/scripts/dc.py` | `interview-rules` e `catalog-seen` |
| `.claude/skills/decode-and-code/scripts/tests/test_catalog.py` | novo: o teste declarado |
| `.claude/skills/decode-and-code/scripts/tests/test_interview.py` | os casos que contam perguntas passam a incluir as facetas |
| `.claude/skills/decode-and-code/scripts/tests/test_dc.py` | `SUBCOMANDOS` |
| `.claude/skills/setup/SKILL.md` | facetas, regras do catálogo, regra gerada, `catalog-seen` e o perfil na troca do objetivo (`L-05`) |
| `.claude/skills/decode-and-code/procedures/norm-interview.md` | o bloco de contexto |
| `.claude/skills/decode-and-code/codex/concepts.md` | `Catálogo da norma` |
| `docs/guide/commands.md` | o que o `setup` pergunta |
| `docs/guide/customization.md` | de onde vêm guidelines e guardrails |

## Guidelines

| Guideline | Onde |
|---|---|
| Scripts | [scripts](../../../.claude/rules/scripts.md), seção *Scripts* |

## Recursos

- `scripts` (guideline): no código.
- `scripts/test-python.sh` (runner): no teste da entrega.

## Decisões e lacunas

- **D-06 e D-07:** as implícitas e as onze regras são as das tabelas acima.
- **D-08:** regra com `paths` usa os dela. Sem `paths`, o Claude os propõe a partir do `descobrir`, e a
  pessoa os vê na revisão. Caminho que ainda não existe se grava com `aguardando: true`.
- **D-13:** `catalog-seen` grava a versão vista no fim do setup.
- **Implícita que já estava marcada:** se uma faceta torna implícita uma qualidade marcada,
  `interview-answer` apaga `qualidades`, `outras-consideradas` e as trocas, e a pergunta volta.
- **Resposta que deixou de valer:** a da faceta cuja `quando` ficou falsa se apaga, como o horizonte
  quando o estágio passa a produção.
- **Guardrail de segredo:** o detector casa só formatos conhecidos, e o `permitido` é o exemplo com
  variável de ambiente. O `proibido` usa chave de exemplo pública da documentação, nunca uma real: o
  GitHub examina o repositório. Se a escrita do catálogo esbarrar no hook deste projeto, pare e relate.
- **`**/*` pesa em toda sessão:** o corpo de `decision-record` e o de `change-through-pr` têm uma ou duas
  linhas.
- **Regra gerada:** princípio e guideline, nunca guardrail. Cita a resposta, inclusive a do Outro, e a
  regra de um projeto nunca volta ao catálogo.
- **L-01 e L-02:** `catalog.py`, as origens novas e `premissas` já existem. Aqui o critério 8 os confere
  pelo `dc.py`.
- **L-05:** trocar o objetivo em **Mudar uma resposta** regrava o perfil pelo `setup-perfil`, como o
  passo 1 do rethink na `05`.
- **L-06:** a revisão troca o id da resposta pelo texto da opção no catálogo; resposta fora das opções
  aparece como foi gravada.
- **L-07:** a proposta em objeto sai na revisão como lista de campos, com listas em código e texto de
  várias linhas recuado; achada no teste da entrega, em 2026-12-03.

## Depende de

- `0027-01`: `catalog.carregar()`, o `universal.json` com `facetas`, `implica` e `regras` vazios,
  `interview.py` com `proxima` e `responder`, o formato de `## Respostas` e as origens no
  `setup-registrar`.
- `0027-02`: o fluxo do `setup` com o pacote e a revisão, `procedures/norm-interview.md` e a seção
  `Entrevista` do codex. O texto da skill parte do que ela deixou.
