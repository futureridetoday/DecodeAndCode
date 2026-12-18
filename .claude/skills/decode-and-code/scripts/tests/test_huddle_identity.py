#!/usr/bin/env python3
"""Testes da identidade do huddle pelo login do GitHub — unidade 0031-01, critérios 1 a 10.

O login vive em `git config --global decode-and-code.github-login` (`D-01`). Todo caso isola a
configuração global num arquivo `tempfile` (`GIT_CONFIG_GLOBAL`) e desliga a de sistema
(`GIT_CONFIG_NOSYSTEM=1`): o `~/.gitconfig` real nunca é lido nem escrito. O `gh` real nunca roda:
o `PATH` do `dc.py` tem só um diretório com o `git` verdadeiro e, quando o caso pede, um `gh` falso.

O `dc.py` roda empacotado, como em `test_dc.py`: a fonte resolve a raiz pelo `__file__` e cairia
neste repositório, não no projeto descartável.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import empacotar
import huddle
import lib
import regioes
import setup
import verificacao

CHAVE = "decode-and-code.github-login"
HOOKS = lib.repo_root() / ".claude" / "hooks"

_tmp_pacote: tempfile.TemporaryDirectory | None = None
_DC: Path | None = None


def setUpModule() -> None:
    global _tmp_pacote, _DC
    _tmp_pacote = tempfile.TemporaryDirectory()
    pacote = Path(_tmp_pacote.name).resolve() / "pkg"
    empacotar.construir(pacote)
    _DC = pacote / "skills" / "decode-and-code" / "scripts" / "dc.py"


def tearDownModule() -> None:
    _tmp_pacote.cleanup()


# Os `gh` falsos. O que responde confere o comando montado: só `gh api user --jq .login` devolve o login.
_GH_OK = '#!/bin/sh\n[ "$*" = "api user --jq .login" ] || exit 9\necho BortoliRafael\n'
_GH_SEM_LOGIN = '#!/bin/sh\necho "You are not logged into any GitHub hosts." >&2\nexit 4\n'
_GH_ERRO = "#!/bin/sh\necho 'HTTP 500' >&2\nexit 1\n"
_GH_LENTO = "#!/bin/sh\nexec sleep 60\n"
_GH_PROIBIDO = '#!/bin/sh\ntouch "$(dirname "$0")/gh-chamado"\nexit 1\n'


class _Base(unittest.TestCase):
    """Projeto git descartável, configuração global isolada e `PATH` sem o `gh` real."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        raiz = Path(self._tmp.name).resolve()
        self.projeto = raiz / "projeto"
        self.projeto.mkdir()
        self.bin = raiz / "bin"
        self.bin.mkdir()
        (self.bin / "git").symlink_to(shutil.which("git"))
        self.global_ = raiz / "gitconfig"
        self.global_.write_text("", encoding="utf-8")
        self.ambiente = {
            k: v for k, v in os.environ.items() if k != verificacao.SENTINELA_REENTRANCIA
        }
        self.ambiente.update({
            "GIT_CONFIG_GLOBAL": str(self.global_), "GIT_CONFIG_NOSYSTEM": "1",
            "PATH": str(self.bin), "PYTHONIOENCODING": "utf-8",
        })
        isolado = mock.patch.dict(os.environ, {
            "GIT_CONFIG_GLOBAL": str(self.global_), "GIT_CONFIG_NOSYSTEM": "1",
        })
        isolado.start()
        self.addCleanup(isolado.stop)
        r = self.dc("bootstrap")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for args in (["init", "-q"], ["config", "user.name", "Ana Lima"], ["config", "user.email", "a@a"]):
            subprocess.run(["git", *args], cwd=self.projeto, check=True)
        self.huddles = self.projeto / lib.config()["plan_root"] / "system" / "huddle"

    def dc(self, *args: str, entrada: str | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(_DC), *args], cwd=self.projeto, input=entrada,
            capture_output=True, text=True, encoding="utf-8", env=self.ambiente, timeout=60,
        )

    def gh(self, corpo: str) -> None:
        falso = self.bin / "gh"
        falso.write_text(corpo, encoding="utf-8")
        falso.chmod(0o755)

    def gravar_login(self, login: str) -> None:
        subprocess.run(["git", "config", "--global", CHAVE, login], check=True)

    def login_gravado(self) -> str:
        return subprocess.run(
            ["git", "config", "--global", "--get", CHAVE], capture_output=True, text=True
        ).stdout.strip()

    def arquivo(self, login: str) -> Path:
        return self.huddles / f"{login}.md"


