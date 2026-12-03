#!/usr/bin/env python3
"""Motor da entrevista do onboarding — plano 0027, unidade 01.

Não pergunta nada: diz qual é a próxima pergunta (`proxima`), grava a resposta em `## Respostas` do
`setup.md` com os apagamentos que ela implica (`responder`) e monta a tela de revisão (`revisar`).
Quem conversa com a pessoa é a skill; aqui fica o que é determinístico.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date
from itertools import combinations
from pathlib import Path

import catalog
import rules
import setup

MAX_QUALIDADES = 3
MOSTRADAS = 4  # R-04
_PREFIXO_OUTRO = "outro:"
_ORDEM = {"objetivo": 0, "medida-de-sucesso": 1, "qualidades": 2, "outras-consideradas": 3}
_ORDEM_REVISAO = (
    ("Princípios", ("princípio",)),
    ("Foundation", ("padrão de código", "recurso")),
    ("Guidelines", ("guideline",)),
    ("Guardrails", ("guardrail",)),
)


def _slug(texto: str) -> str:
    ascii_ = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")


def _outro(valor: str) -> str | None:
    """O texto livre de `outro: <texto>`, ou `None` se o valor não é Outro."""
    if valor.casefold().startswith(_PREFIXO_OUTRO):
        return valor[len(_PREFIXO_OUTRO):].strip()
    return None


def _ler(arquivo: Path) -> dict[str, dict]:
    """`{chave: {valores, origem, data}}` de `## Respostas`."""
    _, linhas = setup.respostas(arquivo)
    return {
        c[0]: {"valores": [v.strip() for v in c[1].split(";") if v.strip()], "origem": c[2], "data": c[3]}
        for c in linhas if len(c) == 4
    }


def _gravar(arquivo: Path, dados: dict[str, dict], versao: int) -> None:
    ordem = sorted(dados, key=lambda k: _ORDEM.get(k, 4))  # estável: trocas na ordem em que entraram
    setup.gravar_respostas(
        arquivo, versao, [(k, dados[k]["valores"], dados[k]["origem"], dados[k]["data"]) for k in ordem]
    )


def _qualidades(dados: dict[str, dict], cat: dict) -> list[tuple[str, str]]:
    """`[(id, texto)]` das qualidades respondidas; a do Outro entra pelo slug."""
    textos = {q["id"]: q["texto"] for q in cat["qualidades"]}
    saida = []
    for valor in dados.get("qualidades", {}).get("valores", []):
        livre = _outro(valor)
        if livre is None:
            saida.append((valor, textos.get(valor, valor)))
        else:
            saida.append((_slug(livre), livre))
    return saida


def _pares(qualidades: list[tuple[str, str]]) -> list[tuple[str, str]]:
    return list(combinations(sorted(q[0] for q in qualidades), 2))


def _chave_troca(a: str, b: str) -> str:
    return f"troca-{a}-{b}"


def _ciclo(dados: dict[str, dict], cat: dict) -> list[str] | None:
    """Um ciclo `[a, b, …, a]` nas trocas respondidas (vencedor vence perdedor), ou `None`."""
    vence: dict[str, list[str]] = {}
    for a, b in _pares(_qualidades(dados, cat)):
        valores = dados.get(_chave_troca(a, b), {}).get("valores", [])
        if len(valores) == 1 and valores[0] in (a, b):
            ganha, perde = (a, b) if valores[0] == a else (b, a)
            vence.setdefault(ganha, []).append(perde)

    estado: dict[str, int] = {}
    caminho: list[str] = []

    def visitar(no: str) -> list[str] | None:
        estado[no] = 1
        caminho.append(no)
        for proximo in vence.get(no, []):
            if estado.get(proximo) == 1:
                return caminho[caminho.index(proximo):] + [proximo]
            if proximo not in estado:
                achado = visitar(proximo)
                if achado:
                    return achado
        caminho.pop()
        estado[no] = 2
        return None

    for no in sorted(vence):
        if no not in estado:
            achado = visitar(no)
            if achado:
                return achado
    return None


def _pergunta(cat: dict, chave: str) -> dict:
    return next(p for p in cat["perguntas"] if p["chave"] == chave)


def _objetivo_do_catalogo(dados: dict[str, dict]) -> str | None:
    """O id do objetivo, ou `None` se ainda não respondeu ou respondeu Outro."""
    valores = dados.get("objetivo", {}).get("valores", [])
    return valores[0] if valores and _outro(valores[0]) is None else None


def _candidatas(cat: dict, objetivo: str | None) -> list[dict]:
    if objetivo is None:
        return []
    achadas = [(q["objetivos"][objetivo], q) for q in cat["qualidades"] if objetivo in q["objetivos"]]
    return [q for _, q in sorted(achadas, key=lambda par: par[0])][:MOSTRADAS]


def proxima(arquivo: Path, so_objetivo: bool = False, cat: dict | None = None) -> dict:
    """A próxima pergunta `{chave, pergunta, varias, max, opcoes}`, `{"ciclo": [...]}` ou `{"fim": true}`."""
    cat = cat or catalog.carregar()
    dados = _ler(arquivo)
    objetivo = _objetivo_do_catalogo(dados)

    if "objetivo" not in dados:
        p = _pergunta(cat, "objetivo")
        return {"chave": "objetivo", "pergunta": p["pergunta"], "varias": False, "max": 1,
                "opcoes": p["opcoes"]}
    if "medida-de-sucesso" not in dados:
        p = _pergunta(cat, "medida-de-sucesso")
        opcoes = p["opcoes_por"]["objetivo"].get(objetivo, []) if objetivo else []
        return {"chave": "medida-de-sucesso", "pergunta": p["pergunta"], "varias": False, "max": 1,
                "opcoes": opcoes}
    if so_objetivo:
        return {"fim": True}
    if "qualidades" not in dados:
        p = _pergunta(cat, "qualidades")
        return {"chave": "qualidades", "pergunta": p["pergunta"], "varias": True, "max": MAX_QUALIDADES,
                "opcoes": [{"id": q["id"], "texto": q["texto"]} for q in _candidatas(cat, objetivo)],
                "lista": [{"id": q["id"], "texto": q["texto"]} for q in cat["qualidades"]]}

    qualidades = _qualidades(dados, cat)
    ciclo = _ciclo(dados, cat)
    if ciclo:
        return {"ciclo": ciclo}
    textos = dict(qualidades)
    for a, b in _pares(qualidades):
        chave = _chave_troca(a, b)
        if chave not in dados:
            p = _pergunta(cat, "troca")
            return {"chave": chave, "pergunta": p["pergunta"].format(a=textos[a], b=textos[b]),
                    "varias": False, "max": 1,
                    "opcoes": [{"id": a, "texto": textos[a]}, {"id": b, "texto": textos[b]}]}
    return {"fim": True}


def _limpar_valor(valor) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError("resposta vazia")
    valor = " ".join(valor.split())
    livre = _outro(valor)
    if livre is None:
        return valor
    if not livre:
        raise ValueError("resposta vazia: 'outro:' sem texto")
    return f"{_PREFIXO_OUTRO} {livre.replace(';', ',')}"


def _validar(chave: str, valores: list[str], dados: dict[str, dict], cat: dict) -> None:
    """`ValueError` se a chave ou a opção não existe, ou a resposta não cabe — antes de escrever."""
    def ids(opcoes):
        return {o["id"] for o in opcoes}

    if chave == "objetivo":
        validos, limite = ids(_pergunta(cat, "objetivo")["opcoes"]), 1
    elif chave == "medida-de-sucesso":
        objetivo = _objetivo_do_catalogo(dados)
        if "objetivo" not in dados:
            raise ValueError("responda o objetivo antes da medida de sucesso")
        validos = ids(_pergunta(cat, "medida-de-sucesso")["opcoes_por"]["objetivo"].get(objetivo, []))
        limite = 1
    elif chave == "qualidades":
        validos, limite = {q["id"] for q in cat["qualidades"]}, MAX_QUALIDADES
    elif chave.startswith("troca-"):
        qualidades = _qualidades(dados, cat)
        if not qualidades:
            raise ValueError("responda as qualidades antes das trocas")
        pares = {_chave_troca(a, b): (a, b) for a, b in _pares(qualidades)}
        if chave not in pares:
            raise ValueError(f"chave desconhecida: {chave!r}")
        validos, limite = set(pares[chave]), 1
    else:
        raise ValueError(f"chave desconhecida: {chave!r}")

    if not valores:
        raise ValueError("resposta vazia")
    if len(valores) > limite:
        raise ValueError(f"{chave}: {len(valores)} valores, o máximo é {limite}")
    if len(set(valores)) != len(valores):
        raise ValueError(f"{chave}: valor repetido")
    for valor in valores:
        livre = _outro(valor)
        if livre is None:
            if valor not in validos:
                raise ValueError(f"{chave}: opção desconhecida: {valor!r}")
        elif chave == "qualidades" and not _slug(livre):
            raise ValueError(f"qualidades: o Outro precisa de letras ou números: {valor!r}")


def responder(arquivo: Path, chave: str, valores: list[str], origem: str,
              consideradas: list[str] | None = None, cat: dict | None = None) -> list[str] | None:
    """Grava a resposta, trocando a anterior da mesma chave. Devolve o ciclo das trocas, se houve um.

    `ValueError` — sem escrever — para chave ou opção desconhecida, resposta vazia, mais de três
    qualidades ou origem fora de `setup.ORIGENS_RESPOSTA`. Trocar o objetivo apaga a medida de
    sucesso; trocar as qualidades apaga as trocas que perderam o par (`D-05`).
    """
    cat = cat or catalog.carregar()
    if origem not in setup.ORIGENS_RESPOSTA:
        raise ValueError(f"origem de resposta fora do vocabulário {setup.ORIGENS_RESPOSTA}: {origem!r}")
    if not isinstance(valores, list):
        raise ValueError("valores precisa ser uma lista")
    valores = [_limpar_valor(v) for v in valores]
    dados = _ler(arquivo)
    _validar(chave, valores, dados, cat)

    hoje = date.today().isoformat()
    anterior = dados.get(chave, {}).get("valores")
    dados[chave] = {"valores": valores, "origem": origem, "data": hoje}

    if chave == "objetivo" and anterior is not None and anterior != valores:
        dados.pop("medida-de-sucesso", None)
    if chave == "qualidades":
        qualidades = _qualidades(dados, cat)
        mantidas = {_chave_troca(a, b) for a, b in _pares(qualidades)}
        for k in [k for k in dados if k.startswith("troca-") and k not in mantidas]:
            del dados[k]
        marcadas = {q[0] for q in qualidades}
        if consideradas is None:
            objetivo = _objetivo_do_catalogo(dados)
            consideradas = [q["id"] for q in _candidatas(cat, objetivo)]
        restantes = [c for c in (" ".join(str(c).split()).replace(";", ",") for c in consideradas)
                     if c and c not in marcadas and _slug(c) not in marcadas]
        if restantes:
            dados["outras-consideradas"] = {"valores": restantes, "origem": origem, "data": hoje}
        else:
            dados.pop("outras-consideradas", None)

    _gravar(arquivo, dados, cat["versao"])
    return _ciclo(dados, cat)


def _contar_principios(raiz: Path) -> int:
    dir_rules = Path(raiz) / ".claude" / "rules"
    return sum(
        len(rules._ENUNCIADO_RE.findall(p.read_text(encoding="utf-8")))
        for p in rules._rules_de_principio(dir_rules)
    )


def revisar(arquivo: Path, itens: list[dict], raiz: Path, cat: dict | None = None) -> tuple[str, list[str]]:
    """`(markdown, problemas)`: as respostas e os itens na ordem de gravação (`R-07`).

    Cada item é `{nome, tipo, origem, premissas, evita?, proposta?}`. Com `problemas`, a revisão
    recusa: o chamador sai com `1`.
    """
    cat = cat or catalog.carregar()
    dados = _ler(arquivo)
    problemas: list[str] = []
    for i, item in enumerate(itens):
        for campo in ("nome", "tipo", "origem"):
            if campo not in item:
                raise KeyError(f"item {i} sem '{campo}'")

    ciclo = _ciclo(dados, cat)
    if ciclo:
        problemas.append("trocas em ciclo: " + " > ".join(ciclo))

    for item in itens:
        nome, tipo, origem = item["nome"], item["tipo"], item["origem"]
        premissas = item.get("premissas") or []
        if tipo not in setup.TIPOS:
            problemas.append(f"{nome}: tipo fora do vocabulário: {tipo!r}")
        if not setup._origem_valida(origem):
            problemas.append(f"{nome}: origem fora do vocabulário: {origem!r}")
        if origem in setup.ORIGENS_COM_PREMISSA and not premissas:
            problemas.append(f"{nome}: origem {origem!r} sem premissa (R-06)")
        for premissa in premissas:
            if premissa not in dados:
                problemas.append(f"{nome}: premissa {premissa!r} não está nas respostas (R-06)")
        if origem == "gerada" and tipo == "guardrail":
            problemas.append(f"{nome}: guardrail não pode ser gerado (R-05)")

    novos = sum(1 for item in itens if item["tipo"] == "princípio")
    existentes = _contar_principios(raiz)
    if existentes + novos > rules.TETO_PRINCIPIOS:
        problemas.append(
            f"princípios: {novos} novos e {existentes} que o projeto já tem passam do teto de "
            f"{rules.TETO_PRINCIPIOS} (R-10)"
        )

    saida = ["# Revisão do onboarding", "", "## Respostas", ""]
    saida += [f"- **{k}:** {'; '.join(d['valores'])} ({d['origem']})" for k, d in dados.items()] or ["- nenhuma"]
    for titulo, tipos in _ORDEM_REVISAO:
        do_grupo = [item for item in itens if item["tipo"] in tipos]
        if not do_grupo:
            continue
        saida += ["", f"## {titulo}"]
        for item in do_grupo:
            saida += ["", f"### {item['nome']}", "", f"- **Tipo:** {item['tipo']}",
                      f"- **Origem:** {item['origem']}"]
            premissas = item.get("premissas") or []
            if premissas:
                saida.append("- **Premissas:** " + "; ".join(
                    f"{p} = {'; '.join(dados[p]['valores'])}" if p in dados else p for p in premissas))
            if item.get("evita"):
                saida.append(f"- **Evita:** {item['evita']}")
            if item.get("proposta"):
                saida.append(f"- **Proposta:** {item['proposta']}")
    if problemas:
        saida += ["", "## Problemas", ""] + [f"- {p}" for p in problemas]
    return "\n".join(saida) + "\n", problemas
