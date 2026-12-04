#!/usr/bin/env python3
"""Catálogo do onboarding da norma — plano 0027, unidade 01.

Lê `catalog/universal.json`, na pasta compartilhada, e valida o formato: campo desconhecido ou
ausente recusa com `ValueError` que nomeia o campo (`D-02`). Nada aqui cita projeto algum (`R-08`).

Unidade 03: facetas, implícitas e regras, e a avaliação de condição com três valores — verdadeira,
falsa e em aberto (`None`, quando falta a resposta de que a condição depende).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

CAMINHO = Path(__file__).resolve().parent.parent / "catalog" / "universal.json"
MAX_OPCOES = 4  # R-04

_RAIZ = ("versao", "perguntas", "facetas", "qualidades", "implica", "regras")
_LISTAS = ("perguntas", "facetas", "qualidades", "implica", "regras")
_NOMES_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
_RESERVADAS = ("objetivo", "medida-de-sucesso", "qualidades", "outras-consideradas", "implicitas")
FORCAS = ("entra", "sugerida")
TIPOS_DE_REGRA = ("guideline", "guardrail")


def _campos(objeto, esperados: tuple[str, ...], onde: str, opcionais: tuple[str, ...] = ()) -> None:
    """Recusa `objeto` que não é dict, com campo desconhecido ou sem um dos `esperados`."""
    if not isinstance(objeto, dict):
        raise ValueError(f"{onde}: esperado um objeto")
    for campo in objeto:
        if campo not in esperados and campo not in opcionais:
            raise ValueError(f"{onde}: campo desconhecido '{campo}'")
    for campo in esperados:
        if campo not in objeto:
            raise ValueError(f"{onde}: campo '{campo}' ausente")


def _opcoes(lista, onde: str) -> None:
    if not isinstance(lista, list):
        raise ValueError(f"{onde}: esperada uma lista")
    if len(lista) > MAX_OPCOES:
        raise ValueError(f"{onde}: {len(lista)} opções, o máximo é {MAX_OPCOES}")
    for i, opcao in enumerate(lista):
        _campos(opcao, ("id", "texto"), f"{onde}[{i}]", ("descricao",))
        if "descricao" in opcao:
            _texto(opcao["descricao"], f"{onde}[{i}].descricao")


def _pergunta(pergunta, i: int) -> None:
    onde = f"perguntas[{i}]"
    if not isinstance(pergunta, dict):
        raise ValueError(f"{onde}: esperado um objeto")
    variante = "opcoes" if "opcoes" in pergunta else "opcoes_por"
    _campos(pergunta, ("chave", "pergunta", variante), onde)
    if variante == "opcoes":
        _opcoes(pergunta["opcoes"], f"{onde}.opcoes")
        return
    por = pergunta["opcoes_por"]
    _campos(por, ("objetivo",), f"{onde}.opcoes_por")
    if not isinstance(por["objetivo"], dict):
        raise ValueError(f"{onde}.opcoes_por.objetivo: esperado um objeto")
    for objetivo, opcoes in por["objetivo"].items():
        _opcoes(opcoes, f"{onde}.opcoes_por.objetivo.{objetivo}")


def _qualidade(qualidade, i: int) -> None:
    onde = f"qualidades[{i}]"
    _campos(qualidade, ("id", "texto", "objetivos"), onde, ("descricao",))
    if "descricao" in qualidade:
        _texto(qualidade["descricao"], f"{onde}.descricao")
    objetivos = qualidade["objetivos"]
    if not isinstance(objetivos, dict) or not all(isinstance(p, int) for p in objetivos.values()):
        raise ValueError(f"{onde}.objetivos: esperado {{objetivo: posição}}")


def _texto(valor, onde: str) -> None:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{onde}: esperado texto não vazio")


def _condicao(no, facetas: dict[str, set[str]], onde: str) -> None:
    """Folha `{faceta: [ids]}` ou nó `todos`, `algum` e `nao`; recusa o que foge disso, citando `onde`."""
    if not isinstance(no, dict) or len(no) != 1:
        raise ValueError(f"{onde}: condição malformada, esperado um objeto com uma chave só: {no!r}")
    (chave, valor), = no.items()
    if chave in ("todos", "algum"):
        if not isinstance(valor, list) or not valor:
            raise ValueError(f"{onde}: '{chave}' precisa de uma lista não vazia")
        for filho in valor:
            _condicao(filho, facetas, onde)
    elif chave == "nao":
        _condicao(valor, facetas, onde)
    else:
        if chave not in facetas:
            raise ValueError(f"{onde}: faceta desconhecida na condição: {chave!r}")
        if not isinstance(valor, list) or not valor or not all(isinstance(i, str) for i in valor):
            raise ValueError(f"{onde}: '{chave}' precisa de uma lista não vazia de opções")
        for opcao in valor:
            if opcao not in facetas[chave]:
                raise ValueError(f"{onde}: opção {opcao!r} não é da faceta '{chave}'")


def _faceta(faceta, i: int, vistas: dict[str, set[str]]) -> None:
    onde = f"facetas[{i}]"
    _campos(faceta, ("chave", "pergunta", "varias", "opcoes"), onde, ("quando",))
    chave = faceta["chave"]
    if not isinstance(chave, str) or not _NOMES_RE.match(chave) or chave in _RESERVADAS or chave.startswith("troca-"):
        raise ValueError(f"{onde}.chave: nome inválido ou reservado: {chave!r}")
    if chave in vistas:
        raise ValueError(f"{onde}.chave: faceta repetida: {chave!r}")
    _texto(faceta["pergunta"], f"{onde}.pergunta")
    if not isinstance(faceta["varias"], bool):
        raise ValueError(f"{onde}.varias: esperado verdadeiro ou falso")
    _opcoes(faceta["opcoes"], f"{onde}.opcoes")
    if not faceta["opcoes"]:
        raise ValueError(f"{onde}.opcoes: a faceta precisa de ao menos uma opção")
    if "quando" in faceta:
        _condicao(faceta["quando"], vistas, f"{onde}.quando")  # só facetas anteriores
    vistas[chave] = {o["id"] for o in faceta["opcoes"]}


def _implica(entrada, i: int, facetas: dict[str, set[str]], qualidades: set[str]) -> None:
    onde = f"implica[{i}]"
    _campos(entrada, ("quando", "qualidades"), onde)
    _condicao(entrada["quando"], facetas, f"{onde}.quando")
    lista = entrada["qualidades"]
    if not isinstance(lista, list) or not lista:
        raise ValueError(f"{onde}.qualidades: esperada uma lista não vazia")
    for q in lista:
        if q not in qualidades:
            raise ValueError(f"{onde}.qualidades: qualidade desconhecida: {q!r}")


def _proposta(tipo: str, proposta, onde: str) -> None:
    if tipo == "guideline":
        _campos(proposta, ("descricao", "corpo"), onde, ("paths",))
        _texto(proposta["descricao"], f"{onde}.descricao")
        _texto(proposta["corpo"], f"{onde}.corpo")
        paths = proposta.get("paths", [])
        if not isinstance(paths, list) or not all(isinstance(p, str) and p for p in paths):
            raise ValueError(f"{onde}.paths: esperada uma lista de textos")
        return
    _campos(proposta, ("regra", "proibido", "permitido"), onde)
    _campos(proposta["regra"], ("nome", "ferramenta", "detector", "mensagem"), f"{onde}.regra")
    for campo in ("proibido", "permitido"):
        _campos(proposta[campo], ("tool_name", "tool_input"), f"{onde}.{campo}")


def _como_conferir(valor, onde: str) -> None:
    """`{paths, viola}`: `viola` é regex válido e `paths` não pega o repositório inteiro."""
    _campos(valor, ("paths", "viola"), onde)
    paths = valor["paths"]
    if not isinstance(paths, list) or not paths or not all(isinstance(p, str) and p for p in paths):
        raise ValueError(f"{onde}.paths: esperada uma lista não vazia de textos")
    for padrao in paths:
        if padrao in ("**", "**/*"):
            raise ValueError(f"{onde}.paths: {padrao!r} pega o repositório inteiro")
    _texto(valor["viola"], f"{onde}.viola")
    try:
        re.compile(valor["viola"], re.MULTILINE)
    except re.error as erro:
        raise ValueError(f"{onde}.viola: regex inválido: {erro}") from erro


def _regra(regra, i: int, facetas: dict[str, set[str]], vistas: set[str]) -> None:
    if isinstance(regra, dict) and isinstance(regra.get("nome"), str):
        onde = f"regra {regra['nome']!r}"
    else:
        onde = f"regras[{i}]"
    _campos(regra, ("nome", "tipo", "desde", "forca", "vale_quando", "evita", "proposta"), onde,
            ("como_conferir",))
    nome = regra["nome"]
    if not _NOMES_RE.match(nome):
        raise ValueError(f"{onde}: nome fora de kebab-case ASCII")
    if nome in vistas:
        raise ValueError(f"{onde}: nome repetido")
    vistas.add(nome)
    if regra["tipo"] not in TIPOS_DE_REGRA:
        raise ValueError(f"{onde}: tipo fora de {TIPOS_DE_REGRA}: {regra['tipo']!r}")
    if not isinstance(regra["desde"], int) or isinstance(regra["desde"], bool):
        raise ValueError(f"{onde}: 'desde' precisa ser inteiro")
    if regra["forca"] not in FORCAS:
        raise ValueError(f"{onde}: força fora de {FORCAS}: {regra['forca']!r}")
    _condicao(regra["vale_quando"], facetas, f"{onde}.vale_quando")
    _texto(regra["evita"], f"{onde}.evita")
    _proposta(regra["tipo"], regra["proposta"], f"{onde}.proposta")
    if regra["tipo"] == "guardrail" and regra["proposta"]["regra"]["nome"] != nome:
        raise ValueError(f"{onde}.proposta.regra.nome: precisa ser o nome da regra")
    if "como_conferir" in regra:
        _como_conferir(regra["como_conferir"], f"{onde}.como_conferir")


def citadas(condicao) -> list[str]:
    """As facetas que a condição cita, na ordem em que aparecem, sem repetir."""
    achadas: list[str] = []
    (chave, valor), = condicao.items()
    if chave in ("todos", "algum"):
        filhos = valor
    elif chave == "nao":
        filhos = [valor]
    else:
        return [chave]
    for filho in filhos:
        for faceta in citadas(filho):
            if faceta not in achadas:
                achadas.append(faceta)
    return achadas


def avaliar(condicao: dict, respostas: dict[str, list[str]], cat: dict) -> bool | None:
    """Verdadeira, falsa ou em aberto (`None`) para `respostas` `{faceta: [valores]}`.

    Folha sem resposta é em aberto, salvo se a `quando` da faceta é falsa: a pergunta não vale, e
    por isso a folha é falsa. Resposta `outro:` não está em lista alguma. `todos` e `algum` seguem
    a lógica de três valores: um falso decide `todos`, um verdadeiro decide `algum`.
    """
    (chave, valor), = condicao.items()
    if chave in ("todos", "algum"):
        resultados = [avaliar(filho, respostas, cat) for filho in valor]
        decisivo = chave == "algum"
        if decisivo in resultados:
            return decisivo
        return None if None in resultados else not decisivo
    if chave == "nao":
        interno = avaliar(valor, respostas, cat)
        return None if interno is None else not interno
    valores = respostas.get(chave)
    if valores is None:
        faceta = next(f for f in cat["facetas"] if f["chave"] == chave)
        if "quando" in faceta and avaliar(faceta["quando"], respostas, cat) is False:
            return False
        return None
    return any(v in valor for v in valores)


def validar(catalogo) -> None:
    """`ValueError` com o nome do campo se o catálogo foge do formato."""
    _campos(catalogo, _RAIZ, "catálogo")
    if not isinstance(catalogo["versao"], int) or isinstance(catalogo["versao"], bool):
        raise ValueError("catálogo: campo 'versao' precisa ser inteiro")
    for campo in _LISTAS:
        if not isinstance(catalogo[campo], list):
            raise ValueError(f"catálogo: campo '{campo}' precisa ser lista")
    for i, pergunta in enumerate(catalogo["perguntas"]):
        _pergunta(pergunta, i)
    for i, qualidade in enumerate(catalogo["qualidades"]):
        _qualidade(qualidade, i)
    facetas: dict[str, set[str]] = {}
    for i, faceta in enumerate(catalogo["facetas"]):
        _faceta(faceta, i, facetas)
    qualidades = {q["id"] for q in catalogo["qualidades"]}
    for i, entrada in enumerate(catalogo["implica"]):
        _implica(entrada, i, facetas, qualidades)
    nomes: set[str] = set()
    for i, regra in enumerate(catalogo["regras"]):
        _regra(regra, i, facetas, nomes)


def carregar(caminho: Path | str | None = None) -> dict:
    """Lê e valida o catálogo; sem `caminho`, o `universal.json` da pasta compartilhada."""
    arquivo = Path(caminho) if caminho else CAMINHO
    try:
        catalogo = json.loads(arquivo.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        raise ValueError(f"catálogo {arquivo} malformado — JSON inválido: {erro}") from erro
    validar(catalogo)
    return catalogo