# 1 ---------------------------------------------------------------------------------------------


class TestDescoberta(_Base):
    def test_propoe_o_login_do_gh_sem_gravar(self):
        self.gh(_GH_OK)
        r = self.dc("huddle-identidade")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("bortolirafael", r.stdout.lower())
        self.assertEqual(self.login_gravado(), "")

    def test_sem_achar_pede_o_login_e_nao_grava(self):
        casos = {"ausente": None, "sem login": _GH_SEM_LOGIN, "erro": _GH_ERRO, "timeout": _GH_LENTO}
        for nome, corpo in casos.items():
            with self.subTest(caso=nome):
                (self.bin / "gh").unlink(missing_ok=True)
                if corpo is not None:
                    self.gh(corpo)
                r = self.dc("huddle-identidade")
                self.assertNotIn("Traceback", r.stderr)
                self.assertIn("não achei", r.stdout)
                self.assertIn("--confirmar", r.stdout)
                self.assertEqual(self.login_gravado(), "")


# 2 ---------------------------------------------------------------------------------------------


class TestConfirmacao(_Base):
    def test_grava_em_minusculas_e_imprime(self):
        r = self.dc("huddle-identidade", "--confirmar", "BortoliRafael")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("bortolirafael", r.stdout)
        self.assertEqual(self.login_gravado(), "bortolirafael")
        self.assertIn("bortolirafael", self.global_.read_text(encoding="utf-8"))

    def test_fora_do_formato_do_github_recusa_sem_gravar(self):
        for login in ("-ana", "ana-", "a--na", "ana lima", "a" * 40):
            with self.subTest(login=login):
                r = self.dc("huddle-identidade", f"--confirmar={login}")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertEqual(self.login_gravado(), "")

    def test_trinta_e_nove_caracteres_e_hifen_no_meio_passam(self):
        for login in ("a" * 39, "ana-lima"):
            with self.subTest(login=login):
                self.assertEqual(self.dc("huddle-identidade", "--confirmar", login).returncode, 0)
                self.assertEqual(self.login_gravado(), login)


# 3 ---------------------------------------------------------------------------------------------


class TestLoginConfirmado(_Base):
    def test_imprime_sem_chamar_o_gh(self):
        self.gh(_GH_PROIBIDO)
        self.gravar_login("ana")
        r = self.dc("huddle-identidade")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ana", r.stdout)
        self.assertFalse((self.bin / "gh-chamado").exists(), "o gh foi chamado com o login confirmado")


# 4 ---------------------------------------------------------------------------------------------


class TestArquivoPeloLogin(_Base):
    def test_usuario_e_o_login_da_chave(self):
        self.gravar_login("ana")
        self.assertEqual(huddle.usuario(self.projeto), "ana")

    def test_usuario_sem_a_chave_recusa_citando_a_skill(self):
        with self.assertRaises(ValueError) as ctx:
            huddle.usuario(self.projeto)
        self.assertIn("/decode-and-code:huddle", str(ctx.exception))

    def test_comandos_usam_o_arquivo_do_login(self):
        self.gravar_login("ana")
        self.assertEqual(self.dc("huddle-iniciar").returncode, 0)
        self.assertTrue(self.arquivo("ana").is_file())
        self.assertFalse(self.arquivo("ana-lima").exists())
        r = self.dc("huddle-abrir", "pergunta", "--destino", "memória", entrada="Qual o teto?")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "H-01"), r.stderr)
        self.assertIn("Qual o teto?", self.arquivo("ana").read_text(encoding="utf-8"))
        self.assertIn("H-01", self.dc("huddle-pauta").stdout)
        self.assertEqual(self.dc("huddle-lint").returncode, 0)
        self.assertEqual(self.dc("huddle-fechar", "H-01", "descartada").returncode, 0)
        self.assertEqual(self.dc("huddle-concluir", "--data", "2026-12-01").returncode, 0)
        self.assertEqual(regioes.ler_campo(self.arquivo("ana"), "last_huddle"), "2026-12-01")

    def test_sem_a_chave_todos_saem_com_1_e_citam_a_skill(self):
        comandos = (
            ("huddle-iniciar",), ("huddle-abrir", "pergunta", "--destino", "memória"), ("huddle-fechar", "H-01", "x"),
            ("huddle-concluir",), ("huddle-pauta",), ("huddle-lint",), ("log-resolver", "E-01", "H-01"),
        )
        for comando in comandos:
            with self.subTest(comando=comando[0]):
                r = self.dc(*comando, entrada="texto")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("/decode-and-code:huddle", r.stdout + r.stderr)
        self.assertFalse(self.huddles.exists() and any(self.huddles.iterdir()))


