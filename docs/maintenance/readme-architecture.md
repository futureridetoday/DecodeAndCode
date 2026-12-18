---
# about
name: readme-architecture
type: doc
project: DecodeAndCode
description: Arquitetura e estratégia de conteúdo do README e das abas de documentação do plugin, para pessoas e para agentes
tags: [manutencao, readme, documentacao]

# history
author: Bortoli
created: 2026-11-28
status: stable
version: 1.0.0
updated: "2026-12-04"

# system
scope: project
source: local
auto_load: false
checksum: ""
dependencies: [packaging]
---

# Arquitetura e estratégia de conteúdo do README

As cinco decisões da seção 9 foram aprovadas em 2026-11-28, e o README, as abas e o pacote seguem este documento.

## 1. Objetivos

| # | Objetivo | Como se mede |
|---|---|---|
| Principal | O README funciona como FAQ, para a pessoa e para o agente. A pergunta "quais são os comandos?" se responde lendo o README | Um agente num projeto que instalou o plugin responde às perguntas da seção 7 citando o README |
| S1 | Mostrar o problema que o DC resolve e como resolve: princípios, guidelines e guardrails; o mindset de produto, que o codex leva ao planejamento e ao desenvolvimento; os recursos do projeto no decode e no code | Quem lê a página inicial consegue dizer o problema e as quatro peças da resposta |
| S2 | Despertar interesse pela personalização: princípios, guidelines e guardrails | A personalização aparece na página inicial, com um exemplo |
| S3 | Destacar o huddle: a memória escrita do projeto, que qualquer agente lê e cuja evolução a pessoa acompanha | O huddle aparece na página inicial e tem aba própria |

## 2. Públicos

| Público | Chega por | Precisa de |
|---|---|---|
| Quem avalia | o GitHub | entender em 30 segundos o problema e por que o DC é diferente |
| Quem usa | o GitHub ou o próprio projeto | o comando certo, o que acontece depois e quem aprova |
| O agente | o pacote instalado | respostas que se entendem sozinhas, com o comando exato e um título fácil de achar |

## 3. Restrições

- **Abas do GitHub.** O GitHub só cria aba acima do README para arquivos de nome reservado: README,
  LICENSE, CONTRIBUTING, CODE_OF_CONDUCT e SECURITY. Uma aba "FAQ" ou "Comandos" não existe desse
  jeito. As abas de conteúdo precisam ser simuladas (seção 4).
- **O agente só lê o que está no pacote.** Hoje o `_fontes()` de `empacotar.py` não leva o README.
  Decidido: o README entra no pacote. Também é preciso dizer ao agente onde ele está (seção 6).
- **Uma fonte por fato.** O codex é a fonte do método. O README e as abas explicam e apontam, mas
  não repetem regra. O que já está em `docs/recursos/` não pode existir duas vezes (seção 5).
- **O que o pacote não pode levar.** `empacotar.verificar` recusa marcas de outros projetos e
  instância do projeto. O texto que viaja não nomeia o projeto de origem.
- **Idioma e voz.** pt-BR, com a voz da rule do projeto: direta, sem emoji e sem floreio. O interesse
  vem do problema concreto e do exemplo, não de adjetivo.
- **Mindset de desenvolvimento.** O codex não tem esse conceito. O README descreve o que o code
  faz, sem dar nome a isso. O codex leva o mindset de produto ao planejamento e ao desenvolvimento.

## 4. Arquitetura: a página inicial e as abas

### 4.1 Como simular as abas

**Recomendação:** uma barra de links logo abaixo do título, repetida no topo de cada página, que
aponta para arquivos em `docs/guide/`. No GitHub cada link abre uma página, e a barra dá a sensação
de abas. Para o agente, cada aba é um arquivo com um tema só.

```
Início · Como funciona · Comandos · Personalização · Huddle · Instalação · FAQ
```

| Alternativa | Por que não é a recomendação |
|---|---|
| Tudo no README, com `<details>` recolhível | Uma página longa demais para a primeira impressão; o recolhido some na busca visual |
| A wiki do GitHub | Não viaja no pacote e não passa por PR |

### 4.2 As páginas

| Aba | Arquivo | Pergunta que responde | Viaja no pacote |
|---|---|---|---|
| Início | `README.md` | O que é, que problema resolve, como começo, quais são os comandos | sim |
| Como funciona | `docs/guide/workflow.md` | Do pedido à entrega: etapas, aprovações, porte, tipos e correção | sim |
| Comandos | `docs/guide/commands.md` | Cada comando: argumentos, modos, quando usar, o que grava, quem aprova | sim |
| Personalização | `docs/guide/customization.md` | Princípio, guideline, guardrail, foundation e recursos do projeto: o que é cada um, o teste que separa um do outro e como criar | sim |
| Huddle | `docs/guide/huddle.md` | O que é, quando Claude registra, os tipos de entrada e como uma entrada termina | sim |
| Instalação | `docs/guide/install.md` | Instalar, escopo de projeto, atualizar, migrar da 2.x e quando reiniciar | sim |
| FAQ | `docs/guide/faq.md` | Perguntas curtas, cada uma com resposta de uma a três frases e o link para a aba | sim |
| (GitHub) Licença | `LICENSE` | — | já existe |
| (GitHub) Contribuir | `CONTRIBUTING.md` | Rodar os testes, o CI e a pasta `docs/maintenance/`. É a seção "Desenvolvimento" de hoje | não |

`SECURITY.md` e `CODE_OF_CONDUCT.md` ficam de fora até haver quem os use.

### 4.3 A página inicial (README.md)

Ordem, inspirada nas referências:

