#!/usr/bin/env python3
"""Teste declarado da unidade 0027-04 — o código responde o que consegue e cada regra se confronta com ele.

Os critérios 1 a 4 rodam o `dc.py` do pacote contra um repositório git real, criado em `tempfile`
com a ferramenta de verdade; o 5 e o 6, sobre `catalog`; o 7, sobre o `SKILL.md` do `setup`.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import catalog
import descoberta
import empacotar
import lib
import rules
import verificacao

_tmp_pacote: tempfile.TemporaryDirectory | None = None
_DC: Path | None = None

# Chave com formato de token do GitHub, que o catálogo não cita em lugar algum: a saída do comando
# traz as propostas das regras, e este valor só poderia aparecer se o script imprimisse o trecho casado.
SEGREDO = "ghp_" + "Z" * 36
_PYTHON_ENGOLE = "try:\n    f()\nexcept Exception:\n    pass\n"
_AUTORES = ("ana@exemplo.test", "beto@exemplo.test")


def setUpModule() -> None:
    global _tmp_pacote, _DC
    _tmp_pacote = tempfile.TemporaryDirectory()
    pacote = Path(_tmp_pacote.name).resolve() / "pkg"
    empacotar.construir(pacote)
    _DC = pacote / "skills" / "decode-and-code" / "scripts" / "dc.py"


def tearDownModule() -> None:
    _tmp_pacote.cleanup()


def _git(projeto: Path, *args: str, autor: str = _AUTORES[0]) -> str:
    ambiente = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    ambiente.update(GIT_AUTHOR_NAME="Autor", GIT_AUTHOR_EMAIL=autor,
                    GIT_COMMITTER_NAME="Autor", GIT_COMMITTER_EMAIL=autor)
    feito = subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
                           cwd=projeto, capture_output=True, text=True, encoding="utf-8", env=ambiente, timeout=60)
    assert feito.returncode == 0, feito.stderr
    return feito.stdout


class _Projeto(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.projeto = Path(self._tmp.name).resolve() / "projeto"
        self.projeto.mkdir()

    def escrever(self, caminho: str, texto: str) -> None:
        arquivo = self.projeto / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")

    def dc(self, *args, entrada=None):
        ambiente = {k: v for k, v in os.environ.items() if k != verificacao.SENTINELA_REENTRANCIA}
        ambiente["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run([sys.executable, str(_DC), *args], cwd=self.projeto, input=entrada,
                              capture_output=True, text=True, encoding="utf-8", env=ambiente, timeout=60)

    def bootstrap(self) -> None:
        self.assertEqual(self.dc("bootstrap").returncode, 0)

    def responder(self, **escolhas: str) -> None:
        """Responde objetivo, medida e as facetas; a faceta que `escolhas` não cita fica na primeira opção."""
        self.assertEqual(self.dc("setup-iniciar").returncode, 0)
        for chave, valor in (("objetivo", "vender-ou-captar"), ("medida-de-sucesso", "taxa-de-conversao")):
            self.assertEqual(self.dc("interview-answer", entrada=json.dumps(
                {"chave": chave, "valores": [valor], "origem": "pessoa"})).returncode, 0)
        chaves = {f["chave"] for f in catalog.carregar()["facetas"]}
        while (p := json.loads(self.dc("interview-next").stdout)).get("chave") in chaves:
            valor = escolhas.get(p["chave"].replace("-", "_"), p["opcoes"][0]["id"])
            feito = self.dc("interview-answer", entrada=json.dumps(
                {"chave": p["chave"], "valores": [valor], "origem": "pessoa"}))
            self.assertEqual(feito.returncode, 0, feito.stdout + feito.stderr)


class TestSinais(_Projeto):
    def repositorio(self) -> None:
        _git(self.projeto, "init", "-q")
        self.escrever("package.json", json.dumps({"dependencies": {"react": "^18", "zod": "^3"},
                                                  "devDependencies": {"vitest": "^1"}}))
        self.escrever("requirements.txt", "# web\nflask==3.0\n-r outro.txt\n\nrequests>=2 ; python_version>'3'\n")
        self.escrever(".github/workflows/ci.yml", "on: push\n")
        self.escrever("Dockerfile", "FROM scratch\n")
        self.escrever("docker-compose.prod.yml", "services: {}\n")
        _git(self.projeto, "add", ".")
        _git(self.projeto, "commit", "-q", "-m", "um", autor=_AUTORES[0])
        self.escrever("a.txt", "x")
        _git(self.projeto, "add", ".")
        _git(self.projeto, "commit", "-q", "-m", "dois", autor=_AUTORES[1])
        self.escrever("b.txt", "x")
        _git(self.projeto, "add", ".")
        _git(self.projeto, "commit", "-q", "-m", "tres", autor=_AUTORES[0])
        _git(self.projeto, "tag", "v1")
        _git(self.projeto, "tag", "v2")

    def test_sinais_medidos_num_repositorio_real(self):
        self.repositorio()
        sinais = descoberta.descobrir(self.projeto)["sinais"]
        self.assertEqual(sinais, {
            "autores": 2,
            "tags": 2,
            "ci": [".github/workflows/ci.yml"],
            "deploy": ["Dockerfile", "docker-compose.prod.yml"],
            "dependencias": ["react", "zod", "flask", "requests"],
        })

    def test_descobrir_imprime_a_secao_sem_nome_nem_email(self):
        self.repositorio()
        self.bootstrap()
        saida = self.dc("descobrir")
        self.assertEqual(saida.returncode, 0, saida.stderr)
        self.assertIn("## Sinais das facetas", saida.stdout)
        secao = saida.stdout.split("## Sinais das facetas", 1)[1].split("\n## ", 1)[0]
        self.assertIn("autores: 2", secao)
        self.assertIn("tags: 2", secao)
        self.assertIn(".github/workflows/ci.yml", secao)
        self.assertIn("Dockerfile", secao)
        self.assertIn("react", secao)
        for email in _AUTORES:
            self.assertNotIn(email, saida.stdout)
        self.assertNotIn("Autor", secao)

    def test_fora_de_repositorio_sai_zero_e_diz_que_nao_mede(self):
        self.bootstrap()
        saida = self.dc("descobrir")
        self.assertEqual(saida.returncode, 0, saida.stderr)
        self.assertIn("não se medem", saida.stdout)
        sinais = descoberta.descobrir(self.projeto)["sinais"]
        self.assertEqual((sinais["autores"], sinais["tags"]), (None, None))

    def test_repositorio_sem_commit_nao_mede_autores_nem_tags(self):
        _git(self.projeto, "init", "-q")
        self.bootstrap()
        saida = self.dc("descobrir")
        self.assertEqual(saida.returncode, 0, saida.stderr)
        self.assertIn("não se medem", saida.stdout)

    def test_dependencias_malformadas_viram_lista_vazia(self):
        self.escrever("package.json", "{nao e json")
        (self.projeto / "requirements.txt").write_bytes(b"\xff\xfe\x00flask")
        self.assertEqual(descoberta.descobrir(self.projeto)["sinais"]["dependencias"], [])

    def test_dependencias_no_maximo_60(self):
        self.escrever("requirements.txt", "\n".join(f"pacote{i:03d}" for i in range(80)))
        deps = descoberta.descobrir(self.projeto)["sinais"]["dependencias"]
        self.assertEqual(len(deps), 60)
        self.assertEqual(deps[0], "pacote000")


class TestConferencia(_Projeto):
    def setUp(self):
        super().setUp()
        _git(self.projeto, "init", "-q")
        self.bootstrap()
        self.escrever(".gitignore", "ignorado.py\n")
        self.escrever("src/app.py", "ok = 1\n" + _PYTHON_ENGOLE + "\n" + _PYTHON_ENGOLE)
        self.escrever("src/big.py", _PYTHON_ENGOLE * 25)
        self.escrever("config.py", f'TOKEN = "{SEGREDO}"\n')
        self.escrever("notas.txt", _PYTHON_ENGOLE + f"{SEGREDO}\n")
        self.escrever("ignorado.py", _PYTHON_ENGOLE + f"{SEGREDO}\n")
        (self.projeto / "src" / "binario.py").write_bytes(b"\xff\xfe" + _PYTHON_ENGOLE.encode())
        _git(self.projeto, "add", ".gitignore", "src", "config.py", "notas.txt")
        _git(self.projeto, "commit", "-q", "-m", "base")
        self.escrever("src/a_novo.py", _PYTHON_ENGOLE)  # não rastreado, não ignorado: entra
        self.responder(estagio="mvp", dados="credenciais", custo_do_erro="irreversivel")

    def regras(self, *flags: str) -> tuple[dict, str]:
        saida = self.dc("interview-rules", *flags)
        self.assertEqual(saida.returncode, 0, saida.stderr)
        dados = json.loads(saida.stdout)
        return {r["nome"]: r for forca in dados.values() for r in forca}, saida.stdout

    def test_ocorrencias_so_em_arquivos_do_git_que_casam_com_os_paths(self):
        por_nome, _ = self.regras("--check")
        segredo = por_nome["no-literal-secret"]
        self.assertTrue(segredo["conferida"])
        self.assertEqual(segredo["ocorrencias"], ["config.py:1"])
        self.assertEqual(segredo["total"], 1)

    def test_ate_20_ocorrencias_com_o_total(self):
        por_nome, _ = self.regras("--check")
        engole = por_nome["no-swallowed-errors"]
        self.assertTrue(engole["conferida"])
        self.assertEqual(engole["total"], 1 + 2 + 25)
        self.assertEqual(len(engole["ocorrencias"]), 20)
        self.assertEqual(engole["ocorrencias"][0], "src/a_novo.py:3")
        self.assertEqual(engole["ocorrencias"][1], "src/app.py:4")
        self.assertEqual(engole["ocorrencias"][2], "src/app.py:9")
        self.assertEqual(engole["ocorrencias"][3], "src/big.py:3")
        for ocorrencia in engole["ocorrencias"]:
            self.assertRegex(ocorrencia, r"^src/[a-z_]+\.py:\d+$")

    def test_arquivo_ignorado_fora_dos_paths_e_nao_utf8_nao_aparecem(self):
        por_nome, _ = self.regras("--check")
        todas = [o for r in por_nome.values() for o in r.get("ocorrencias", [])]
        self.assertFalse([o for o in todas if o.startswith(("ignorado.py", "notas.txt", "src/binario.py"))], todas)

    def test_a_saida_nunca_traz_o_trecho_casado(self):
        _, bruto = self.regras("--check")
        self.assertNotIn(SEGREDO, bruto)

    def test_regra_sem_como_conferir_sai_nao_conferida(self):
        por_nome, _ = self.regras("--check")
        sem = [r for r in por_nome.values() if "como_conferir" not in r]
        self.assertTrue(sem)
        for regra in sem:
            self.assertIs(regra["conferida"], False)
            self.assertNotIn("ocorrencias", regra)
            self.assertNotIn("total", regra)

    def test_sem_a_flag_a_saida_nao_muda(self):
        por_nome, _ = self.regras()
        for regra in por_nome.values():
            self.assertNotIn("conferida", regra)

    def test_conferida_sem_ocorrencia_traz_lista_vazia_e_total_zero(self):
        (self.projeto / "config.py").unlink()
        _git(self.projeto, "add", "-A", "config.py")
        _git(self.projeto, "commit", "-q", "-m", "sem segredo")
        segredo = self.regras("--check")[0]["no-literal-secret"]
        self.assertEqual((segredo["conferida"], segredo["ocorrencias"], segredo["total"]), (True, [], 0))


class TestForaDoGit(_Projeto):
    def test_fora_de_repositorio_toda_regra_sai_nao_conferida(self):
        self.bootstrap()
        self.escrever("config.py", f'TOKEN = "{SEGREDO}"\n')
        self.responder(dados="credenciais")
        saida = self.dc("interview-rules", "--check")
        self.assertEqual(saida.returncode, 0, saida.stderr)
        regras = [r for forca in json.loads(saida.stdout).values() for r in forca]
        self.assertTrue(regras)
        for regra in regras:
            self.assertIs(regra["conferida"], False)
            self.assertNotIn("ocorrencias", regra)


class TestComoConferirNoCatalogo(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.cat = catalog.carregar()

    def carregar_com(self, como_conferir) -> None:
        cat = json.loads(json.dumps(self.cat))
        regra = next(r for r in cat["regras"] if r["nome"] == "no-swallowed-errors")
        regra["como_conferir"] = como_conferir
        arquivo = self.dir / "c.json"
        arquivo.write_text(json.dumps(cat), encoding="utf-8")
        catalog.carregar(arquivo)

    def test_forma_valida_passa(self):
        self.carregar_com({"paths": ["**/*.py"], "viola": "except"})

    def test_recusa_campo_a_mais_a_menos_regex_invalido_e_curinga_total(self):
        casos = {
            "campo a mais": {"paths": ["**/*.py"], "viola": "x", "extra": 1},
            "sem viola": {"paths": ["**/*.py"]},
            "sem paths": {"viola": "x"},
            "regex inválido": {"paths": ["**/*.py"], "viola": "(aberto"},
            "curinga total": {"paths": ["**/*"], "viola": "x"},
            "paths vazio": {"paths": [], "viola": "x"},
            "paths não lista": {"paths": "**/*.py", "viola": "x"},
            "viola vazio": {"paths": ["**/*.py"], "viola": ""},
            "não é objeto": ["**/*.py"],
        }
        for rotulo, caso in casos.items():
            with self.subTest(rotulo):
                with self.assertRaises(ValueError):
                    self.carregar_com(caso)

    def test_a_mensagem_nomeia_a_regra_e_o_campo(self):
        with self.assertRaisesRegex(ValueError, r"no-swallowed-errors.*como_conferir"):
            self.carregar_com({"paths": ["**/*"], "viola": "x"})


class TestRegrasConferiveis(unittest.TestCase):
    def setUp(self):
        self.regras = {r["nome"]: r for r in catalog.carregar()["regras"]}

    def test_so_as_duas_regras_tem_como_conferir(self):
        com = sorted(nome for nome, r in self.regras.items() if "como_conferir" in r)
        self.assertEqual(com, ["no-literal-secret", "no-swallowed-errors"])
        self.assertEqual(len(self.regras) - len(com), 9)

    def _viola(self, nome: str, texto: str) -> bool:
        return re.search(self.regras[nome]["como_conferir"]["viola"], texto, re.MULTILINE) is not None

    def test_no_swallowed_errors_viola_e_nao_viola(self):
        nome = "no-swallowed-errors"
        for violador in (_PYTHON_ENGOLE, "try:\n    f()\nexcept ValueError: pass\n",
                         "try { f() } catch (e) {}\n", "try {\n  f()\n} catch {\n}\n"):
            with self.subTest(violador=violador):
                self.assertTrue(self._viola(nome, violador))
        for correto in ("try:\n    f()\nexcept Exception as e:\n    log(e)\n",
                        "try:\n    f()\nexcept KeyError:\n    # ausente é esperado aqui\n    pass\n",
                        "try { f() } catch (e) { console.error(e) }\n",
                        "def passar():\n    pass\n"):
            with self.subTest(correto=correto):
                self.assertFalse(self._viola(nome, correto))

    def test_no_literal_secret_viola_e_nao_viola(self):
        nome = "no-literal-secret"
        for violador in ('AWS_KEY = "AKIAIOSFODNN7EXAMPLE"\n', f'T = "{SEGREDO}"\n',
                         "-----BEGIN RSA PRIVATE KEY-----\nabc\n"):
            with self.subTest(violador=violador):
                self.assertTrue(self._viola(nome, violador))
        self.assertFalse(self._viola(nome, 'AWS_KEY = os.environ["AWS_ACCESS_KEY_ID"]\n'))

    def test_paths_sao_validos_e_casam(self):
        for nome, exemplo in (("no-swallowed-errors", "src/a.py"), ("no-literal-secret", "config.py")):
            paths = self.regras[nome]["como_conferir"]["paths"]
            for padrao in paths:
                self.assertIsNone(rules._problema_de_padrao(padrao), padrao)
            self.assertTrue(any(rules.casa_caminho(p, exemplo) for p in paths), nome)


class TestSetupSkill(unittest.TestCase):
    def setUp(self):
        self.skill = (lib.repo_root() / ".claude" / "skills" / "setup" / "SKILL.md").read_text(encoding="utf-8")
        self.procedimento = (lib.repo_root() / ".claude" / "skills" / "decode-and-code" / "procedures"
                             / "norm-interview.md").read_text(encoding="utf-8")

    def test_pede_a_decisao_da_regra_violada(self):
        self.assertIn("**Adotar com plano de correção**", self.skill)
        self.assertIn("**Descartar**", self.skill)

    def test_a_conferencia_vem_antes_da_revisao(self):
        conferir = self.skill.index('dc.py" interview-rules --check')
        revisao = self.skill.index('dc.py" interview-review')
        self.assertLess(conferir, revisao)

    def test_a_skill_usa_os_sinais_para_a_hipotese_da_faceta(self):
        self.assertIn("Sinais das facetas", self.skill)
        self.assertIn("código", self.skill)

    def test_o_procedimento_cobre_o_projeto_em_andamento(self):
        for trecho in ("## O projeto em andamento", "--check", "correção pendente"):
            self.assertIn(trecho, self.procedimento)


if __name__ == "__main__":
    unittest.main()
