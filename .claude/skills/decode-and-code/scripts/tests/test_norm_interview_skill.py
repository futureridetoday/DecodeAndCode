#!/usr/bin/env python3
"""Teste declarado da unidade 0027-02 — o setup conduz a entrevista da norma.

Critérios 1 a 4 e 7: a ordem dos comandos no `SKILL.md` do `setup`, o procedimento `entrevista`, os
comandos citados, os lints e as seções do codex. A conversa em si (critérios 5 e 6) se confere com o
usuário, num projeto descartável.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import dc
import lib
import lint_codex
import lint_skill
import normas
import setup

_SKILLS = lib.repo_root() / ".claude" / "skills"
_SETUP = _SKILLS / "setup" / "SKILL.md"
_PROCEDIMENTO = _SKILLS / "decode-and-code" / "procedures" / "norm-interview.md"

# Os comandos que gravam norma ou foundation, na ordem da `R-07`.
_GRAVAM = ("criar-principio", "foundation-padrao", "foundation-recurso", "criar-guideline", "adicionar-guardrail")
# Prefixos que só os subcomandos do `dc.py` têm: o que o procedimento cita com esses prefixos tem de existir.
_PREFIXOS = ("interview-", "setup-", "criar-", "foundation-", "adicionar-", "huddle-")


def _corpo_do_setup() -> str:
    texto = _SETUP.read_text(encoding="utf-8")
    return re.sub(r"\A---\n.*?\n---\n", "", texto, count=1, flags=re.S)


def _primeira_chamada(corpo: str, comando: str) -> int:
    """Posição da primeira vez que o corpo manda rodar o comando, ou -1."""
    achado = re.search(rf'dc\.py" {re.escape(comando)}\b', corpo)
    return achado.start() if achado else -1


def _subcomandos() -> set[str]:
    acao = next(a for a in dc._parser()._actions if getattr(a, "choices", None))
    return set(acao.choices)


class TestOrdemDoSetup(unittest.TestCase):
    def test_a_revisao_roda_interview_review(self):
        self.assertGreaterEqual(_primeira_chamada(_corpo_do_setup(), "interview-review"), 0)

    def test_nenhum_comando_de_gravacao_antes_da_revisao(self):
        corpo = _corpo_do_setup()
        revisao = _primeira_chamada(corpo, "interview-review")
        for comando in _GRAVAM:
            with self.subTest(comando=comando):
                posicao = _primeira_chamada(corpo, comando)
                self.assertGreater(posicao, revisao, f"{comando} aparece antes de interview-review")

    def test_a_gravacao_segue_principios_foundation_guidelines_guardrails(self):
        corpo = _corpo_do_setup()
        posicoes = [_primeira_chamada(corpo, c) for c in _GRAVAM]
        self.assertNotIn(-1, posicoes)
        self.assertEqual(posicoes, sorted(posicoes))

    def test_a_skill_percorre_a_entrevista(self):
        corpo = _corpo_do_setup()
        for comando in ("interview-next", "interview-answer"):
            with self.subTest(comando=comando):
                self.assertGreaterEqual(_primeira_chamada(corpo, comando), 0)
        self.assertIn("--only-goal", corpo)
        self.assertLess(_primeira_chamada(corpo, "interview-next"), _primeira_chamada(corpo, "interview-review"))


class TestProcedimentoEntrevista(unittest.TestCase):
    def test_explicar_entrevista_imprime_o_procedimento(self):
        r = subprocess.run(
            [sys.executable, str(Path(dc.__file__)), "explicar", "entrevista"],
            capture_output=True, text=True, cwd=tempfile.gettempdir(),
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("### procedures/norm-interview.md", r.stdout)
        corpo = re.sub(r"\A---\n.*?\n---\n", "", _PROCEDIMENTO.read_text(encoding="utf-8"), count=1, flags=re.S)
        self.assertIn(corpo.strip().splitlines()[0], r.stdout)

    def test_o_procedimento_traz_o_que_a_unidade_pede(self):
        texto = _PROCEDIMENTO.read_text(encoding="utf-8")
        for titulo in ("## As duas rotas", "## A forma da pergunta", "## As três regras da troca", "## O ciclo"):
            with self.subTest(titulo=titulo):
                self.assertIn(titulo, texto)
        self.assertIn("**Responder perguntas**", texto)
        self.assertIn("**Escrever eu mesma**", texto)

    def test_o_procedimento_cita_so_comandos_que_existem(self):
        validos = _subcomandos()
        citados = set(re.findall(r"`([a-z]+(?:-[a-z]+)+)`", _PROCEDIMENTO.read_text(encoding="utf-8")))
        citados = {c for c in citados if c.startswith(_PREFIXOS)}
        self.assertTrue(citados, "o procedimento não cita comando algum")
        self.assertLessEqual(citados, validos, sorted(citados - validos))

    def test_o_setup_cita_so_comandos_que_existem(self):
        validos = _subcomandos()
        corpo = _SETUP.read_text(encoding="utf-8")
        citados = set(re.findall(r'dc\.py" ([a-z][\w-]*)', corpo))
        self.assertLessEqual(citados, validos, sorted(citados - validos))
        for lista in re.findall(r"Subcomandos: (.*?)\.\n", corpo, flags=re.S):
            nomes = set(re.findall(r"`([a-z][\w-]*)`", lista))
            self.assertLessEqual(nomes, validos, sorted(nomes - validos))
            self.assertLessEqual({"interview-next", "interview-answer", "interview-review"}, nomes)

    def test_no_teste_de_equipe_competente_a_pessoa_escolhe(self):
        for arquivo in (_SETUP, _PROCEDIMENTO):
            with self.subTest(arquivo=arquivo.name):
                texto = " ".join(arquivo.read_text(encoding="utf-8").split())
                self.assertIn("**Manter como princípio**", texto)
                self.assertIn("**Levar a guideline**", texto)
                self.assertNotIn("não passa vira guideline", texto)
                self.assertNotIn("não passa, vira guideline", texto)

    def test_o_outro_em_qualidades_grava_o_que_a_pessoa_escreveu(self):
        """`L-10`: a `lista` só reconhece qualidade do catálogo; o resto vai como a pessoa escreveu."""
        texto = " ".join(_PROCEDIMENTO.read_text(encoding="utf-8").split())
        self.assertNotIn("`lista` enquadra o Outro", texto)
        self.assertIn("`outro: <texto>`, como a pessoa escreveu", texto)
        self.assertIn("nunca a encaixa à força", texto)

    def test_o_procedimento_diz_as_origens_da_resposta(self):
        texto = _PROCEDIMENTO.read_text(encoding="utf-8")
        trecho = texto[texto.index("## A forma da pergunta"):texto.index("## As três regras da troca")]
        for origem in setup.ORIGENS_RESPOSTA:
            with self.subTest(origem=origem):
                self.assertIn(f"`{origem}`", trecho)

    def test_revisao_e_huddle_vao_no_texto_da_pergunta(self):
        corpo = " ".join(_corpo_do_setup().split())
        for etapa, seguinte in (("**2 — Huddle.**", "**3 — Rota.**"), ("**7 — Revisão.**", "**8 — Gravação,**")):
            with self.subTest(etapa=etapa):
                self.assertIn("no texto da pergunta", corpo[corpo.index(etapa):corpo.index(seguinte)])


class TestLintsEOCodex(unittest.TestCase):
    def test_lint_da_skill_setup(self):
        self.assertEqual(lint_skill.lint(_SETUP), [])

    def test_lints_do_codex_passam(self):
        codex = [lint_codex.CODEX_DIR]
        self.assertEqual(lint_codex.lint_estrutura(codex), [])
        skills = lint_codex.SKILLS_DIR
        nomes = lint_codex.nomes_de_mecanismo(skills)
        self.assertEqual(lint_codex.lint_dependencia(codex, nomes, set()), [])

    def test_lint_de_repeticao_cobre_skills_e_procedimento(self):
        alvos = lint_codex.alvos_padrao(lint_codex.SKILLS_DIR, None) + [_PROCEDIMENTO]
        self.assertEqual(lint_codex.lint_repeticao([lint_codex.CODEX_DIR], alvos), [])

    def test_o_codex_admite_pacote_e_principios_das_trocas(self):
        _, setup = normas.secao_do_codex("Setup")
        _, principio = normas.secao_do_codex("Princípio")
        self.assertIn("pacote", setup)
        self.assertIn("trocas", setup)
        self.assertIn("trocas", principio)

    def test_a_secao_entrevista_existe(self):
        _, trecho = normas.secao_do_codex("Entrevista")
        self.assertTrue(trecho.startswith("## Entrevista\n"))


if __name__ == "__main__":
    unittest.main()