# 5 ---------------------------------------------------------------------------------------------


class TestFechoSemLogin(_Base):
    def test_zero_passa_sem_a_chave(self):
        r = self.dc("huddle-lint-relatorio", entrada="Relatório.\n\nentradas novas no huddle: 0\n")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"), r.stderr)

    def test_n_positivo_sem_a_chave_sai_com_1(self):
        r = self.dc("huddle-lint-relatorio", entrada="Relatório.\n\nentradas novas no huddle: 1 (H-01)\n")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)


# 6 ---------------------------------------------------------------------------------------------


class TestDonoDoArquivo(_Base):
    def setUp(self):
        super().setUp()
        self.gravar_login("beto")
        self.do_beto = self.arquivo("beto")
        huddle.iniciar(self.do_beto, projeto=self.projeto, usuario="beto")
        huddle.abrir(self.do_beto, "pergunta", "do beto", "beto")
        self.gravar_login("ana")

    def test_iniciar_nasce_com_o_owner_do_login(self):
        self.dc("huddle-iniciar")
        self.assertEqual(regioes.ler_campo(self.arquivo("ana"), "owner"), "ana")

    def test_abrir_fechar_concluir_recusam_o_arquivo_de_outro_owner(self):
        antes = self.do_beto.read_text(encoding="utf-8")
        for nome, chamada in (
            ("abrir", lambda: huddle.abrir(self.do_beto, "pergunta", "x", "ana")),
            ("fechar", lambda: huddle.fechar(self.do_beto, "H-01", "descartada")),
            ("concluir", lambda: huddle.concluir(self.do_beto, "2026-12-01")),
        ):
            with self.subTest(funcao=nome):
                with self.assertRaises(ValueError):
                    chamada()
                self.assertEqual(self.do_beto.read_text(encoding="utf-8"), antes)

    def test_abrir_nao_cria_arquivo_de_outra_pessoa(self):
        outro = self.arquivo("carla")
        with self.assertRaises(ValueError):
            huddle.abrir(outro, "pergunta", "x", "ana")
        self.assertFalse(outro.exists())

    def test_owner_renomeado_a_mao_tambem_e_recusado(self):
        do_ana = self.arquivo("ana")
        huddle.iniciar(do_ana, projeto=self.projeto, usuario="beto")
        with self.assertRaises(ValueError):
            huddle.abrir(do_ana, "pergunta", "x", "ana")


# 7 ---------------------------------------------------------------------------------------------


class TestHookDeEscrita(_Base):
    def rodar(self, payload: dict) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(HOOKS / "pre_tool_use.py")], input=json.dumps(payload),
            capture_output=True, text=True, timeout=10,
            env={**os.environ, "CLAUDE_PROJECT_DIR": str(self.projeto)},
        )

    def caminho_do_huddle(self) -> str:
        return str(self.huddles / "ana.md")

    def assertNega(self, r: subprocess.CompletedProcess) -> None:
        self.assertEqual(r.returncode, 0, r.stderr)
        especifico = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(especifico["permissionDecision"], "deny")
        self.assertIn("huddle-so-pelo-dc", especifico["permissionDecisionReason"])

    def test_nega_edit_write_multiedit_no_huddle_com_e_sem_guardrails(self):
        guardrails = self.projeto / ".claude" / "guardrails.json"
        for com_regras in (False, True):
            if com_regras:
                guardrails.write_text(json.dumps({"regras": []}), encoding="utf-8")
            for ferramenta in ("Edit", "Write", "MultiEdit"):
                with self.subTest(ferramenta=ferramenta, guardrails=com_regras):
                    self.assertNega(self.rodar({
                        "tool_name": ferramenta,
                        "tool_input": {"file_path": self.caminho_do_huddle(), "content": "x"},
                    }))

    def test_caminho_relativo_ao_projeto_tambem_e_negado(self):
        relativo = os.path.relpath(self.caminho_do_huddle(), self.projeto)
        self.assertNega(self.rodar({"tool_name": "Edit", "tool_input": {"file_path": relativo}}))

    def test_outro_caminho_e_read_passam_sem_saida(self):
        for payload in (
            {"tool_name": "Edit", "tool_input": {"file_path": str(self.projeto / "README.md")}},
            {"tool_name": "Write", "tool_input": {"file_path": str(self.huddles.parent / "setup.md")}},
            {"tool_name": "Read", "tool_input": {"file_path": self.caminho_do_huddle()}},
        ):
            with self.subTest(payload=payload):
                r = self.rodar(payload)
                self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def test_bloqueio_vai_para_o_log(self):
        self.rodar({"tool_name": "Write", "tool_input": {"file_path": self.caminho_do_huddle()}})
        log = self.projeto / ".claude" / "log" / "eventos.jsonl"
        eventos = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
        self.assertIn(
            {"classe": "bloqueio", "regra": "huddle-so-pelo-dc", "tool_name": "Write"},
            [{k: v for k, v in e.items() if k != "data"} for e in eventos],
        )


