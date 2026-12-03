#!/usr/bin/env python3
"""Teste declarado da unidade 0027-03 — o catálogo universal: facetas, implícitas e regras.

Os critérios 1 a 7 e 12 rodam sobre os módulos; o 1 também, e o 8 e o 9, pelo `dc.py` do pacote
construído, num projeto descartável; o 10, sobre o pacote; o 11, sobre o texto da skill `setup`.
"""

from __future__ import annotations

import copy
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
import guardrail
import interview
import rules
import setup
import verificacao

_SKILL_SETUP = Path(__file__).resolve().parents[3] / "setup" / "SKILL.md"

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


# Para cada regra: respostas em que ela vale e respostas em que não vale (critério 1).
_CASOS = {
    "test-with-change": ({"estagio": ["mvp"]}, {"estagio": ["exploracao"]}),
    "reversible-migration": ({"estagio": ["producao"]}, {"estagio": ["mvp"]}),
    "pinned-dependencies": ({"estagio": ["mvp"], "horizonte": ["anos"]},
                            {"estagio": ["mvp"], "horizonte": ["meses"]}),
    "decision-record": ({"estagio": ["producao"]}, {"estagio": ["exploracao"], "horizonte": ["semanas"]}),
    "change-through-pr": ({"quem-mantem": ["varios-times"]}, {"quem-mantem": ["eu-e-agentes"]}),
    "no-personal-data-in-logs": ({"dados": ["credenciais", "pagamento"]}, {"dados": ["credenciais"]}),
    "validate-external-input": ({"exposicao": ["publico"]}, {"exposicao": ["interno"]}),
    "no-swallowed-errors": ({"custo-do-erro": ["dinheiro-ou-reputacao"]}, {"custo-do-erro": ["proximo-deploy"]}),
    "confirm-destructive-action": ({"custo-do-erro": ["irreversivel"]},
                                   {"custo-do-erro": ["dinheiro-ou-reputacao"]}),
    "no-literal-secret": ({"dados": ["pessoais"]}, {"dados": ["nenhum"]}),
    "no-destructive-sql": ({"custo-do-erro": ["irreversivel"]}, {"custo-do-erro": ["proximo-deploy"]}),
}


