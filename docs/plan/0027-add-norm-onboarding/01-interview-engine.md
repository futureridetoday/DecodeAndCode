---
unit_id: 0027-01
unit_type: dev
state: verified
test: .claude/skills/decode-and-code/scripts/tests/test_interview.py
verified_at: 2026-12-02
approved_by: Bortoli Rafael
approved_at: 2026-12-02
---

# 0027-01 — interview-engine

Unidade técnica: o motor da entrevista, sem mudar skill alguma. Quem o usa é a `0027-02`.

## História

Habilita H1 e H2, da fase 1:

- **H1.** Como pessoa que faz o setup, quero responder para que o projeto existe, as qualidades que o
  guiam e as trocas entre elas, para sair com princípios que são meus.
- **H2.** Como pessoa que faz o setup, quero rever as respostas e os itens antes de qualquer gravação,
  para aprovar o conjunto ou mudar uma resposta.

## Critério de aceite

Num projeto em `tempfile`, com o `setup.md` criado por `setup.iniciar`:

1. `interview-next` devolve a próxima pergunta em JSON, com até 4 opções (`R-04`), na ordem objetivo,
   medida de sucesso, qualidades e trocas, e `{"fim": true}` quando não há mais.
2. `interview-next --only-goal` só pergunta o objetivo e a medida de sucesso.
3. `interview-answer` grava a resposta em `## Respostas` e troca a anterior da mesma chave. Chave ou
   opção desconhecida, resposta vazia e mais de 3 qualidades saem `1`, sem escrever.
4. Três qualidades geram três trocas, uma por par; duas, uma; uma, nenhuma.
5. Trocas em ciclo são acusadas: `interview-answer` mostra o ciclo, `interview-next` devolve `ciclo` no
   lugar de `fim`, e `interview-review` recusa.
6. Trocar o objetivo apaga a medida de sucesso; trocar as qualidades apaga só as trocas que perderam o
   par.
7. `interview-review` mostra as respostas e os itens na ordem princípios, foundation, guidelines e
   guardrails, cada um com a origem e as premissas. Sai `1` com: item `catálogo` ou `gerada` sem
   premissa, ou com premissa que não está nas respostas (`R-06`); guardrail `gerada` (`R-05`);
   princípios que, somados aos que o projeto já tem, passam de 5 (`R-10`).
8. `setup-registrar` aceita as origens `catálogo` e `gerada`, exige `premissas` nas duas, recusa
   `gerada` em guardrail e grava a linha em `## Premissas`.
9. `setup-lint` aprova um `setup.md` sem as seções novas e um com elas (`R-11`), e reprova linha
   malformada nelas.
10. `catalog.carregar` recusa campo desconhecido e campo que falta, com o nome do campo.
11. O pacote construído contém `skills/decode-and-code/catalog/universal.json` (`R-01`).

A suíte inteira continua verde.

## Tarefas

- Escrever `test_interview.py` com os casos acima, vermelho antes do código.
- Criar `catalog/universal.json` com `versao: 1`, as perguntas e as qualidades da seção *Conteúdo do
  catálogo*, e `facetas`, `implica` e `regras` vazios.
- Criar `catalog.py`, com `carregar()`, que lê e valida.
- Em `setup.py`, as seções `## Respostas` e `## Premissas`, as origens novas, o parâmetro `premissas` de
  `registrar` e o lint das duas seções.
- Criar `interview.py`: `proxima`, `responder` e `revisar`.
- Em `dc.py`, `interview-next`, `interview-answer` e `interview-review`, depois dos `setup-*`; e
  `premissas`, opcional, no JSON do `setup-registrar`.
- Acrescentar os três nomes a `SUBCOMANDOS` em `test_dc.py`, e o caso do pacote em
  `test_empacotamento.py`.
- Citar `catalog/` na lista da pasta compartilhada em `.claude/CLAUDE.md` e em
  `docs/maintenance/skills-and-scripts.md`.
- Rodar `./scripts/test-python.sh`.

### Contratos

**Catálogo.** Raiz com exatamente `versao`, `perguntas`, `facetas`, `qualidades`, `implica` e `regras`.

