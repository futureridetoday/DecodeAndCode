#!/usr/bin/env python3
"""Testes do destino da entrada do huddle — unidade 0032-01, critérios 2 e 4 a 8.

O `dc.py` roda empacotado, como em `test_huddle_identity.py`: a fonte resolve a raiz pelo
`__file__` e cairia neste repositório, não no projeto descartável. A configuração global do git é
isolada num arquivo `tempfile` (`GIT_CONFIG_GLOBAL`) e a de sistema é desligada.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import empacotar
import huddle
import lib
import migracao
import verificacao

CHAVE = "decode-and-code.github-login"

_tmp_pacote: tempfile.TemporaryDirectory | None = None
_DC: Path | None = None

# O parágrafo do esqueleto como estava antes desta unidade (`D-03`): um huddle criado com ele não
# pode ser reescrito pela migração.
_PARAGRAFO_DE_ANTES = (
    "**Nada aqui é regra.** Entrada aberta é coisa que espera decisão. Quando resolve, **sai** — para uma\n"
    "decisão de plano, para o rethink ou um plano `rule`, que gravam princípio, guideline e guardrail, para\n"
    "o feedback ao método, ou para o descarte com motivo — e deixa uma linha em `## Fechadas` com a data e\n"
    "o destino.\n"
)
_REMISSAO_DE_ANTES = (
    "O que o huddle é e quando se registra: o codex, seção *Huddle* (`dc.py codex Huddle`).\n"
)


def setUpModule() -> None:
    global _tmp_pacote, _DC
    _tmp_pacote = tempfile.TemporaryDirectory()
    pacote = Path(_tmp_pacote.name).resolve() / "pkg"
    empacotar.construir(pacote)
    _DC = pacote / "skills" / "decode-and-code" / "scripts" / "dc.py"


def tearDownModule() -> None:
    _tmp_pacote.cleanup()


class _Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        raiz = Path(self._tmp.name).resolve()
        self.projeto = raiz / "projeto"
        self.projeto.mkdir()
        bin_ = raiz / "bin"
        bin_.mkdir()
        (bin_ / "git").symlink_to(shutil.which("git"))
        self.global_ = raiz / "gitconfig"
        self.global_.write_text("", encoding="utf-8")
        self.ambiente = {k: v for k, v in os.environ.items() if k != verificacao.SENTINELA_REENTRANCIA}
        self.ambiente.update({
            "GIT_CONFIG_GLOBAL": str(self.global_), "GIT_CONFIG_NOSYSTEM": "1",
            "PATH": str(bin_), "PYTHONIOENCODING": "utf-8",
        })
        isolado = mock.patch.dict(os.environ, {
            "GIT_CONFIG_GLOBAL": str(self.global_), "GIT_CONFIG_NOSYSTEM": "1",
        })
        isolado.start()
        self.addCleanup(isolado.stop)
        self.assertEqual(self.dc("bootstrap").returncode, 0)
        for args in (["init", "-q"], ["config", "user.name", "Ana Lima"], ["config", "user.email", "a@a"]):
            subprocess.run(["git", *args], cwd=self.projeto, check=True)
        subprocess.run(["git", "config", "--global", CHAVE, "ana"], check=True)
        self.arquivo = self.projeto / lib.config()["plan_root"] / "system" / "huddle" / "ana.md"

    def dc(self, *args: str, entrada: str | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(_DC), *args], cwd=self.projeto, input=entrada,
            capture_output=True, text=True, encoding="utf-8", env=self.ambiente, timeout=60,
        )


class TestFecho(_Base):
    def test_fecho_imprime_a_triagem_e_nao_os_gatilhos_antigos(self):  # critério 2
        saida = self.dc("huddle-fecho").stdout
        for passo in range(1, 7):
            with self.subTest(passo=passo):
                self.assertRegex(saida, rf"(?m)^\s*(?:{passo}\.|\|\s*{passo}\s*\|)")
        self.assertNotIn("decidiu sozinho", saida)


class TestAbrirSemDestino(_Base):
    def test_sem_destino_ou_fora_do_vocabulario_sai_com_1_e_nao_grava(self):  # critério 4
        self.assertEqual(self.dc("huddle-iniciar").returncode, 0)
        antes = self.arquivo.read_bytes()
        for args in (("pergunta",), ("pergunta", "--destino", "xyz"), ("pergunta", "--destino", "")):
            with self.subTest(args=args):
                r = self.dc("huddle-abrir", *args, entrada="Qual o teto?")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                for valor in huddle.DESTINOS:
                    self.assertIn(valor, r.stdout)
                self.assertEqual(self.arquivo.read_bytes(), antes)

    def test_sem_destino_nao_cria_o_arquivo(self):  # critério 4
        r = self.dc("huddle-abrir", "pergunta", entrada="Qual o teto?")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertFalse(self.arquivo.exists())


class TestAbrirComDestino(_Base):
    def test_o_corpo_termina_no_destino(self):  # critério 5
        r = self.dc("huddle-abrir", "pergunta", "--destino", "guideline", entrada="Qual o teto?")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "H-01"), r.stdout + r.stderr)
        corpo = huddle.entrada(self.arquivo, "H-01")["texto"]
        self.assertEqual(corpo.splitlines()[-1], "Destino: guideline")
        self.assertEqual(corpo.splitlines()[0], "Qual o teto?")

    def test_ordem_texto_destino_evidencia(self):  # critério 5
        r = self.dc("huddle-abrir", "padrão", "--destino", "memória", "--evidencia", "L-03",
                    entrada="O lint corta a tarefa.")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        linhas = [l for l in huddle.entrada(self.arquivo, "H-01")["texto"].splitlines() if l.strip()]
        self.assertEqual(linhas, ["O lint corta a tarefa.", "Destino: memória", "Evidência: L-03"])

    def test_cada_destino_e_aceito(self):  # critério 5
        self.assertEqual(len(huddle.DESTINOS), 7)
        for valor in huddle.DESTINOS:
            with self.subTest(destino=valor):
                r = self.dc("huddle-abrir", "observação", "--destino", valor, entrada=f"sobre {valor}")
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.dc("huddle-lint").returncode, 0)

    def test_destino_em_nfd_e_aceito_e_gravado_em_nfc(self):  # critério 5, teclado de Mac
        for valor in ("memória", "princípio", "método"):
            nfd = unicodedata.normalize("NFD", valor)
            self.assertNotEqual(nfd, valor)
            with self.subTest(destino=valor):
                r = self.dc("huddle-abrir", "observação", "--destino", nfd, entrada=f"sobre {valor}")
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                h_id = r.stdout.strip()
                corpo = huddle.entrada(self.arquivo, h_id)["texto"]
                self.assertEqual(corpo.splitlines()[-1], f"Destino: {valor}")
        self.assertEqual(self.dc("huddle-lint").returncode, 0)


class TestPauta(_Base):
    def test_pauta_mostra_o_destino_so_de_quem_o_tem(self):  # critério 6
        self.dc("huddle-abrir", "pergunta", "--destino", "foundation", entrada="Com destino")
        huddle.abrir(self.arquivo, "pergunta", "Sem destino", "ana")
        linhas = {l.split(" · ")[0]: l for l in self.dc("huddle-pauta").stdout.splitlines() if l.startswith("- H-")}
        self.assertIn("destino: foundation", linhas["- H-01"])
        self.assertIn("Com destino", linhas["- H-01"])
        self.assertNotIn("destino:", linhas["- H-02"])
        self.assertTrue(linhas["- H-02"].endswith("Sem destino"))


class TestLint(_Base):
    def test_lint_aceita_sem_destino_e_reprova_fora_do_vocabulario(self):  # critério 7
        huddle.abrir(self.arquivo, "pergunta", "Antiga", "ana")
        self.assertEqual(huddle.lint_arquivo(self.arquivo), [])
        self.dc("huddle-abrir", "pergunta", "--destino", "guardrail", entrada="Nova")
        self.assertEqual(huddle.lint_arquivo(self.arquivo), [])
        texto = self.arquivo.read_text(encoding="utf-8").replace("Destino: guardrail", "Destino: xyz")
        self.arquivo.write_text(texto, encoding="utf-8")
        problemas = huddle.lint_arquivo(self.arquivo)
        self.assertEqual(len(problemas), 1, problemas)
        self.assertIn("H-02", problemas[0])
        self.assertIn("guardrail", problemas[0])

    def test_o_huddle_deste_repositorio_continua_passando(self):  # critério 7
        for arquivo in sorted((lib.repo_root() / lib.config()["plan_root"] / "system" / "huddle").glob("*.md")):
            with self.subTest(arquivo=arquivo.name):
                self.assertEqual(huddle.lint_arquivo(arquivo), [])


class TestEsqueleto(_Base):
    def test_o_esqueleto_aponta_os_destinos_e_nao_diz_decisao_de_plano(self):  # critério 8
        alvo = huddle.iniciar(self.arquivo, self.projeto, "ana")
        texto = alvo.read_text(encoding="utf-8")
        self.assertNotIn("uma decisão de plano", texto)
        self.assertIn("destino", texto)
        self.assertIn("seção *Huddle*", texto)

    def test_o_esqueleto_de_antes_nao_e_reescrito_pela_migracao(self):  # critério 8
        alvo = huddle.iniciar(self.arquivo, self.projeto, "ana")
        atual = alvo.read_text(encoding="utf-8")
        inicio = atual.index("**Nada aqui é regra.**")
        fim = atual.index("## Abertas")
        alvo.write_text(atual[:inicio] + _PARAGRAFO_DE_ANTES + "\n" + _REMISSAO_DE_ANTES + "\n" + atual[fim:],
                        encoding="utf-8")
        antes = alvo.read_bytes()
        self.assertEqual(migracao.pendencias(self.projeto).huddles, [])
        self.assertEqual(migracao.aplicar(self.projeto, "huddle"), [])
        self.assertEqual(alvo.read_bytes(), antes)


if __name__ == "__main__":
    unittest.main()