class _Projeto(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.projeto = Path(self._tmp.name).resolve() / "projeto"
        self.projeto.mkdir()
        (self.projeto / ".claude").mkdir()
        self.arquivo = setup.iniciar(self.projeto)
        self.cat = catalog.carregar()

    def gravar(self, respostas: dict[str, list[str]]) -> None:
        """Grava `respostas` direto em `## Respostas`, sem passar pelo motor."""
        setup.gravar_respostas(self.arquivo, self.cat["versao"],
                               [(k, v, "pessoa", "2026-12-03") for k, v in respostas.items()])

    def regras(self, cat: dict | None = None) -> dict[str, list[str]]:
        saida = interview.regras(self.arquivo, cat=cat or self.cat)
        return {forca: [r["nome"] for r in itens] for forca, itens in saida.items()}

    def responder(self, chave, valores):
        return interview.responder(self.arquivo, chave, valores, "pessoa")

    def respostas(self) -> dict[str, list[str]]:
        _, linhas = setup.respostas(self.arquivo)
        return {c[0]: [v.strip() for v in c[1].split(";")] for c in linhas}


class TestRegras(_Projeto):
    """Critério 1."""

    def test_cada_regra_tem_caso_verdadeiro_e_falso(self):
        self.assertEqual(set(_CASOS), {r["nome"] for r in self.cat["regras"]})
        forca = {r["nome"]: r["forca"] for r in self.cat["regras"]}
        for nome, (verdadeiro, falso) in _CASOS.items():
            with self.subTest(regra=nome):
                self.gravar(verdadeiro)
                self.assertIn(nome, self.regras()[forca[nome]])
                self.gravar(falso)
                self.assertNotIn(nome, sum(self.regras().values(), []))

    def test_combinacao_devolve_exatamente_as_que_valem(self):
        self.gravar({"estagio": ["producao"], "quem-mantem": ["time"], "dados": ["pagamento"],
                     "exposicao": ["interno"], "custo-do-erro": ["irreversivel"]})
        self.assertEqual(self.regras(), {
            "entra": ["test-with-change", "reversible-migration", "pinned-dependencies", "change-through-pr",
                      "no-personal-data-in-logs", "confirm-destructive-action", "no-literal-secret"],
            "sugerida": ["decision-record", "no-swallowed-errors", "no-destructive-sql"],
        })

    def test_em_aberto_fica_de_fora_e_outro_nao_casa(self):
        self.gravar({"estagio": ["mvp"], "dados": ["outro: prontuário"]})
        nomes = sum(self.regras().values(), [])
        self.assertIn("test-with-change", nomes)
        self.assertNotIn("pinned-dependencies", nomes)  # depende do horizonte, que falta
        self.assertNotIn("no-literal-secret", nomes)    # Outro não está em lista alguma

    def test_item_sem_vale_quando_e_com_premissas(self):
        self.gravar({"estagio": ["producao"]})
        item = next(r for r in interview.regras(self.arquivo)["entra"] if r["nome"] == "pinned-dependencies")
        self.assertNotIn("vale_quando", item)
        self.assertEqual(item["premissas"], ["estagio"])  # o horizonte não tem resposta
        self.assertIn("evita", item)

    def test_avaliar_tem_tres_valores(self):
        condicao = {"todos": [{"estagio": ["mvp"]}, {"exposicao": ["publico"]}]}
        self.assertIsNone(catalog.avaliar(condicao, {"estagio": ["mvp"]}, self.cat))
        self.assertFalse(catalog.avaliar(condicao, {"estagio": ["producao"]}, self.cat))
        self.assertTrue(catalog.avaliar(condicao, {"estagio": ["mvp"], "exposicao": ["publico"]}, self.cat))
        self.assertTrue(catalog.avaliar({"nao": {"estagio": ["mvp"]}}, {"estagio": ["producao"]}, self.cat))


class TestCobertura(unittest.TestCase):
    """Critério 2."""

    def test_toda_faceta_decide_regra_e_toda_regra_tem_evita(self):
        cat = catalog.carregar()
        citadas = {f for r in cat["regras"] for f in catalog.citadas(r["vale_quando"])}
        for faceta in cat["facetas"]:
            with self.subTest(faceta=faceta["chave"]):
                self.assertIn(faceta["chave"], citadas)
        for regra in cat["regras"]:
            with self.subTest(regra=regra["nome"]):
                self.assertTrue(regra["evita"].strip())


class TestPropostas(unittest.TestCase):
    """Critério 3."""

    def setUp(self):
        self.cat = catalog.carregar()
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz = Path(self._tmp.name).resolve()

    def test_guardrail_nega_o_proibido_e_libera_o_permitido(self):
        guardrails = [r for r in self.cat["regras"] if r["tipo"] == "guardrail"]
        self.assertTrue(guardrails)
        for regra in guardrails:
            with self.subTest(regra=regra["nome"]):
                p = regra["proposta"]
                guardrail._provar(p["regra"], p["proibido"], p["permitido"])

    def test_guideline_com_paths_e_aceita_aguardando(self):
        com_paths = [r for r in self.cat["regras"] if r["tipo"] == "guideline" and r["proposta"].get("paths")]
        self.assertTrue(com_paths)
        for regra in com_paths:
            with self.subTest(regra=regra["nome"]):
                p = regra["proposta"]
                alvo = rules.criar_guideline(self.raiz, regra["nome"], p["descricao"], p["paths"], p["corpo"],
                                             aguardando=True)
                self.assertTrue(Path(alvo).is_file())


def _cat_sintetico() -> dict:
    """Catálogo mínimo: a faceta `b` só decide uma regra que `a` pode decidir sozinha."""
    cat = copy.deepcopy(catalog.carregar())
    opcoes = [{"id": "x", "texto": "X"}, {"id": "y", "texto": "Y"}]
    cat["facetas"] = [
        {"chave": "a", "pergunta": "A?", "varias": False, "opcoes": opcoes},
        {"chave": "b", "pergunta": "B?", "varias": False, "quando": {"a": ["x"]}, "opcoes": opcoes},
        {"chave": "c", "pergunta": "C?", "varias": False, "opcoes": opcoes},
    ]
    cat["implica"] = []
    cat["regras"] = [
        {"nome": "r-ab", "tipo": "guideline", "desde": 1, "forca": "entra",
         "vale_quando": {"algum": [{"a": ["y"]}, {"b": ["y"]}]}, "evita": "E.",
         "proposta": {"descricao": "D.", "corpo": "C."}},
        {"nome": "r-c", "tipo": "guideline", "desde": 1, "forca": "sugerida",
         "vale_quando": {"c": ["x"]}, "evita": "E.", "proposta": {"descricao": "D.", "corpo": "C."}},
    ]
    catalog.validar(cat)
    return cat


class TestQuandoPerguntar(_Projeto):
    """Critério 4."""

    def chaves(self, cat):
        vistas = []
        while (p := interview.proxima(self.arquivo, cat=cat)).get("chave") in {f["chave"] for f in cat["facetas"]}:
            vistas.append(p["chave"])
            interview.responder(self.arquivo, p["chave"], [p["opcoes"][-1]["id"]], "pessoa", cat=cat)
        return vistas

    def test_faceta_com_quando_falsa_nao_se_pergunta(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("medida-de-sucesso", ["taxa-de-conversao"])
        self.responder("estagio", ["producao"])
        self.assertNotEqual(interview.proxima(self.arquivo)["chave"], "horizonte")

    def test_faceta_que_nao_decide_regra_em_aberto_nao_se_pergunta(self):
        cat = _cat_sintetico()
        interview.responder(self.arquivo, "objetivo", ["vender-ou-captar"], "pessoa", cat=cat)
        interview.responder(self.arquivo, "medida-de-sucesso", ["taxa-de-conversao"], "pessoa", cat=cat)
        # `a: y` decide `r-ab`; `b` deixa de valer e não decide nada em aberto.
        self.assertEqual(self.chaves(cat), ["a", "c"])


class TestTamanho(_Projeto):
    """Critério 5."""

    def percorrer(self, estagio: str) -> int:
        contadas = 0
        while True:
            p = interview.proxima(self.arquivo)
            if p.get("fim") or "ciclo" in p:
                return contadas
            contadas += 1
            if p["chave"] == "estagio":
                escolha = [estagio]
            elif p["chave"] == "qualidades":
                escolha = [o["id"] for o in p["opcoes"]][:p["max"]]
            elif p["chave"] == "dados":
                escolha = ["nenhum"]
            else:
                escolha = [p["opcoes"][0]["id"]]
            self.responder(p["chave"], escolha)

    def test_ate_12_perguntas(self):
        self.assertLessEqual(self.percorrer("mvp"), 12)

    def test_producao_tem_ate_11(self):
        self.assertLessEqual(self.percorrer("producao"), 11)

    def test_cada_faceta_tem_ate_4_opcoes(self):
        for faceta in self.cat["facetas"]:
            with self.subTest(faceta=faceta["chave"]):
                self.assertLessEqual(len(faceta["opcoes"]), catalog.MAX_OPCOES)


class TestImplicitas(_Projeto):
    """Critério 6."""

    def test_faceta_regrava_implicitas_e_tira_das_candidatas(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("medida-de-sucesso", ["taxa-de-conversao"])
        self.responder("dados", ["pessoais"])
        self.assertEqual(self.respostas()["implicitas"], ["privacidade", "seguranca"])
        self.responder("dados", ["pagamento"])
        self.assertEqual(self.respostas()["implicitas"], ["seguranca", "dados-corretos"])
        while (p := interview.proxima(self.arquivo))["chave"] != "qualidades":
            self.responder(p["chave"], [p["opcoes"][0]["id"]])
        oferecidas = {o["id"] for o in p["opcoes"]} | {o["id"] for o in p["lista"]}
        self.assertFalse(oferecidas & {"seguranca", "dados-corretos"})
        with self.assertRaises(ValueError):
            self.responder("qualidades", ["seguranca"])

    def test_implicita_ja_marcada_apaga_qualidades(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("medida-de-sucesso", ["taxa-de-conversao"])
        while (p := interview.proxima(self.arquivo))["chave"] != "qualidades":
            self.responder(p["chave"], ["nenhum"] if p["chave"] == "dados" else [p["opcoes"][0]["id"]])
        self.responder("qualidades", ["seguranca", "ficar-no-ar"])
        self.responder("dados", ["credenciais"])
        respostas = self.respostas()
        self.assertNotIn("qualidades", respostas)
        self.assertFalse([k for k in respostas if k.startswith("troca-") or k == "outras-consideradas"])

    def test_resposta_que_deixou_de_valer_se_apaga(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("medida-de-sucesso", ["taxa-de-conversao"])
        self.responder("estagio", ["mvp"])
        self.responder("horizonte", ["anos"])
        self.responder("estagio", ["producao"])
        self.assertNotIn("horizonte", self.respostas())


class TestRecusas(unittest.TestCase):
    """Critério 7."""

    def setUp(self):
        self.base = catalog.carregar()

    def regra(self, cat, nome):
        return next(r for r in cat["regras"] if r["nome"] == nome)

    def test_recusas_nomeiam_a_regra(self):
        casos = {
            "condição malformada": ("test-with-change", lambda r: r.update(
                vale_quando={"estagio": ["mvp"], "dados": ["pessoais"]})),
            "faceta desconhecida": ("test-with-change", lambda r: r.update(vale_quando={"orcamento": ["alto"]})),
            "opção fora da faceta": ("test-with-change", lambda r: r.update(vale_quando={"estagio": ["beta"]})),
            "força fora": ("test-with-change", lambda r: r.update(forca="obrigatoria")),
            "guardrail sem o par": ("no-literal-secret", lambda r: r["proposta"].pop("permitido")),
        }
        for caso, (nome, mudar) in casos.items():
            with self.subTest(caso=caso):
                cat = copy.deepcopy(self.base)
                mudar(self.regra(cat, nome))
                with self.assertRaises(ValueError) as erro:
                    catalog.validar(cat)
                self.assertIn(nome, str(erro.exception))


class TestComandos(unittest.TestCase):
    """Critérios 1, 8 e 9, pelo `dc.py` do pacote, num projeto descartável."""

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

    def resposta(self, chave, valores):
        r = self.dc("interview-answer", entrada=json.dumps({"chave": chave, "valores": valores, "origem": "pessoa"}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def registrar(self, **dados):
        return self.dc("setup-registrar", entrada=json.dumps(dados))

    def test_interview_rules(self):
        self.resposta("objetivo", ["vender-ou-captar"])
        self.resposta("custo-do-erro", ["irreversivel"])
        r = self.dc("interview-rules")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        saida = json.loads(r.stdout)
        self.assertEqual([i["nome"] for i in saida["entra"]], ["confirm-destructive-action"])
        self.assertEqual([i["nome"] for i in saida["sugerida"]], ["no-swallowed-errors", "no-destructive-sql"])
        self.assertEqual(saida["entra"][0]["premissas"], ["custo-do-erro"])

    def test_setup_registrar_com_premissas(self):
        base = {"tipo": "guideline", "resultado": "aceita", "detalhe": ".claude/rules/x.md"}
        self.assertNotEqual(self.registrar(chave="a", origem="catálogo", **base).returncode, 0)
        self.assertNotEqual(self.registrar(chave="b", origem="gerada", premissas=["dados"],
                                           **{**base, "tipo": "guardrail"}).returncode, 0)
        r = self.registrar(chave="test-with-change", origem="catálogo", premissas=["estagio"], **base)
        self.assertEqual(r.returncode, 0, r.stdout)
        r = self.registrar(chave="prontuario-cifrado", origem="gerada", premissas=["dados"], **base)
        self.assertEqual(r.returncode, 0, r.stdout)
        r = self.dc("setup-lint")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_catalog_seen(self):
        r = self.dc("catalog-seen")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        versao, _ = setup.respostas(self.arquivo)
        self.assertEqual(versao, catalog.carregar()["versao"])


class TestPacote(unittest.TestCase):
    """Critério 10."""

    def test_pacote_sem_nome_de_projeto(self):
        self.assertEqual(empacotar.verificar(_PACOTE), [])


class TestSkillSetup(unittest.TestCase):
    """Critério 11."""

    def test_mudar_resposta_regrava_o_perfil_quando_o_objetivo_muda(self):
        texto = _SKILL_SETUP.read_text(encoding="utf-8")
        inicio = texto.index("Mudar uma resposta")
        trecho = texto[inicio:inicio + 1500]
        self.assertIn("setup-perfil", trecho)
        self.assertIn("objetivo", trecho)


class TestRevisao(_Projeto):
    """Critério 12."""

    def test_revisao_mostra_o_texto_da_opcao(self):
        self.responder("objetivo", ["vender-ou-captar"])
        self.responder("medida-de-sucesso", ["outro: pedidos por semana"])
        self.responder("estagio", ["producao"])
        texto, _ = interview.revisar(self.arquivo, [], self.projeto)
        respostas = texto.split("## Respostas", 1)[1].split("\n## ", 1)[0]
        estagio = next(o["texto"] for f in self.cat["facetas"] if f["chave"] == "estagio"
                       for o in f["opcoes"] if o["id"] == "producao")
        objetivo = next(o["texto"] for p in self.cat["perguntas"] if p.get("chave") == "objetivo"
                        for o in p["opcoes"] if o["id"] == "vender-ou-captar")
        self.assertIn(estagio, respostas)
        self.assertIn(objetivo, respostas)
        self.assertIn("outro: pedidos por semana", respostas)
        self.assertNotIn("producao (", respostas)

    def test_proposta_em_objeto_sai_campo_a_campo(self):
        """L-07: a proposta que chega como objeto não aparece como dict do Python."""
        self.responder("objetivo", ["vender-ou-captar"])
        itens = [
            {"nome": "conversao", "tipo": "princípio", "origem": "gerada", "premissas": ["objetivo"],
             "proposta": {"enunciado": "A página existe para converter.", "teste": "Diz o passo do funil."}},
            {"nome": "no-literal-secret", "tipo": "guardrail", "origem": "catálogo", "premissas": ["objetivo"],
             "proposta": {"regra": {"nome": "no-literal-secret", "mensagem": "Chave recusada."},
                          "paths": ["src/**/*.ts", "**/package.json"], "corpo": "# Título\n\nCorpo."}},
        ]
        texto, problemas = interview.revisar(self.arquivo, itens, self.projeto)
        self.assertEqual(problemas, [])
        self.assertNotIn("{'", texto)
        self.assertIn("  - **enunciado:** A página existe para converter.", texto)
        self.assertIn("    - **mensagem:** Chave recusada.", texto)
        self.assertIn("  - **paths:** `src/**/*.ts`; `**/package.json`", texto)
        self.assertIn("  - **corpo:**\n\n    # Título\n\n    Corpo.", texto)

    def test_proposta_em_texto_fica_como_esta(self):
        self.responder("objetivo", ["vender-ou-captar"])
        itens = [{"nome": "x", "tipo": "princípio", "origem": "pessoa", "proposta": "Frase curta."}]
        texto, _ = interview.revisar(self.arquivo, itens, self.projeto)
        self.assertIn("- **Proposta:** Frase curta.", texto)


if __name__ == "__main__":
    unittest.main()
