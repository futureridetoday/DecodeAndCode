---
unit_id: 0027-04
unit_type: dev
state: verified
test: .claude/skills/decode-and-code/scripts/tests/test_code_check.py
verified_at: 2026-12-03
approved_by: Bortoli Rafael
approved_at: 2026-12-03
---

# 0027-04 — code-check

## História

Fase 3:

- **H5.** Como pessoa com um projeto em andamento, quero que o código responda o que consegue e que cada
  regra se confronte com ele, para não adotar regra que o projeto já viola sem saber.

## Critério de aceite

Contra um repositório git real, criado em `tempfile` com a ferramenta de verdade:

1. `descobrir` imprime `## Sinais das facetas` com o número de autores, os arquivos de CI e de deploy, o
   número de tags e as dependências. Nome e e-mail de autor não aparecem em lugar nenhum da saída.
2. Fora de um repositório git, ou sem commit, `descobrir` sai `0` e diz que autores e tags não se
   medem.
3. `interview-rules --check` lista as ocorrências de cada regra como `arquivo:linha`, até 20 por regra,
   com o total, só em arquivos que o git não ignora e que casam com os `paths` da conferência (`R-09`).
   Arquivo ignorado e arquivo fora dos `paths` não aparecem.
4. A regra sem `como_conferir` sai com `conferida: false`.
5. `catalog.carregar` recusa `como_conferir` com campo a mais ou a menos, regex inválido ou `**/*` em
   `paths`.
6. `no-swallowed-errors` e `no-literal-secret` têm `como_conferir`, cada um com um caso que viola e um que
   não viola. As outras nove regras não têm.
7. O `SKILL.md` do `setup` pede, para a regra violada, a decisão entre **Adotar com plano de correção** e
   **Descartar**.

A suíte inteira continua verde.

## Tarefas

- Escrever `test_code_check.py`, vermelho antes do código, com repositório git real.
- Em `descoberta.py`, os sinais e a seção nova no `formatar`.
- Em `catalog.py`, a validação de `como_conferir`; em `universal.json`, o das duas regras.
- Em `interview.py`, a conferência; em `dc.py`, a flag `--check` do `interview-rules`.
- Na skill `setup` e em `procedures/norm-interview.md`: a hipótese da faceta tirada dos sinais, a
  conferência antes da revisão e a decisão sobre a regra violada.
- `docs/guide/commands.md`: o que muda em projeto em andamento.
- Rodar `./scripts/test-python.sh`.

### Contratos

**Sinais,** em `descobrir(projeto)["sinais"]`: `{autores, tags, ci, deploy, dependencias}`.

- `autores`: quantidade de e-mails distintos no `git log`, ou `None`. O e-mail não sai da função.
- `tags`: quantidade em `git tag`, ou `None`.
- `ci`: caminhos que existem entre `.github/workflows/*.yml`, `.github/workflows/*.yaml`,
  `.gitlab-ci.yml`, `.circleci/config.yml` e `azure-pipelines.yml`.
- `deploy`: caminhos que existem entre `Dockerfile`, `docker-compose*.yml`, `vercel.json`,
  `netlify.toml`, `fly.toml`, `render.yaml`, `Procfile` e `app.yaml`.
- `dependencias`: nomes em `dependencies` do `package.json` e em `requirements*.txt`, até 60, em ordem.
  Arquivo malformado vira lista vazia, nunca exceção.

O script não classifica: não diz "produção" nem "time".

**`como_conferir`:** `{paths, viola}`. `viola` é regex aplicado ao texto inteiro do arquivo, com
`re.MULTILINE`, e a linha é a do começo do trecho casado. `paths` casa por `rules.casa_caminho`.

**`interview-rules --check`** acrescenta a cada regra `conferida` e, quando `true`, `ocorrencias` (lista de
`arquivo:linha`) e `total`. Os arquivos vêm de `git ls-files --cached --others --exclude-standard`.
Arquivo que não é UTF-8 se pula. Fora de um repositório git, toda regra sai com `conferida: false`.

## Arquivos

| Caminho | O que muda |
|---|---|
| `.claude/skills/decode-and-code/scripts/descoberta.py` | `sinais` e a seção no `formatar` |
| `.claude/skills/decode-and-code/scripts/catalog.py` | validação de `como_conferir` |
| `.claude/skills/decode-and-code/scripts/interview.py` | a conferência |
| `.claude/skills/decode-and-code/scripts/dc.py` | `--check` |
| `.claude/skills/decode-and-code/catalog/universal.json` | `como_conferir` em duas regras |
| `.claude/skills/decode-and-code/scripts/tests/test_code_check.py` | novo: o teste declarado |
| `.claude/skills/setup/SKILL.md` | hipótese, conferência e decisão |
| `.claude/skills/decode-and-code/procedures/norm-interview.md` | o projeto em andamento |
| `docs/guide/commands.md` | o `setup` em projeto em andamento |

## Guidelines

| Guideline | Onde |
|---|---|
| Scripts | [scripts](../../../.claude/rules/scripts.md), seção *Scripts* |

## Recursos

- `scripts` (guideline): pede ao menos um caso que execute o git de verdade, e não mock.
- `scripts/test-python.sh` (runner): no teste da entrega.

## Decisões e lacunas

- **D-09:** a conferência é regex que o script roda, só onde o regex é confiável. A skill diz à pessoa
  que regra não se confere sozinha.
- **D-11:** o Claude propõe a resposta da faceta como hipótese, citando o sinal, e a pessoa confirma. A
  resposta confirmada se grava com origem `código`. Horizonte e custo do erro sempre se perguntam.
- **Regra violada:** **Adotar com plano de correção** põe a regra no pacote, e o `detalhe` do
  `setup-registrar` leva "correção pendente: N ocorrências". Ao concluir, a skill lista essas regras e
  recomenda um `decode` para cada correção. O setup não cria plano. **Descartar** registra `rejeitada`,
  com o motivo.
- **A conferência de segredo não imprime o trecho casado,** só `arquivo:linha`.
- **O setup nunca lê o repositório inteiro no contexto** (`R-09`): quem lê os arquivos é o script, e a
  saída tem teto.

## Depende de

- `0027-02`: a etapa da revisão na skill `setup` e `procedures/norm-interview.md`.
- `0027-03`: as facetas, as onze regras, `interview-rules` com a saída `{entra, sugerida}` e o campo
  opcional `como_conferir` na regra.