# 8 ---------------------------------------------------------------------------------------------


def _session_start():
    spec = importlib.util.spec_from_file_location("session_start_hook", HOOKS / "session_start.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class TestAvisoDeAbertura(_Base):
    def setUp(self):
        super().setUp()
        self.hook = _session_start()
        self.setup_md = setup.iniciar(self.projeto)
        setup.concluir(self.setup_md, date.today().isoformat())
        # Huddle atrasado do nome antigo: sem a chave, ele não pode decidir o aviso.
        antigo = self.arquivo("ana-lima")
        huddle.iniciar(antigo, projeto=self.projeto, usuario="ana-lima")
        texto = antigo.read_text(encoding="utf-8").replace(
            "## Abertas\n", "## Abertas\n\n### H-01 · `pergunta` · 2020-01-01 · ana-lima\n\nx\n"
        )
        antigo.write_text(texto, encoding="utf-8")
        regioes.escrever_campos(antigo, {"last_huddle": (date.today() - timedelta(days=30)).isoformat()})

    def test_sem_a_chave_avisa_de_confirmar_o_login(self):
        saida = self.hook.aviso(self.projeto, date.today())
        self.assertIn("/decode-and-code:huddle", saida["systemMessage"])
        self.assertIn("login", saida["systemMessage"])
        self.assertNotIn("Huddle:", saida["systemMessage"])
        self.assertIn("login", saida["hookSpecificOutput"]["additionalContext"])

    def test_setup_pendente_so_avisa_o_setup(self):
        regioes.escrever_campos(self.setup_md, {"completed_at": ""})
        saida = self.hook.aviso(self.projeto, date.today())
        self.assertIn("/decode-and-code:setup", saida["systemMessage"])
        self.assertNotIn("login", saida["systemMessage"])

    def test_com_a_chave_nao_ha_aviso_de_login(self):
        self.gravar_login("ana")
        saida = self.hook.aviso(self.projeto, date.today())
        self.assertTrue(saida is None or "login" not in saida["systemMessage"])


# 9 ---------------------------------------------------------------------------------------------


class TestAutorDasDecisoes(_Base):
    def rethink(self) -> subprocess.CompletedProcess:
        return self.dc("rethink-start", entrada=json.dumps({"mudanca": "Marca laranja."}))

    def test_rethink_grava_o_user_name_com_e_sem_a_chave(self):
        for login in (None, "ana"):
            with self.subTest(login=login):
                if login:
                    self.gravar_login(login)
                r = self.rethink()
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                texto = (self.huddles.parent / "rethink.md").read_text(encoding="utf-8")
                self.assertIn("Ana Lima", texto)

    def test_archive_grava_o_user_name_com_a_chave(self):
        self.gravar_login("ana")
        (self.projeto / "src").mkdir()
        (self.projeto / "src" / "a.ts").write_text("x", encoding="utf-8")
        dados = {"nome": "paleta", "descricao": "Vale no src.", "paths": ["src/**/*"], "corpo": "# P\n\nAzul."}
        self.assertEqual(self.dc("criar-guideline", entrada=json.dumps(dados)).returncode, 0)
        r = self.dc("archive", "guideline", "paleta", entrada="Rumo novo.\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        arquivado = self.projeto / ".claude" / "archive" / "rules" / "paleta.md"
        self.assertIn('archived_by: "Ana Lima"', arquivado.read_text(encoding="utf-8"))

    def test_sem_user_name_a_mesma_recusa_mesmo_com_a_chave(self):
        self.gravar_login("ana")
        subprocess.run(["git", "config", "--unset", "user.name"], cwd=self.projeto, check=True)
        r = self.rethink()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("git config user.name", r.stdout)


# 10 --------------------------------------------------------------------------------------------


class TestMigrar(_Base):
    def setUp(self):
        super().setUp()
        self.antigo = self.arquivo("ana-lima")
        huddle.iniciar(self.antigo, projeto=self.projeto, usuario="ana-lima")
        texto = self.antigo.read_text(encoding="utf-8").replace(
            "## Abertas\n", "## Abertas\n\n### H-01 · `pergunta` · 2026-01-01 · ana-lima\n\nfica\n"
        )
        self.antigo.write_text(texto, encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=self.projeto, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "huddle pelo nome"], cwd=self.projeto, check=True)

    def test_move_o_arquivo_do_nome_para_o_login_por_git_mv(self):
        self.gravar_login("ana")
        r = self.dc("huddle-migrar")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        destino = self.arquivo("ana")
        self.assertFalse(self.antigo.exists())
        self.assertEqual(regioes.ler_campo(destino, "owner"), "ana")
        self.assertIn("fica", destino.read_text(encoding="utf-8"))
        status = subprocess.run(
            ["git", "status", "--porcelain"], cwd=self.projeto, capture_output=True, text=True
        ).stdout
        self.assertTrue(status.startswith("R"), status)
        self.assertEqual(huddle.lint_arquivo(destino), [])

    def test_arquivo_unico_de_projeto_continua_migrando(self):
        subprocess.run(["git", "rm", "-q", str(self.antigo)], cwd=self.projeto, check=True)
        unico = self.huddles.parent / "huddle.md"
        huddle.iniciar(unico, projeto=self.projeto)
        subprocess.run(["git", "add", "-A"], cwd=self.projeto, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "huddle único"], cwd=self.projeto, check=True)
        self.gravar_login("ana")
        r = self.dc("huddle-migrar")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(unico.exists())
        self.assertEqual(regioes.ler_campo(self.arquivo("ana"), "owner"), "ana")

    def test_destino_existente_sai_com_1(self):
        self.gravar_login("ana")
        huddle.iniciar(self.arquivo("ana"), projeto=self.projeto, usuario="ana")
        r = self.dc("huddle-migrar")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("já existe", r.stdout)
        self.assertTrue(self.antigo.exists())
        with self.assertRaises(FileExistsError):
            huddle.migrar(self.projeto, "ana")

    def test_sem_arquivo_antigo_nada_a_migrar(self):
        subprocess.run(["git", "config", "user.name", "Outra Pessoa"], cwd=self.projeto, check=True)
        self.gravar_login("ana")
        r = self.dc("huddle-migrar")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "nada a migrar"), r.stderr)

    def test_sem_a_chave_sai_com_1(self):
        r = self.dc("huddle-migrar")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(self.antigo.exists())


