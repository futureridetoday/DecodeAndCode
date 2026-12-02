#!/usr/bin/env python3
"""Catálogo do onboarding da norma — plano 0027, unidade 01.

Lê `catalog/universal.json`, na pasta compartilhada, e valida o formato: campo desconhecido ou
ausente recusa com `ValueError` que nomeia o campo (`D-02`). Nada aqui cita projeto algum (`R-08`).
"""

from __future__ import annotations

import json
from pathlib import Path

CAMINHO = Path(__file__).resolve().parent.parent / "catalog" / "universal.json"
MAX_OPCOES = 4  # R-04

_RAIZ = ("versao", "perguntas", "facetas", "qualidades", "implica", "regras")
_LISTAS = ("perguntas", "facetas", "qualidades", "implica", "regras")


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
        _campos(opcao, ("id", "texto"), f"{onde}[{i}]")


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
    _campos(qualidade, ("id", "texto", "objetivos"), onde)
    objetivos = qualidade["objetivos"]
    if not isinstance(objetivos, dict) or not all(isinstance(p, int) for p in objetivos.values()):
        raise ValueError(f"{onde}.objetivos: esperado {{objetivo: posição}}")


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


def carregar(caminho: Path | str | None = None) -> dict:
    """Lê e valida o catálogo; sem `caminho`, o `universal.json` da pasta compartilhada."""
    arquivo = Path(caminho) if caminho else CAMINHO
    try:
        catalogo = json.loads(arquivo.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        raise ValueError(f"catálogo {arquivo} malformado — JSON inválido: {erro}") from erro
    validar(catalogo)
    return catalogo
