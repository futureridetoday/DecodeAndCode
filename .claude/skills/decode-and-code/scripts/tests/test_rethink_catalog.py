#!/usr/bin/env python3
"""Teste declarado da unidade 0027-05 — o rethink parte da resposta que mudou e do catálogo novo.

Os critérios 1, 2, 3 e 5 rodam o `dc.py` do pacote num projeto descartável; o 4, sobre `interview` com
um catálogo de teste; o 6, sobre o `SKILL.md` do `rethink`.
"""

from __future__ import annotations

import copy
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
import empacotar
import interview
import regioes
import setup
import verificacao

_tmp_pacote: tempfile.TemporaryDirectory | None = None
_DC: Path | None = None
_SKILL = Path(__file__).resolve().parents[3] / "rethink" / "SKILL.md"


def setUpModule() -> None:
    global _tmp_pacote, _DC
    _tmp_pacote = tempfile.TemporaryDirectory()
    pacote = Path(_tmp_pacote.name).resolve() / "pkg"
    empacotar.construir(pacote)
    _DC = pacote / "skills" / "decode-and-code" / "scripts" / "dc.py"


def tearDownModule() -> None:
    _tmp_pacote.cleanup()


class _Projeto(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.projeto = Path(self._tmp.name).resolve() / "projeto"
        self.projeto.mkdir()
        self.assertEqual(self.dc("bootstrap").returncode, 0)
        self.assertEqual(self.dc("setup-iniciar").returncode, 0)
        self.arquivo = self.projeto / "docs" / "plan" / "system" / "setup.md"

    def dc(self, *args, entrada=None):
        ambiente = {k: v for k, v in os.environ.items() if k != verificacao.SENTINELA_REENTRANCIA}
        ambiente["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run([sys.executable, str(_DC), *args], cwd=self.projeto, input=entrada,
                              capture_output=True, text=True, encoding="utf-8", env=ambiente, timeout=60)

    def responder(self, chave, valores):
        r = self.dc("interview-answer", entrada=json.dumps({"chave": chave, "valores": valores, "origem": "pessoa"}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def registrar(self, chave, resultado="aceita", premissas=None, origem="catálogo", tipo="guideline"):
        dados = {"chave": chave, "tipo": tipo, "origem": origem, "resultado": resultado,
                 "detalhe": ".claude/rules/x.md", "premissas": premissas or ["estagio"]}
        r = self.dc("setup-registrar", entrada=json.dumps(dados))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    @staticmethod
    def afetados(saida: str) -> list[str]:
        if "Itens afetados:" not in saida:
            return []
        resto = saida.split("Itens afetados:", 1)[1]
        return [l.strip() for l in resto.splitlines() if l.strip()]


class TestItensAfetados(_Projeto):
    """Critérios 1 e 2."""

    def test_troca_lista_os_itens_com_o_resultado(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("estagio", ["mvp"])
        self.registrar("test-with-change", "aceita", ["estagio"])
        self.registrar("reversible-migration", "rejeitada", ["estagio"])
        self.registrar("no-swallowed-errors", "aceita", ["custo-do-erro"])
        saida = self.responder("estagio", ["producao"])
        self.assertEqual(self.afetados(saida),
                         ["test-with-change — aceita", "reversible-migration — rejeitada"])

    def test_resposta_igual_nao_lista_nada(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("estagio", ["mvp"])
        self.registrar("test-with-change", "aceita", ["estagio"])
        saida = self.responder("estagio", ["mvp"])
        self.assertNotIn("Itens afetados", saida)

    def test_primeira_resposta_nao_lista_nada(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.registrar("test-with-change", "aceita", ["estagio"])
        self.assertNotIn("Itens afetados", self.responder("estagio", ["mvp"]))

    def test_item_da_resposta_apagada_em_consequencia_entra(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("medida-de-sucesso", ["taxa-de-conversao"])
        self.registrar("conversao", "aceita", ["medida-de-sucesso"], origem="gerada", tipo="princípio")
        self.registrar("outro-item", "aceita", ["estagio"])
        saida = self.responder("objetivo", ["validar-ideia"])
        self.assertNotIn("medida-de-sucesso", setup.respostas(self.arquivo)[1].__str__())
        self.assertEqual(self.afetados(saida), ["conversao — aceita"])


class TestDecisaoRegravada(_Projeto):
    """Plano 0028: regra rejeitada no setup e aprovada no rethink deixa de aparecer como rejeitada."""

    def test_regra_aprovada_no_rethink_nao_volta_como_rejeitada(self):
        for chave, valor in (("objetivo", ["vender-ou-captar"]), ("medida-de-sucesso", ["taxa-de-conversao"]),
                             ("estagio", ["mvp"]), ("custo-do-erro", ["proximo-deploy"])):
            self.responder(chave, valor)
        self.registrar("no-swallowed-errors", "rejeitada", ["custo-do-erro"])
        self.registrar("no-swallowed-errors", "aceita", ["custo-do-erro"])
        _, afetados = interview.responder_afetando(self.arquivo, "custo-do-erro", ["irreversivel"], "pessoa")
        self.assertEqual(afetados, [("no-swallowed-errors", "aceita")])


class TestRegrasNovas(_Projeto):
    """Critérios 3 e 4."""

    def novas(self):
        r = self.dc("interview-rules", "--new")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.loads(r.stdout)

    def test_so_as_que_valem_e_nao_foram_decididas(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("estagio", ["producao"])
        todas = json.loads(self.dc("interview-rules").stdout)
        nomes = {i["nome"] for g in todas.values() for i in g}
        self.assertTrue({"test-with-change", "reversible-migration", "pinned-dependencies"} <= nomes)
        self.registrar("test-with-change", "aceita")
        self.registrar("reversible-migration", "rejeitada")
        saida = self.novas()
        novos = {i["nome"] for g in saida.values() for i in g}
        self.assertEqual(novos, nomes - {"test-with-change", "reversible-migration"})
        self.assertTrue(all("desde" in i for g in saida.values() for i in g))
        self.assertEqual(set(saida), {"entra", "sugerida"})

    def test_combina_com_check(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("estagio", ["producao"])
        r = self.dc("interview-rules", "--new", "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(all("conferida" in i for g in json.loads(r.stdout).values() for i in g))

    def test_regra_com_desde_maior_que_a_versao_vista(self):
        cat = copy.deepcopy(catalog.carregar())
        cat["versao"] = 2
        nova = copy.deepcopy(next(r for r in cat["regras"] if r["nome"] == "test-with-change"))
        nova.update(nome="regra-da-versao-2", desde=2)
        cat["regras"].append(nova)
        catalog.validar(cat)
        interview.responder(self.arquivo, "objetivo", ["vender-ou-captar"], "pessoa", cat=cat)
        interview.responder(self.arquivo, "estagio", ["mvp"], "pessoa", cat=cat)
        _, linhas = setup.respostas(self.arquivo)
        setup.gravar_respostas(self.arquivo, 1, [(c[0], [c[1]], c[2], c[3]) for c in linhas])
        self.assertEqual(setup.respostas(self.arquivo)[0], 1)
        self.registrar("test-with-change", "aceita")
        saida = interview.regras(self.arquivo, cat=cat, novas=True)
        achadas = [i for g in saida.values() for i in g]
        self.assertIn("regra-da-versao-2", [i["nome"] for i in achadas])
        self.assertEqual(next(i for i in achadas if i["nome"] == "regra-da-versao-2")["desde"], 2)
        self.assertNotIn("test-with-change", [i["nome"] for i in achadas])


class TestSetupAntigo(_Projeto):
    """Critério 5."""

    def test_setup_concluido_sem_respostas_entra_pela_entrevista(self):
        self.assertEqual(self.dc("setup-concluir", "--data", "2026-01-02").returncode, 0)
        self.assertNotIn("Respostas", self.arquivo.read_text(encoding="utf-8"))
        self.assertEqual(self.dc("setup-lint").returncode, 0)
        proxima = json.loads(self.dc("interview-next").stdout)
        self.assertEqual(proxima["chave"], "objetivo")
        self.responder("objetivo", ["vender-ou-captar"])
        self.assertEqual(self.dc("setup-lint").returncode, 0)
        self.assertEqual(regioes.ler_campo(self.arquivo, "completed_at"), "2026-01-02")
        self.assertEqual(json.loads(self.dc("interview-next").stdout)["chave"], "medida-de-sucesso")


class TestPerguntaDeUmaChave(_Projeto):
    """`L-13`: a pergunta de uma chave já respondida, para o rethink trocar a resposta."""

    def setUp(self):
        super().setUp()
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("medida-de-sucesso", ["taxa-de-conversao"])
        self.responder("estagio", ["exploracao"])

    def test_faceta_respondida_volta_com_as_opcoes_do_catalogo(self):
        p = interview.pergunta(self.arquivo, "estagio")
        self.assertEqual(p["chave"], "estagio")
        self.assertEqual([o["id"] for o in p["opcoes"]], ["exploracao", "mvp", "producao"])

    def test_objetivo_medida_e_qualidades(self):
        self.assertEqual(interview.pergunta(self.arquivo, "objetivo")["max"], 1)
        medida = interview.pergunta(self.arquivo, "medida-de-sucesso")
        self.assertEqual(medida["opcoes"][0]["id"], "taxa-de-conversao")
        self.assertIn("lista", interview.pergunta(self.arquivo, "qualidades"))

    def test_pergunta_que_nao_vale_ou_chave_desconhecida_recusa(self):
        self.responder("estagio", ["producao"])
        with self.assertRaisesRegex(ValueError, "horizonte"):
            interview.pergunta(self.arquivo, "horizonte")
        with self.assertRaisesRegex(ValueError, "orcamento"):
            interview.pergunta(self.arquivo, "orcamento")

    def test_pelo_dc(self):
        saida = self.dc("interview-next", "--chave", "estagio")
        self.assertEqual(json.loads(saida.stdout)["chave"], "estagio")


class TestGuardrailCoberto(_Projeto):
    """`L-12`: guardrail do catálogo cujo exemplo proibido um guardrail do projeto já barra."""

    def guardrails(self, detector):
        (self.projeto / ".claude" / "guardrails.json").write_text(json.dumps({"regras": [
            {"nome": "chave-de-api", "ferramenta": "^(Write|Edit)$", "detector": detector,
             "mensagem": "não"}]}), encoding="utf-8")
        setup.gravar_respostas(self.arquivo, catalog.carregar()["versao"],
                               [("dados", ["pagamento"], "pessoa", "2026-12-04")])
        itens = interview.regras(self.arquivo, conferir_em=self.projeto)["entra"]
        return next(r for r in itens if r["nome"] == "no-literal-secret")

    def test_coberto_cita_o_guardrail_do_projeto(self):
        self.assertEqual(self.guardrails(r"\bAKIA[0-9A-Z]{16}\b")["coberta_por"], ["chave-de-api"])

    def test_sem_sobreposicao_nao_ha_campo(self):
        self.assertNotIn("coberta_por", self.guardrails(r"nunca-casa-isto"))


class TestSkillRethink(unittest.TestCase):
    """Critério 6."""

    @classmethod
    def setUpClass(cls):
        cls.texto = _SKILL.read_text(encoding="utf-8")

    def passo(self, numero: int) -> str:
        m = re.search(rf"(?ms)^\*\*{numero} — .*?(?=^\*\*\d — |^## )", self.texto)
        self.assertIsNotNone(m, f"passo {numero}")
        return m.group(0)

    def test_passo_1_grava_a_resposta_trocada(self):
        passo = self.passo(1)
        self.assertIn("interview-answer", passo)
        self.assertIn("Itens afetados", passo)

    def test_passo_4_oferece_a_entrevista_ou_roda_new(self):
        passo = self.passo(4)
        self.assertIn("## Respostas", passo)
        self.assertIn("interview-next", passo)
        self.assertIn("interview-rules --new", passo)
        self.assertIn("--check", passo)
        self.assertIn("interview-review", passo)

    def test_registro_nos_dois_lugares(self):
        self.assertIn("setup-registrar", self.passo(4))
        self.assertIn("rethink-record", self.passo(4))

    def test_passo_0_e_1_chegam_a_qualquer_resposta(self):
        """`L-13`."""
        self.assertIn("Mudou o contexto", self.passo(0))
        self.assertIn("interview-next --chave", self.passo(1))

    def test_passo_4_nao_sugere_guardrail(self):
        """`L-14`: guardrail novo vem só do catálogo ou da pessoa (`R-05`)."""
        passo = " ".join(self.passo(4).split())
        self.assertNotIn("sugira itens novos para as três camadas", passo)
        self.assertIn("rethink não sugere guardrail", passo)

    def test_guardrail_coberto_se_mostra(self):
        """`L-12`."""
        self.assertIn("coberta_por", self.passo(4))

    def test_passo_5_roda_catalog_seen(self):
        self.assertIn("catalog-seen", self.passo(5))

    def test_subcomandos_na_lista_final(self):
        lista = self.texto.split("Subcomandos:", 1)[1]
        for comando in ("interview-next", "interview-answer", "interview-rules", "interview-review",
                        "catalog-seen", "setup-registrar"):
            self.assertIn(f"`{comando}`", lista)


if __name__ == "__main__":
    unittest.main()