- `perguntas`: lista de `{chave, pergunta, opcoes}` ou `{chave, pergunta, opcoes_por}`. `opcoes` é uma
  lista de até 4 `{id, texto}`, com `descricao` opcional (`L-09`). `opcoes_por` é
  `{objetivo: {<id do objetivo>: [até 4 {id, texto}]}}`.
- `qualidades`: lista de `{id, texto, objetivos}`. `objetivos` é `{<id do objetivo>: posição}`, e a
  posição ordena as candidatas.
- `facetas` é lista, `implica` é lista e `regras` é lista. Nesta unidade só se confere que são listas.

**`## Respostas`,** criada na primeira resposta, depois de `## Perfil`:

```
## Respostas

Catálogo: versão 1

| chave | valores | origem | data |
|---|---|---|---|
| objetivo | vender-ou-captar | pessoa | 2026-12-02 |
| qualidades | experiencia-wow; outro: acessibilidade | pessoa | 2026-12-02 |
| outras-consideradas | ficar-no-ar; tempo-ate-lancar | pessoa | 2026-12-02 |
```

- Valores separados por `; `. O texto livre do Outro é `outro: <texto>`, e `;` nele vira `,`.
- `origem` é `pessoa` ou `código`.
- `outras-consideradas` se grava junto com `qualidades`: as opções mostradas e não marcadas.

**`## Premissas`,** criada na primeira linha, no fim do arquivo: tabela `| chave | respostas |`. `chave` é
a de `## Decisões`, e `respostas` são chaves de `## Respostas` separadas por `; `.

**Comandos.** Saem `0`; `1` quando recusam; `2` com stdin vazio, JSON incompleto ou `setup.md` ausente.

- `interview-next [--only-goal | --chave <chave>]` imprime `{chave, pergunta, varias, max, opcoes}`;
  `--chave` devolve a pergunta da chave mesmo respondida, e sai `1` se ela não vale (`L-13`). Em `qualidades`, traz
  também `lista`, com todas as qualidades, para reconhecer no Outro uma qualidade do catálogo; o
  que não é qualidade dela se grava como `outro: <texto>` (`L-10`). Com objetivo em Outro, `opcoes` vem
  vazia na medida e nas qualidades, e quem formula até 4 é a skill. Nas trocas, `opcoes` são as duas
  qualidades, e a skill escreve o preço de cada uma.
- `interview-answer` lê `{chave, valores, origem}`; `valores` é lista. `consideradas`, opcional, é a lista
  de opções que a skill mostrou quando ela mesma as formulou.
- `interview-review` lê `{itens: [{nome, tipo, origem, premissas, evita, proposta}]}`. `tipo` e `origem`
  usam o vocabulário de `setup.py`; `evita` e `proposta` podem faltar. A saída é markdown para a pessoa
  ler.

**Trocas.** A chave é `troca-<a>-<b>`, com as duas qualidades em ordem alfabética. A qualidade escrita no
Outro entra como slug ASCII em kebab-case, no nome da chave e no valor vencedor. A chave nunca se
interpreta: gera-se a partir dos pares. Troca respondida com `outro:` não ordena o par.

### Conteúdo do catálogo

**`objetivo`,** "O que este projeto precisa fazer pelo negócio?", nesta ordem, com rótulo e descrição
(`L-09`):

| id | Rótulo | Descrição |
|---|---|---|
| `validar-ideia` | Protótipo para testes | Para saber se a ideia tem público antes de investir mais. |
| `vender-ou-captar` | Venda e prospecção | Para gerar vendas, cadastros ou pedidos de contato. |
| `produto-operado` | Produto digital | Para clientes usarem com frequência e pagarem por isso. |
| `automatizar-interno` | Suporte e automação | Para a sua equipe trabalhar com menos tarefas manuais. |

**`medida-de-sucesso`,** "Como se sabe que deu certo?", por objetivo:

| Objetivo | Opções |
|---|---|
| `validar-ideia` | usuários ativos na semana; usuários que voltam; pessoas que se inscrevem ou pagam; resposta à hipótese até uma data |
| `vender-ou-captar` | taxa de conversão; vendas por mês; custo por cliente; contatos captados |
| `automatizar-interno` | horas poupadas por semana; erros evitados; tempo do processo de ponta a ponta; pessoas que adotaram |
| `produto-operado` | receita recorrente; clientes que ficam; chamados por cliente; custo por cliente atendido |

