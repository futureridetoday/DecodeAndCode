---
# about
name: planos
type: doc
project: DecodeAndCode
description: Registro dos planos aprovados para desenvolvimento — fonte da numeração sequencial e da situação de cada plano
tags: [plan, registro, decode-and-code]

# history
author: Bortoli
created: 2026-08-22
status: draft
version: 1.0.0
updated: 2026-08-22

# system
scope: project
auto_load: false
dependencies: []
---

# Planos aprovados

Registro dos planos que entraram em desenvolvimento. Planos no `_inbox/` **não aparecem aqui** — só
entram na aprovação, momento em que recebem o número.

Este arquivo é a **fonte da numeração**: o script lê o maior número em uso e toma o próximo.

<!-- planos:start -->
| # | Plano | Core | Módulo | Origem | Situação | Aprovado |
|---|---|---|---|---|---|---|
| 0001 | [decode-and-code-foundation](model/0001-decode-and-code-foundation/0001-decode-and-code-foundation.md) | model | decode-and-code | — | concluído | 2026-08-23 |
| 0002 | [record-plan-closure](model/0002-record-plan-closure.md) | model | record-plan-closure | — | concluído | 2026-08-27 |
| 0003 | [derive-handoff-prompt](model/0003-derive-handoff-prompt.md) | model | derive-handoff-prompt | — | concluído | 2026-08-27 |
| 0004 | [installable-method](model/0004-installable-method/0004-installable-method.md) | model | installable-method | — | concluído | 2026-08-27 |
| 0005 | [plugin-release-distribution](model/0005-plugin-release-distribution.md) | model | plugin-release-distribution | — | concluído | 2026-09-01 |
| 0006 | [e2e-fixes](model/0006-e2e-fixes.md) | model | e2e-fixes | — | concluído | 2026-10-16 |
| 0007 | [add-norm-writers](model/0007-add-norm-writers.md) | model | add-norm-writers | — | concluído | 2026-11-15 |
| 0008 | [wire-huddle-cycle](model/0008-wire-huddle-cycle.md) | model | wire-huddle-cycle | — | concluído | 2026-11-15 |
| 0009 | [onboard-new-project](model/0009-onboard-new-project/0009-onboard-new-project.md) | model | onboard-new-project | — | concluído | 2026-11-15 |
| 0010 | [fix-norma-entry-gate](model/0010-fix-norma-entry-gate.md) | model | fix-norma-entry-gate | — | concluído | 2026-11-17 |
| 0011 | [fix-norma-config-claims](model/0011-fix-norma-config-claims.md) | model | fix-norma-config-claims | — | concluído | 2026-11-19 |
| 0012 | [add-plan-type](model/0012-add-plan-type.md) | model | add-plan-type | — | concluído | 2026-11-19 |
| 0013 | [fix-setup-validation](model/0013-fix-setup-validation.md) | model | fix-setup-validation | — | concluído | 2026-11-19 |
| 0014 | [fix-review-plan-claims](model/0014-fix-review-plan-claims.md) | model | fix-review-plan-claims | — | concluído | 2026-11-19 |
| 0015 | [add-plan-size-advice](model/0015-add-plan-size-advice.md) | model | add-plan-size-advice | — | concluído | 2026-11-20 |
| 0016 | [setup-principles](model/0016-setup-principles.md) | model | setup-principles | — | concluído | 2026-11-20 |
| 0017 | [setup-resources](model/0017-setup-resources.md) | model | setup-resources | — | concluído | 2026-11-20 |
| 0018 | [norm-evolution-log](model/0018-norm-evolution-log.md) | model | norm-evolution-log | — | concluído | 2026-11-20 |
| 0019 | [norm-evolution-evidence](model/0019-norm-evolution-evidence.md) | model | norm-evolution-evidence | — | concluído | 2026-11-21 |
| 0020 | [add-norm-rethink](model/0020-add-norm-rethink.md) | model | add-norm-rethink | — | concluído | 2026-11-22 |
| 0021 | [fix-packaged-norm-links](model/0021-fix-packaged-norm-links.md) | model | fix-packaged-norm-links | — | concluído | 2026-11-23 |
| 0022 | [persona-spike](model/0022-persona-spike.md) | model | persona-spike | — | concluído | 2026-11-23 |
| 0023 | [persona-ablation-spike](model/0023-persona-ablation-spike.md) | model | persona-ablation-spike | — | concluído | 2026-11-23 |
| 0024 | [add-prd-large-proposal](0024-add-prd-large-proposal.md) | — |  | — | concluído | 2026-11-28 |
| 0025 | [fix-empty-resource-notice](0025-fix-empty-resource-notice.md) | — |  | — | concluído | 2026-11-29 |
| 0026 | [add-guided-norm-writing](0026-add-guided-norm-writing.md) | — |  | — | concluído | 2026-11-29 |
| 0027 | [add-norm-onboarding](0027-add-norm-onboarding/0027-add-norm-onboarding.md) | — |  | — | concluído | 2026-12-02 |
| 0028 | [fix-rethink-decision-update](0028-fix-rethink-decision-update.md) | — |  | — | concluído | 2026-12-04 |
| 0029 | [fix-execution-commit-rule](0029-fix-execution-commit-rule.md) | — |  | — | concluído | 2026-12-04 |
| 0030 | [fix-small-plan-id](0030-fix-small-plan-id.md) | — |  | — | concluído | 2026-12-05 |
| 0031 | [add-huddle-github-identity](0031-add-huddle-github-identity/0031-add-huddle-github-identity.md) | model |  | — | em desenvolvimento | 2026-12-17 |
| 0032 | [add-huddle-memory-triage](0032-add-huddle-memory-triage/0032-add-huddle-memory-triage.md) | — |  | — | em desenvolvimento | 2026-12-18 |
<!-- planos:end -->

> A **situação** é projetada a partir do estado das unidades — `em desenvolvimento` enquanto houver
> unidade não verificada, `concluído` quando todas passarem. Nunca se edita à mão.

> O miolo entre `<!-- planos:start -->` e `<!-- planos:end -->` é **projeção de script**. Texto
> escrito ali se perde na próxima execução.
