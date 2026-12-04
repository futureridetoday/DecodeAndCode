# Contribuir

[Início](README.md)

## Rodar os testes

```bash
bash scripts/test-python.sh
```

O harness aceita Python 3.10 ou mais novo, prefere o 3.10 e avisa quando roda em outra versão. O CI
roda em 3.10 fixo, e é ele que prova a compatibilidade com o Cowork
([`language-policy.md`](docs/plan/system/language-policy.md)).

## Como o trabalho entra

- O branch `dev` é o default e recebe todo o trabalho, por pull request.
- O `main` é produção: só recebe a promoção do `dev` na release.
- Trabalho novo passa pelo próprio método, começando por `/decode-and-code:decode`.
- Quem executa commita ao fim de cada tarefa. O push e o pull request só vêm depois da aprovação da
  entrega.

## Manter o plugin

O que só serve a quem mantém o plugin está em [`docs/maintenance/`](docs/maintenance/):

- o [guia do codex](docs/maintenance/codex-guide.md);
- o [empacotamento](docs/maintenance/packaging.md);
- o [procedimento de release](docs/maintenance/release.md);
- os [módulos](docs/maintenance/modules.md);
- a [fronteira entre skills e scripts](docs/maintenance/skills-and-scripts.md);
- a [ativação das instruções](docs/maintenance/activation.md);
- a [arquitetura do README e das abas](docs/maintenance/readme-architecture.md).