1. **Título e uma frase.** O gancho: o problema numa linha.
2. **Barra de abas.**
3. **O problema.** Três sintomas concretos de quem usa Claude Code num projeto real: o pedido vago
   vira código, a regra do projeto se perde entre sessões e a entrega fica sem critério.
4. **Como o DC resolve.** Uma tabela "problema → o que o DC faz", no estilo andrej-karpathy-skills:
   - o mindset de produto no planejamento e no desenvolvimento;
   - as regras do projeto: princípios, guidelines e guardrails;
   - os recursos do projeto usados pelo nome no decode e no code;
   - o huddle.
5. **O que é seu e o que é do plugin.** O plugin traz o mecanismo e o codex; o projeto traz as
   regras. Um exemplo de cada camada, com "o teste" de cada uma.
6. **O huddle.** Um parágrafo e um exemplo de entrada.
7. **Começo rápido em 3 passos:** instalar, rodar o `setup` e trazer um pedido.
8. **Comandos (8).** Tabela com o comando, quando usar e o link para a aba Comandos. É a resposta
   direta à pergunta mais comum.
9. **Quero… / Vá para.** A tabela de navegação, no estilo multica, que faz o papel de índice do FAQ.
10. **Quando usar e quando não usar.** Por exemplo: não vale para mudança de uma linha.
11. **Como saber que está funcionando.** Sinais observáveis, como o aviso de abertura, o huddle
    atualizado e as aprovações pedidas.
12. **Evidência.** As 15 unidades de 15, o teste da 3.0 num projeto real e o teste do plano inteiro
    da 3.1.
13. **Licença e contribuição.**

Tamanho-alvo: 150 a 200 linhas.

## 5. O que acontece com `docs/recursos/`

Eram nove arquivos, 797 linhas, um por recurso. As abas cobriam o mesmo assunto, e manter os dois
seria fato em dois lugares.

**Feito:** as abas absorveram `docs/recursos/`, e a pasta deixou de existir.

| Era | Foi para |
|---|---|
| `decode.md` e `decode-and-code.md` | Como funciona e Comandos |
| `setup.md` e `rethink.md` | Comandos e Personalização |
| `huddle.md` | Huddle |
| `hooks.md` | Personalização (o guardrail) e FAQ |
| `create-principle.md`, `create-guideline.md` e `create-guardrail.md` | Personalização |

Quem citava `docs/recursos/` passou a citar a aba: o `CLAUDE.md`, o README, as skills e o
`empacotar.py`.

## 6. Como o agente encontra a documentação

1. **No pacote:** `README.md` e `docs/guide/` entram no `_fontes()` e ficam na raiz do plugin, nos
   mesmos caminhos relativos. Assim os links funcionam no GitHub e no pacote.
2. **Apontamento:** o hook `SessionStart`, que já roda em toda sessão, acrescenta uma linha:
   "Dúvida sobre o decode-and-code: `<raiz do plugin>/README.md`". O custo é uma linha de contexto
   por sessão.
3. **Escrita para busca:**
   - título em forma de pergunta onde couber;
   - a primeira frase de cada seção responde sozinha;
   - o comando sempre em bloco de código;
   - nada importante só em imagem.

## 7. Perguntas que o FAQ precisa responder (lista inicial)

- Quais são os comandos?
- Por onde começo num projeto novo? E num projeto que já usa a 2.x?
- Qual a diferença entre princípio, guideline e guardrail?
- Como crio um guardrail? Como ele bloqueia?
- O que é o huddle e quando Claude escreve nele?
- Qual porte o meu pedido tem? Por que o pequeno não tem derive?
- Como aprovo uma entrega? E se o teste não passar?
- O que é uma lacuna?
- Posso pular a proposta e ir direto ao código?
- Como corrijo um defeito?
- O que viaja no plugin e o que fica no meu projeto?
- Como atualizo o plugin? Preciso migrar alguma coisa?
- Por que o Claude parou e pediu o meu sim?
- O plugin funciona no Cowork?

## 8. Técnicas das referências

| Técnica | De onde | Onde entra |
|---|---|---|
| Tabela problema → solução | andrej-karpathy-skills | Início, item 4 |
| "O teste" de cada regra | andrej-karpathy-skills | Início, item 5, e Personalização |
| Como saber que está funcionando | andrej-karpathy-skills | Início, item 11 |
| Nota de quando não usar | andrej-karpathy-skills e multica | Início, item 10 |
| Gancho de uma linha | multica | Início, item 1 |
| Barra de links como navegação | multica | Barra de abas |
| Começo rápido em 3 passos | multica | Início, item 7 |
| Contagem no título ("Comandos (8)") | multica | Início, item 8 |
| Tabela "Quero… / Vá para" | multica | Início, item 9 |
| Abas de arquivos reservados (LICENSE, CONTRIBUTING) | next.js | Licença e Contribuir |

## 9. Decisões (aprovadas em 2026-11-28)

1. Simular as abas com a barra de links e `docs/guide/` (4.1).
2. A lista de abas (4.2).
3. As abas absorvem `docs/recursos/` (5).
4. A linha de apontamento no `SessionStart` (6).
5. O `CONTRIBUTING.md` recebe a seção "Desenvolvimento".

## 10. Ordem de trabalho, depois das decisões

1. A página inicial, para validar a voz e a estrutura.
2. As abas, uma por vez, absorvendo `docs/recursos/`.
3. O FAQ, por último, porque aponta para as abas.
4. O pacote: `_fontes()`, a linha no `SessionStart` e os testes do empacotamento.
5. Conferir as citações a `docs/recursos/`, rodar a suíte e abrir o PR.