# 14 — L-01 --------------------------------------------------------------------------------------


class TestHookDeBash(_Base):
    """A regra `huddle-so-pelo-dc` também nega o `Bash` que altera o huddle sem o `dc.py`."""

    def rodar(self, comando: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(HOOKS / "pre_tool_use.py")],
            input=json.dumps({"tool_name": "Bash", "tool_input": {"command": comando}}),
            capture_output=True, text=True, timeout=10,
            env={**os.environ, "CLAUDE_PROJECT_DIR": str(self.projeto)},
        )

    def test_nega_o_que_altera_o_huddle(self):
        h = "docs/plan/system/huddle"
        for comando in (
            f"git mv {h}/a.md {h}/b.md",
            f"echo x >> {h}/a.md",
            f"sed -i '' s/a/b/ {h}/a.md",
            f"mv {h}/a.md /tmp/a.md",
            f"rm {h}/a.md",
            f"git rm -q {h}/a.md",
            f"cp /tmp/a.md {h}/a.md",
            f"echo x | tee {h}/a.md",
            f"truncate -s 0 {h}/a.md",
            f"echo x > {h}/a.md",
            f"cd {self.projeto} && git mv {self.projeto}/{h}/a.md {self.projeto}/{h}/b.md",
        ):
            with self.subTest(comando=comando):
                r = self.rodar(comando)
                self.assertEqual(r.returncode, 0, r.stderr)
                especifico = json.loads(r.stdout or "{}").get("hookSpecificOutput", {})
                self.assertEqual(especifico.get("permissionDecision"), "deny", r.stdout)
                self.assertIn("huddle-so-pelo-dc", especifico["permissionDecisionReason"])

    def test_leitura_outro_caminho_e_o_dc_passam(self):
        h = "docs/plan/system/huddle"
        for comando in (
            f"cat {h}/a.md",
            f"grep -n H-01 {h}/a.md",
            f"git log -- {h}/",
            f"git diff {h}/a.md",
            f"git show HEAD:{h}/a.md",
            "ls docs/plan",
            "echo x > /tmp/fora.md",
            f"cp {h}/a.md /tmp/copia.md",
            'python3 "/x/skills/huddle/dc.py" huddle-abrir pergunta <<< "texto"',
            f"python3 /x/dc.py huddle-fechar H-01 descartada && git add {h}/a.md",
        ):
            with self.subTest(comando=comando):
                r = self.rodar(comando)
                self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def test_bloqueio_de_bash_vai_para_o_log(self):
        self.rodar("rm docs/plan/system/huddle/a.md")
        log = self.projeto / ".claude" / "log" / "eventos.jsonl"
        eventos = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
        self.assertIn(
            {"classe": "bloqueio", "regra": "huddle-so-pelo-dc", "tool_name": "Bash"},
            [{k: v for k, v in e.items() if k != "data"} for e in eventos],
        )