**`qualidades`,** "Que qualidades guiam o projeto? Até três.", nesta ordem de candidatas:

| Objetivo | Ordem |
|---|---|
| `validar-ideia` | `tempo-ate-lancar`, `facilidade-de-mudar`, `facilidade-de-usar`, `custo-de-operacao`, `experiencia-wow`, `dados-corretos` |
| `vender-ou-captar` | `experiencia-wow`, `facilidade-de-usar`, `ficar-no-ar`, `tempo-ate-lancar`, `custo-de-operacao`, `facilidade-de-mudar` |
| `automatizar-interno` | `dados-corretos`, `facilidade-de-mudar`, `custo-de-operacao`, `facilidade-de-usar`, `tempo-ate-lancar`, `experiencia-wow` |
| `produto-operado` | `ficar-no-ar`, `seguranca`, `aguentar-crescimento`, `facilidade-de-mudar`, `custo-de-operacao`, `facilidade-de-usar` |

As dez qualidades são essas mais `privacidade`. Os textos: Experiência WOW (com a descrição "Causa um grande impacto na
experiência do usuário.", `L-11`), ficar no ar, segurança,
privacidade, facilidade de mudar, facilidade de usar, custo de operação, tempo até lançar, dados
corretos e aguentar crescimento. `interview-next` mostra as quatro primeiras que não são implícitas.

## Arquivos

| Caminho | O que muda |
|---|---|
| `.claude/skills/decode-and-code/catalog/universal.json` | novo |
| `.claude/skills/decode-and-code/scripts/catalog.py` | novo: `carregar()` e a validação do formato |
| `.claude/skills/decode-and-code/scripts/interview.py` | novo |
| `.claude/skills/decode-and-code/scripts/setup.py` | seções novas, origens, `premissas` e lint |
| `.claude/skills/decode-and-code/scripts/dc.py` | três comandos e `premissas` no `setup-registrar` |
| `.claude/skills/decode-and-code/scripts/tests/test_interview.py` | novo: o teste declarado |
| `.claude/skills/decode-and-code/scripts/tests/test_dc.py` | `SUBCOMANDOS` |
| `.claude/skills/decode-and-code/scripts/tests/test_empacotamento.py` | o catálogo no pacote |
| `.claude/CLAUDE.md` | `catalog/` na lista da pasta compartilhada |
| `docs/maintenance/skills-and-scripts.md` | `catalog/`, `catalog.py` e `interview.py` |

## Guidelines

| Guideline | Onde |
|---|---|
| Scripts | [scripts](../../../.claude/rules/scripts.md), seção *Scripts* |

## Recursos

- `scripts` (guideline): no código novo.
- `scripts/test-python.sh` (runner): no teste da entrega.

## Decisões e lacunas

- **D-01:** os comandos têm estes nomes, e a lógica fica em `catalog.py` e `interview.py`.
- **D-02:** um arquivo de catálogo, validado ao ler, sem comando de lint. Campo desconhecido recusa.
- **D-03 e D-04:** respostas e premissas moram no `setup.md`, em seções novas. A tabela de `## Decisões`
  continua com 6 colunas. As seções nascem na primeira escrita, e o lint só as confere quando existem.
- **D-05:** a resposta nova substitui a antiga, com os apagamentos do critério 6. Listar os itens
  afetados é da `0027-05`.
- **D-10:** os itens da revisão ficam num JSON fora do projeto, que chega pelo stdin.
- **L-01:** `catalog.py` nasce aqui, e a `0027-03` o amplia.
- **L-02:** as origens `catálogo` e `gerada` e o campo `premissas` nascem aqui, porque a fase 1 já grava
  princípio gerado.
- **Contagem de princípios:** reaproveite a que `rules.criar_principio` usa, com `TETO_PRINCIPIOS`.
- **Só stdlib, Python 3.10** (`R-01`). Nada do catálogo cita projeto algum.

## Depende de

nada
