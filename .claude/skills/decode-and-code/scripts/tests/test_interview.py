#!/usr/bin/env python3
"""Teste declarado da unidade 0027-01 — o motor da entrevista do onboarding.

Os critérios 1 a 6 e 10 rodam sobre os módulos; o 7, o 8 e a ligação dos comandos rodam o `dc.py`
do pacote construído, num projeto descartável; o 9, sobre `setup.lint`; o 11, sobre o pacote.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import catalog
import empacotar
import interview
import setup
import verificacao

_tmp_pacote: tempfile.TemporaryDirectory | None = None
_DC: Path | None = None
_PACOTE: Path | None = None


def setUpModule() -> None:
    global _tmp_pacote, _DC, _PACOTE
    _tmp_pacote = tempfile.TemporaryDirectory()
    _PACOTE = Path(_tmp_pacote.name).resolve() / "pkg"
    empacotar.construir(_PACOTE)
    _DC = _PACOTE / "skills" / "decode-and-code" / "scripts" / "dc.py"


def tearDownModule() -> None:
    _tmp_pacote.cleanup()


class _Case(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.projeto = Path(self._tmp.name).resolve() / "projeto"
        self.projeto.mkdir()
        (self.projeto / ".claude").mkdir()
        self.arquivo = setup.iniciar(self.projeto)

    def texto(self) -> str:
        return self.arquivo.read_text(encoding="utf-8")

    def responder(self, chave, valores, origem="pessoa", **kw):
        return interview.responder(self.arquivo, chave, valores, origem, **kw)

    def proxima(self, **kw):
        return interview.proxima(self.arquivo, **kw)

    def facetas(self):
        """Responde as facetas que a entrevista pergunta, sempre com a primeira opção."""
        chaves = {f["chave"] for f in catalog.carregar()["facetas"]}
        while (p := self.proxima()).get("chave") in chaves:
            self.responder(p["chave"], [p["opcoes"][0]["id"]])

    def ate_qualidades(self, objetivo="vender-ou-captar"):
        self.responder("objetivo", [objetivo])
        self.responder("medida-de-sucesso", ["taxa-de-conversao"])
        self.facetas()

    def com_qualidades(self, *qualidades):
        self.ate_qualidades()
        self.responder("qualidades", list(qualidades))


class TestProxima(_Case):
    def test_ordem_objetivo_medida_qualidades_trocas_fim(self):
        p = self.proxima()
        self.assertEqual(p["chave"], "objetivo")
        self.assertEqual(set(p), {"chave", "pergunta", "varias", "max", "opcoes"})
        self.responder("objetivo", ["vender-ou-captar"])
        p = self.proxima()
        self.assertEqual(p["chave"], "medida-de-sucesso")
        self.assertEqual([o["id"] for o in p["opcoes"]][0], "taxa-de-conversao")
        self.responder("medida-de-sucesso", ["taxa-de-conversao"])
        self.assertEqual(self.proxima()["chave"], "estagio")
        self.facetas()
        p = self.proxima()
        self.assertEqual(p["chave"], "qualidades")
        self.assertTrue(p["varias"])
        self.assertEqual(p["max"], 3)
        self.assertEqual(
            [o["id"] for o in p["opcoes"]],
            ["experiencia-wow", "facilidade-de-usar", "ficar-no-ar", "tempo-ate-lancar"],
        )
        self.assertEqual(len(p["lista"]), 10)
        self.responder("qualidades", ["experiencia-wow", "ficar-no-ar"])
        p = self.proxima()
        self.assertEqual(p["chave"], "troca-experiencia-wow-ficar-no-ar")
        self.assertEqual([o["id"] for o in p["opcoes"]], ["experiencia-wow", "ficar-no-ar"])
        self.responder("troca-experiencia-wow-ficar-no-ar", ["ficar-no-ar"])
        self.assertEqual(self.proxima(), {"fim": True})

    def test_experiencia_wow_no_lugar_de_rapidez_percebida(self):
        """`L-11`: a qualidade nova chega à pergunta com a descrição; a antiga saiu do catálogo."""
        self.ate_qualidades()
        p = self.proxima()
        wow = next(o for o in p["opcoes"] if o["id"] == "experiencia-wow")
        self.assertEqual(wow["texto"], "Experiência WOW")
        self.assertEqual(wow["descricao"], "Causa um grande impacto na experiência do usuário.")
        self.assertEqual(next(o for o in p["lista"] if o["id"] == "experiencia-wow"), wow)
        self.assertNotIn("rapidez-percebida", {q["id"] for q in catalog.carregar()["qualidades"]})

    def test_toda_pergunta_tem_ate_4_opcoes(self):
        self.com_qualidades("experiencia-wow", "ficar-no-ar", "seguranca")
        while "fim" not in (p := self.proxima()):
            self.assertLessEqual(len(p["opcoes"]), 4)
            if p["chave"].startswith("troca-"):
                self.responder(p["chave"], [p["opcoes"][0]["id"]])
            else:  # pragma: no cover
                self.fail(p)

    def test_so_o_objetivo_para_na_medida_de_sucesso(self):
        self.assertEqual(self.proxima(so_objetivo=True)["chave"], "objetivo")
        self.responder("objetivo", ["produto-operado"])
        self.assertEqual(self.proxima(so_objetivo=True)["chave"], "medida-de-sucesso")
        self.responder("medida-de-sucesso", ["receita-recorrente"])
        self.assertEqual(self.proxima(so_objetivo=True), {"fim": True})

    def test_objetivo_em_outro_deixa_as_opcoes_vazias(self):
        self.responder("objetivo", ["outro: pesquisa acadêmica"])
        self.assertEqual(self.proxima()["opcoes"], [])
        self.responder("medida-de-sucesso", ["outro: artigos citados"])
        self.facetas()
        p = self.proxima()
        self.assertEqual(p["opcoes"], [])
        self.assertEqual(len(p["lista"]), 10)


class TestResponder(_Case):
    def test_grava_em_respostas_e_troca_a_anterior(self):
        self.responder("objetivo", ["validar-ideia"])
        self.responder("objetivo", ["validar-ideia"])
        texto = self.texto()
        self.assertIn("## Respostas", texto)
        self.assertIn("Catálogo: versão 1", texto)
        self.assertEqual(texto.count("| objetivo |"), 1)
        self.assertLess(texto.index("## Perfil"), texto.index("## Respostas"))
        self.assertLess(texto.index("## Respostas"), texto.index("## Decisões"))
        self.assertEqual(setup.lint(self.arquivo), [])

    def test_recusas_saem_sem_escrever(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.ate_qualidades("vender-ou-captar")
        antes = self.texto()
        casos = [
            ("inexistente", ["x"]),
            ("objetivo", ["nao-existe"]),
            ("objetivo", []),
            ("objetivo", ["  "]),
            ("objetivo", ["outro:"]),
            ("qualidades", ["experiencia-wow", "ficar-no-ar", "seguranca", "privacidade"]),
            ("qualidades", ["nao-existe"]),
            ("troca-a-b", ["a"]),
        ]
        for chave, valores in casos:
            with self.subTest(chave=chave, valores=valores):
                with self.assertRaises(ValueError):
                    self.responder(chave, valores)
                self.assertEqual(self.texto(), antes)
        with self.assertRaises(ValueError):
            self.responder("objetivo", ["validar-ideia"], origem="alguem")
        self.assertEqual(self.texto(), antes)

    def test_tres_qualidades_geram_tres_trocas_duas_uma_e_uma_nenhuma(self):
        self.com_qualidades("experiencia-wow", "ficar-no-ar", "seguranca")
        chaves = []
        while "fim" not in (p := self.proxima()):
            chaves.append(p["chave"])
            self.responder(p["chave"], [p["opcoes"][0]["id"]])
            if len(chaves) > 5:
                break
        self.assertEqual(len(chaves), 3)
        self.assertEqual(len(set(chaves)), 3)
        self.responder("qualidades", ["experiencia-wow", "ficar-no-ar"])
        self.assertEqual(self.texto().count("| troca-"), 1)
        self.responder("qualidades", ["experiencia-wow"])
        self.assertEqual(self.proxima(), {"fim": True})
        self.assertEqual(self.texto().count("| troca-"), 0)

    def test_trocas_em_ciclo_sao_acusadas(self):
        self.com_qualidades("dados-corretos", "ficar-no-ar", "seguranca")
        self.assertIsNone(self.responder("troca-dados-corretos-ficar-no-ar", ["dados-corretos"]))
        self.assertIsNone(self.responder("troca-ficar-no-ar-seguranca", ["ficar-no-ar"]))
        ciclo = self.responder("troca-dados-corretos-seguranca", ["seguranca"])
        self.assertEqual(set(ciclo), {"dados-corretos", "ficar-no-ar", "seguranca"})
        self.assertEqual(ciclo[0], ciclo[-1])
        self.assertIn("ciclo", self.proxima())
        self.assertNotIn("fim", self.proxima())
        # sair do ciclo: a troca vira a favor de dados-corretos
        self.assertIsNone(self.responder("troca-dados-corretos-seguranca", ["dados-corretos"]))
        self.assertEqual(self.proxima(), {"fim": True})

    def test_trocar_o_objetivo_apaga_a_medida_e_so_ela(self):
        self.com_qualidades("experiencia-wow", "ficar-no-ar")
        self.responder("troca-experiencia-wow-ficar-no-ar", ["ficar-no-ar"])
        self.responder("objetivo", ["vender-ou-captar"])  # mesmo valor: nada apaga
        self.assertIn("| medida-de-sucesso |", self.texto())
        self.responder("objetivo", ["validar-ideia"])
        texto = self.texto()
        self.assertNotIn("| medida-de-sucesso |", texto)
        self.assertIn("| qualidades |", texto)
        self.assertIn("| troca-experiencia-wow-ficar-no-ar |", texto)

    def test_trocar_as_qualidades_apaga_so_as_trocas_sem_par(self):
        self.com_qualidades("experiencia-wow", "ficar-no-ar", "seguranca")
        self.responder("troca-experiencia-wow-ficar-no-ar", ["ficar-no-ar"])
        self.responder("troca-ficar-no-ar-seguranca", ["ficar-no-ar"])
        self.responder("troca-experiencia-wow-seguranca", ["seguranca"])
        self.responder("qualidades", ["experiencia-wow", "ficar-no-ar"])
        texto = self.texto()
        self.assertIn("| troca-experiencia-wow-ficar-no-ar | ficar-no-ar |", texto)
        self.assertNotIn("troca-ficar-no-ar-seguranca", texto)
        self.assertNotIn("troca-experiencia-wow-seguranca", texto)

    def test_outro_vira_slug_na_chave_e_no_valor_vencedor(self):
        self.com_qualidades("experiencia-wow", "outro: Acessibilidade; total")
        p = self.proxima()
        self.assertEqual(p["chave"], "troca-acessibilidade-total-experiencia-wow")
        self.assertEqual(p["opcoes"][0], {"id": "acessibilidade-total", "texto": "Acessibilidade, total"})
        self.assertIn("outro: Acessibilidade, total", self.texto())
        self.responder(p["chave"], ["acessibilidade-total"])
        self.assertIn("| troca-acessibilidade-total-experiencia-wow | acessibilidade-total |", self.texto())
        self.assertEqual(setup.lint(self.arquivo), [])

    def test_outras_consideradas_sao_as_mostradas_e_nao_marcadas(self):
        self.com_qualidades("experiencia-wow", "outro: acessibilidade")
        self.assertIn(
            "| outras-consideradas | facilidade-de-usar; ficar-no-ar; tempo-ate-lancar | pessoa |", self.texto()
        )
        self.responder("qualidades", ["experiencia-wow"], consideradas=["a", "experiencia-wow"])
        self.assertIn("| outras-consideradas | a |", self.texto())


class TestRevisar(_Case):
    def itens(self):
        return [
            {"nome": "no-literal-secret", "tipo": "guardrail", "origem": "catálogo", "premissas": ["objetivo"]},
            {"nome": "fale-pouco", "tipo": "guideline", "origem": "gerada", "premissas": ["objetivo"],
             "evita": "texto longo", "proposta": "frases curtas"},
            {"nome": "rapidez", "tipo": "princípio", "origem": "gerada", "premissas": ["qualidades"]},
            {"nome": "padrao", "tipo": "padrão de código", "origem": "stack", "premissas": []},
        ]

    def setUp(self):
        super().setUp()
        self.com_qualidades("experiencia-wow", "ficar-no-ar")
        self.responder("troca-experiencia-wow-ficar-no-ar", ["ficar-no-ar"])

    def revisar(self, itens):
        return interview.revisar(self.arquivo, itens, self.projeto)

    def test_ordem_e_conteudo(self):
        texto, problemas = self.revisar(self.itens())
        self.assertEqual(problemas, [])
        ordem = [texto.index(t) for t in ("## Respostas", "## Princípios", "## Foundation",
                                           "## Guidelines", "## Guardrails")]
        self.assertEqual(ordem, sorted(ordem))
        self.assertIn("objetivo = vender-ou-captar", texto)
        self.assertIn("**Evita:** texto longo", texto)

    def test_recusas(self):
        casos = {
            "catálogo sem premissa": {"nome": "x", "tipo": "guideline", "origem": "catálogo", "premissas": []},
            "gerada sem premissa": {"nome": "x", "tipo": "guideline", "origem": "gerada"},
            "premissa fora das respostas": {"nome": "x", "tipo": "guideline", "origem": "gerada",
                                            "premissas": ["nao-respondida"]},
            "guardrail gerado": {"nome": "x", "tipo": "guardrail", "origem": "gerada", "premissas": ["objetivo"]},
        }
        for nome, item in casos.items():
            with self.subTest(nome):
                _, problemas = self.revisar([item])
                self.assertEqual(len(problemas), 1, problemas)

    def test_teto_de_cinco_principios_soma_os_que_o_projeto_ja_tem(self):
        regras = self.projeto / ".claude" / "rules"
        regras.mkdir(parents=True)
        (regras / "principles.md").write_text(
            "# P\n\n" + "".join(f"## P{i}\n\n**Enunciado:** e\n\n**Teste:** t\n\n" for i in range(3)),
            encoding="utf-8",
        )
        um = lambda n: {"nome": n, "tipo": "princípio", "origem": "pessoa", "premissas": []}  # noqa: E731
        self.assertEqual(self.revisar([um("a"), um("b")])[1], [])
        self.assertEqual(len(self.revisar([um("a"), um("b"), um("c")])[1]), 1)

    def test_ciclo_recusa(self):
        self.responder("qualidades", ["dados-corretos", "ficar-no-ar", "seguranca"])
        self.responder("troca-dados-corretos-ficar-no-ar", ["dados-corretos"])
        self.responder("troca-ficar-no-ar-seguranca", ["ficar-no-ar"])
        self.responder("troca-dados-corretos-seguranca", ["seguranca"])
        self.assertTrue(any("ciclo" in p for p in self.revisar([])[1]))


class TestSetupRegistrar(_Case):
    def registrar(self, **kw):
        base = dict(chave="item", tipo="guideline", origem="catálogo", resultado="aceita", detalhe="d",
                    premissas=["objetivo"])
        base.update(kw)
        setup.registrar(self.arquivo, **base)

    def test_catalogo_e_gerada_gravam_a_linha_em_premissas(self):
        self.registrar()
        self.registrar(chave="outro-item", origem="gerada", premissas=["objetivo", "qualidades"])
        texto = self.texto()
        self.assertIn("## Premissas", texto)
        self.assertIn("| item | objetivo |", texto)
        self.assertIn("| outro-item | objetivo; qualidades |", texto)
        self.assertEqual(setup.premissas_de(self.arquivo)["outro-item"], ["objetivo", "qualidades"])
        self.assertEqual(setup.lint(self.arquivo), [])

    def test_exige_premissas_e_recusa_guardrail_gerado_sem_escrever(self):
        antes = self.texto()
        for kw in ({"premissas": None}, {"premissas": []}, {"origem": "gerada", "tipo": "guardrail"}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self.registrar(**kw)
            self.assertEqual(self.texto(), antes)

    def test_guardrail_do_catalogo_vale(self):
        self.registrar(tipo="guardrail")
        self.assertIn("| item | guardrail | catálogo |", self.texto())


class TestLint(_Case):
    def test_sem_as_secoes_novas_e_com_elas(self):
        self.assertEqual(setup.lint(self.arquivo), [])
        interview.responder(self.arquivo, "objetivo", ["validar-ideia"], "pessoa")
        setup.registrar(self.arquivo, "item", "guideline", "gerada", "aceita", "d", premissas=["objetivo"])
        self.assertEqual(setup.lint(self.arquivo), [])

    def test_linha_malformada_reprova(self):
        interview.responder(self.arquivo, "objetivo", ["validar-ideia"], "pessoa")
        setup.registrar(self.arquivo, "item", "guideline", "gerada", "aceita", "d", premissas=["objetivo"])
        base = self.texto()
        ruins = [
            base.replace("| objetivo | validar-ideia | pessoa |", "| objetivo | validar-ideia | alguem |"),
            base.replace("| objetivo | validar-ideia | pessoa |", "| objetivo | validar-ideia |"),
            base.replace("Catálogo: versão 1", ""),
            base.replace("| item | objetivo |", "| item | Objetivo Ruim |"),
            base.replace("| item | objetivo |", "| item |"),
        ]
        for i, ruim in enumerate(ruins):
            with self.subTest(caso=i):
                self.arquivo.write_text(ruim, encoding="utf-8")
                self.assertTrue(setup.lint(self.arquivo))


class TestCatalogo(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = catalog.carregar()

    def gravar(self, catalogo) -> Path:
        arquivo = Path(self._tmp.name) / "c.json"
        arquivo.write_text(json.dumps(catalogo), encoding="utf-8")
        return arquivo

    def test_o_catalogo_real_carrega(self):
        self.assertEqual(self.base["versao"], 1)
        self.assertEqual(len(self.base["facetas"]), 6)
        self.assertEqual(len(self.base["regras"]), 11)

    def test_campo_desconhecido_e_campo_que_falta_citam_o_nome(self):
        for campo in ("versao", "regras"):
            sem = {k: v for k, v in self.base.items() if k != campo}
            with self.subTest(falta=campo), self.assertRaisesRegex(ValueError, campo):
                catalog.carregar(self.gravar(sem))
        with self.assertRaisesRegex(ValueError, "extra"):
            catalog.carregar(self.gravar({**self.base, "extra": 1}))
        interna = json.loads(json.dumps(self.base))
        interna["qualidades"][0]["bonus"] = 1
        with self.assertRaisesRegex(ValueError, "bonus"):
            catalog.carregar(self.gravar(interna))
        interna = json.loads(json.dumps(self.base))
        del interna["perguntas"][0]["pergunta"]
        with self.assertRaisesRegex(ValueError, "pergunta"):
            catalog.carregar(self.gravar(interna))

    def test_objetivo_na_ordem_aprovada_e_com_descricao(self):
        """`L-09`: rótulo para quem é de negócio, e a descrição chega à pergunta."""
        p = interview.proxima(setup.iniciar(self._projeto()))
        self.assertEqual(p["pergunta"], "O que este projeto precisa fazer pelo negócio?")
        self.assertEqual(
            [(o["id"], o["texto"]) for o in p["opcoes"]],
            [("validar-ideia", "Protótipo para testes"), ("vender-ou-captar", "Venda e prospecção"),
             ("produto-operado", "Produto digital"), ("automatizar-interno", "Suporte e automação")],
        )
        self.assertTrue(all(o["descricao"].startswith("Para ") for o in p["opcoes"]))

    def test_descricao_e_opcional_e_nao_vazia(self):
        interna = json.loads(json.dumps(self.base))
        del interna["perguntas"][0]["opcoes"][0]["descricao"]
        catalog.carregar(self.gravar(interna))
        interna["perguntas"][0]["opcoes"][0]["descricao"] = " "
        with self.assertRaisesRegex(ValueError, "descricao"):
            catalog.carregar(self.gravar(interna))

    def _projeto(self) -> Path:
        projeto = Path(self._tmp.name) / "projeto"
        (projeto / ".claude").mkdir(parents=True)
        return projeto

    def test_mais_de_4_opcoes_recusa(self):
        interna = json.loads(json.dumps(self.base))
        interna["perguntas"][0]["opcoes"] += [{"id": "a", "texto": "a"}]
        with self.assertRaisesRegex(ValueError, "opções"):
            catalog.carregar(self.gravar(interna))


class TestPacote(unittest.TestCase):
    def test_catalogo_viaja_no_pacote(self):
        self.assertTrue((_PACOTE / "skills" / "decode-and-code" / "catalog" / "universal.json").is_file())


class TestComandos(unittest.TestCase):
    """O `dc.py` do pacote, num projeto descartável."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.projeto = Path(self._tmp.name).resolve() / "projeto"
        self.projeto.mkdir()
        self.assertEqual(self.dc("bootstrap").returncode, 0)
        self.arquivo = self.projeto / "docs" / "plan" / "system" / "setup.md"

    def dc(self, *args, entrada=None):
        ambiente = {k: v for k, v in os.environ.items() if k != verificacao.SENTINELA_REENTRANCIA}
        ambiente["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run([sys.executable, str(_DC), *args], cwd=self.projeto, input=entrada,
                              capture_output=True, text=True, encoding="utf-8", env=ambiente, timeout=60)

    def resposta(self, chave, valores):
        return self.dc("interview-answer", entrada=json.dumps(
            {"chave": chave, "valores": valores, "origem": "pessoa"}))

    def facetas(self):
        while (p := json.loads(self.dc("interview-next").stdout)).get("chave") in (
                "estagio", "horizonte", "quem-mantem", "dados", "exposicao", "custo-do-erro"):
            self.assertEqual(self.resposta(p["chave"], [p["opcoes"][0]["id"]]).returncode, 0)

    def test_sem_setup_md_sai_2(self):
        for args, entrada in ((("interview-next",), None), (("interview-answer",), '{"chave":"a","valores":["b"],"origem":"pessoa"}'),
                              (("interview-review",), '{"itens": []}')):
            with self.subTest(args=args):
                self.assertEqual(self.dc(*args, entrada=entrada).returncode, 2)

    def test_stdin_vazio_ou_incompleto_sai_2(self):
        self.dc("setup-iniciar")
        for args, entrada in ((("interview-answer",), ""), (("interview-answer",), '{"chave": "objetivo"}'),
                              (("interview-review",), "{}"), (("interview-review",), '{"itens": [{"nome": "x"}]}')):
            with self.subTest(args=args, entrada=entrada):
                r = self.dc(*args, entrada=entrada)
                self.assertEqual(r.returncode, 2, r.stdout)
                self.assertNotIn("Traceback", r.stderr)

    def test_fluxo(self):
        self.dc("setup-iniciar")
        r = self.dc("interview-next")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["chave"], "objetivo")
        self.assertEqual(self.dc("interview-next", "--only-goal").returncode, 0)
        self.assertEqual(self.resposta("objetivo", ["nao-existe"]).returncode, 1)
        self.assertEqual(self.resposta("objetivo", ["vender-ou-captar"]).returncode, 0)
        self.assertEqual(json.loads(self.dc("interview-next", "--only-goal").stdout)["chave"], "medida-de-sucesso")
        self.assertEqual(self.resposta("medida-de-sucesso", ["taxa-de-conversao"]).returncode, 0)
        self.facetas()
        self.assertEqual(self.resposta("qualidades", ["dados-corretos", "ficar-no-ar", "seguranca"]).returncode, 0)
        self.resposta("troca-dados-corretos-ficar-no-ar", ["dados-corretos"])
        self.resposta("troca-ficar-no-ar-seguranca", ["ficar-no-ar"])
        r = self.resposta("troca-dados-corretos-seguranca", ["seguranca"])
        self.assertEqual(r.returncode, 0)
        self.assertIn("ciclo", r.stdout)
        self.assertIn("ciclo", json.loads(self.dc("interview-next").stdout))
        itens = json.dumps({"itens": []})
        self.assertEqual(self.dc("interview-review", entrada=itens).returncode, 1)
        self.resposta("troca-dados-corretos-seguranca", ["dados-corretos"])
        self.assertEqual(json.loads(self.dc("interview-next").stdout), {"fim": True})

        itens = json.dumps({"itens": [
            {"nome": "no-literal-secret", "tipo": "guardrail", "origem": "gerada", "premissas": ["objetivo"]},
            {"nome": "sem-premissa", "tipo": "guideline", "origem": "catálogo", "premissas": []},
        ]})
        r = self.dc("interview-review", entrada=itens)
        self.assertEqual(r.returncode, 1)
        self.assertIn("## Respostas", r.stdout)
        ok = json.dumps({"itens": [
            {"nome": "rapidez", "tipo": "princípio", "origem": "gerada", "premissas": ["qualidades"]},
            {"nome": "no-literal-secret", "tipo": "guardrail", "origem": "catálogo", "premissas": ["objetivo"]},
        ]})
        r = self.dc("interview-review", entrada=ok)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_setup_registrar_com_premissas(self):
        self.dc("setup-iniciar")
        self.resposta("objetivo", ["validar-ideia"])
        base = {"chave": "no-literal-secret", "tipo": "guardrail", "origem": "catálogo",
                "resultado": "aceita", "detalhe": "guardrails.json"}
        self.assertEqual(self.dc("setup-registrar", entrada=json.dumps(base)).returncode, 1)
        r = self.dc("setup-registrar", entrada=json.dumps({**base, "premissas": ["objetivo"]}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("| no-literal-secret | objetivo |", self.arquivo.read_text(encoding="utf-8"))
        self.assertEqual(self.dc("setup-lint").returncode, 0)


if __name__ == "__main__":
    unittest.main()
