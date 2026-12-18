# Instalação

[Início](../../README.md) · [Como funciona](workflow.md) · [Comandos](commands.md) ·
[Personalização](customization.md) · [Huddle](huddle.md) · **Instalação** · [FAQ](faq.md)

## Instalar

Dentro do Claude Code:

```
/plugin marketplace add futureridetoday/DecodeAndCode@main
```

```
/plugin install decode-and-code@future-ride-today
```

O primeiro comando registra o marketplace deste repositório, fixado no branch `main`, que é o de
produção. O `@main` persiste entre atualizações. O segundo comando instala o plugin.

**Por upload:** Customize → Plugins → *upload a custom plugin file*, com o zip do
[Release](https://github.com/futureridetoday/DecodeAndCode/releases) mais recente.

## Instalar no escopo do projeto

Instale no escopo do projeto, e não só no seu usuário. Assim cada colega que clonar o repositório
trabalha com as mesmas guidelines e os mesmos guardrails. Pelo terminal:

```bash
claude plugin install decode-and-code@future-ride-today --scope project
```

O `setup` também propõe gravar a habilitação em `.claude/settings.json`. Mesmo assim, cada pessoa
instala o plugin uma vez por clone: o escopo do projeto só declara que ele está habilitado.

## Depois de instalar

1. Reinicie o Claude Code.
2. Ao abrir a sessão, o aviso diz que o setup está pendente. Rode `/decode-and-code:setup`.
3. Traga o primeiro pedido com `/decode-and-code:decode <pedido>`.

Requisitos: `git`, o seu login do GitHub (o huddle identifica você por ele, e você o confirma na
primeira vez) e `python3` 3.10 ou mais novo. O `gh` (GitHub CLI) é opcional: autenticado, ele
propõe o login sozinho. Os scripts do plugin só usam a biblioteca padrão.

## Atualizar

```
/plugin marketplace update future-ride-today
```

```
/plugin update decode-and-code@future-ride-today
```

O primeiro comando atualiza o catálogo do marketplace. O segundo baixa o zip do Release novo, confere
o `sha256` e instala. **Reinicie o Claude Code** para aplicar.

**Atualizar o plugin não é repensar o projeto.** A atualização troca a versão do método. Quando é o
projeto que muda de rumo, o que se revisa são os princípios, as guidelines, os guardrails e a
foundation dele, com `/decode-and-code:rethink`.

## O huddle passa a ser pelo login do GitHub

A partir desta versão, o huddle identifica cada pessoa pelo login do GitHub, não mais pelo nome de
exibição do git. Depois de atualizar, num projeto que já tinha huddle:

1. Ao abrir a sessão, um aviso diz que o seu huddle precisa ser migrado. Até lá, nada se grava nele.
2. Rode `/decode-and-code:huddle`. Ele confirma o seu login, uma vez por usuário do computador, e
   propõe a migração: o arquivo ganha o nome do login, com as mesmas entradas.

Cada pessoa migra o próprio huddle, com o seu sim; o de outra pessoa não se toca.

## Migrar da 2.x para a 3.0

A 3.0 troca a cópia do método que a 2.x gravava no projeto pelo codex, que viaja no plugin. Depois de
atualizar:

1. Ao abrir a sessão, um aviso diz que o projeto ainda tem o que o método anterior gravou.
2. Rode `/decode-and-code:setup`. Ele conduz a migração antes de tudo, item por item, com o seu sim:
   - **a cópia da norma** em `docs/plan/system/` é apagada;
   - **o seu huddle** troca o esqueleto antigo pelo novo, sem perder entradas;
   - **os planos abertos que citam a norma** só são listados. Eles se atualizam quando você os leva à
     revisão.
3. Os planos antigos, sem `format_version`, continuam valendo pela regra antiga.

Cada huddle é de uma pessoa: a migração dele pede o sim do dono.
