#!/usr/bin/env python3
"""Teste declarado do plano 0028 — quem executa commita ao fim de cada tarefa, e o PR vem depois da aprovação."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

_RAIZ = Path(__file__).resolve().parents[5]
_CODEX = _RAIZ / ".claude/skills/decode-and-code/codex/stages.md"
_SKILL = _RAIZ / ".claude/skills/code/SKILL.md"
_CLAUDE_MD = _RAIZ / ".claude/CLAUDE.md"


def _secao_code() -> str:
    texto = _CODEX.read_text(encoding="utf-8")
    m = re.search(r"^## Code\n(.*?)(?=^## )", texto, re.S | re.M)
    assert m, "seção Code ausente do codex"
    return m.group(1)


def _allowed_tools() -> str:
    m = re.search(r'^allowed-tools:\s*(.+)$', _SKILL.read_text(encoding="utf-8"), re.M)
    assert m, "allowed-tools ausente"
    return m.group(1)


class RegraCommitTest(unittest.TestCase):
    def test_codex_traz_commit_por_tarefa_e_pr_depois_da_aprovacao(self) -> None:
        secao = _secao_code()
        self.assertRegex(secao, r"(?i)commit\w* ao fim de cada tarefa")
        self.assertRegex(secao, r"(?i)\bPR\b")
        self.assertRegex(secao, r"(?i)depois da aprovação")

    def test_allowed_tools_libera_add_e_commit_sem_push_nem_gh(self) -> None:
        tools = _allowed_tools()
        self.assertIn("Bash(git add *)", tools)
        self.assertIn("Bash(git commit *)", tools)
        self.assertNotIn("git push", tools)
        self.assertNotIn("gh", re.findall(r"Bash\((\w+)", tools))

    def test_nada_diz_nao_commita(self) -> None:
        for caminho in (_SKILL, _CLAUDE_MD):
            self.assertNotIn("não commita", caminho.read_text(encoding="utf-8"), caminho.name)


if __name__ == "__main__":
    unittest.main()