# 15 — L-02 --------------------------------------------------------------------------------------


class TestHuddleAntigoEmAndamento(_Base):
    """Login confirmado, o arquivo do `user.name` em kebab-case presente e o `<login>.md` ausente."""

    def setUp(self):
        super().setUp()
        self.antigo = self.arquivo("ana-lima")
        huddle.iniciar(self.antigo, projeto=self.projeto, usuario="ana-lima")
        self.antigo.write_text(self.antigo.read_text(encoding="utf-8").replace(
            "## Abertas\n", "## Abertas\n\n### H-01 · `pergunta` · 2026-01-01 · ana-lima\n\nantiga\n"
        ), encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=self.projeto, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "huddle pelo nome"], cwd=self.projeto, check=True)
        self.gravar_login("ana")
        self.conteudo = self.antigo.read_text(encoding="utf-8")

    def test_abrir_fechar_concluir_recusam_e_mandam_migrar(self):
        for comando in (("huddle-abrir", "pergunta", "--destino", "memória"), ("huddle-fechar", "H-01", "descartada"), ("huddle-concluir",)):
            with self.subTest(comando=comando[0]):
                r = self.dc(*comando, entrada="nova")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("huddle-migrar", r.stdout)
                self.assertFalse(self.arquivo("ana").exists())
                self.assertEqual(self.antigo.read_text(encoding="utf-8"), self.conteudo)

    def test_aviso_de_abertura_de_huddle_a_migrar(self):
        setup.concluir(setup.iniciar(self.projeto), date.today().isoformat())
        saida = _session_start().aviso(self.projeto, date.today())
        self.assertIn("/decode-and-code:huddle", saida["systemMessage"])
        self.assertIn("migr", saida["systemMessage"])
        self.assertIn("huddle-migrar", saida["hookSpecificOutput"]["additionalContext"])

    def test_depois_de_migrar_os_tres_gravam_no_login(self):
        self.assertEqual(self.dc("huddle-migrar").returncode, 0)
        destino = self.arquivo("ana")
        self.assertEqual(self.dc("huddle-abrir", "pergunta", "--destino", "memória", entrada="nova").stdout.strip(), "H-02")
        self.assertEqual(self.dc("huddle-fechar", "H-01", "descartada").returncode, 0)
        self.assertEqual(self.dc("huddle-concluir", "--data", "2026-12-17").returncode, 0)
        texto = destino.read_text(encoding="utf-8")
        self.assertIn("nova", texto)
        self.assertIn("| H-01 |", texto)
        self.assertEqual(regioes.ler_campo(destino, "last_huddle"), "2026-12-17")
        self.assertFalse(self.antigo.exists())


if __name__ == "__main__":
    unittest.main()
