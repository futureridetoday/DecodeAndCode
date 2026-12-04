#!/usr/bin/env python3
"""Motor da entrevista do onboarding — plano 0027, unidade 01.

Não pergunta nada: diz qual é a próxima pergunta (`proxima`), grava a resposta em `## Respostas` do
`setup.md` com os apagamentos que ela implica (`responder`) e monta a tela de revisão (`revisar`).
Quem conversa com a pessoa é a skill; aqui fica o que é determinístico.

Unidade 03: o bloco das facetas entre a medida de sucesso e as qualidades, as qualidades implícitas
(`implicitas`), o apagamento da resposta cuja pergunta deixou de valer e as regras do catálogo que
valem para as respostas (`regras`).
"""

from __future__ import annotations

import copy
import json
import re
import subprocess
import unicodedata
from datetime import date
from itertools import combinations
from pathlib import Path

import catalog
import guardrail
import rules
import setup

MAX_QUALIDADES = 3
MOSTRADAS = 4  # R-04
_PREFIXO_OUTRO = "outro:"
_IMPLICITAS = "implicitas"
_ORIGEM_CODIGO = "código"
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


def _ordem(cat: dict) -> dict[str, int]:
    """Posição de cada chave em `## Respostas`: objetivo, medida, facetas, implícitas, qualidades."""
    ordem = {"objetivo": 0, "medida-de-sucesso": 1}
    for i, faceta in enumerate(cat["facetas"]):
        ordem[faceta["chave"]] = 2 + i
    base = 2 + len(cat["facetas"])
    ordem.update({_IMPLICITAS: base, "qualidades": base + 1, "outras-consideradas": base + 2})
    return ordem


def _gravar(arquivo: Path, dados: dict[str, dict], cat: dict) -> None:
    versao = cat["versao"]
    posicoes = _ordem(cat)
    # estável: trocas na ordem em que entraram
    ordem = sorted(dados, key=lambda k: posicoes.get(k, len(posicoes)))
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


def _valores(dados: dict[str, dict]) -> dict[str, list[str]]:
    return {k: d["valores"] for k, d in dados.items()}


def _implicitas(dados: dict[str, dict], cat: dict) -> list[str]:
    """As qualidades que as respostas das facetas já garantem, na ordem do catálogo, sem repetir."""
    valores = _valores(dados)
    achadas: list[str] = []
    for entrada in cat["implica"]:
        if catalog.avaliar(entrada["quando"], valores, cat) is True:
            achadas += [q for q in entrada["qualidades"] if q not in achadas]
    return achadas


def _opcao(qualidade: dict) -> dict:
    """A qualidade como opção da pergunta: id, texto e, quando há, a descrição (`L-11`)."""
    return {k: qualidade[k] for k in ("id", "texto", "descricao") if k in qualidade}


def _candidatas(cat: dict, objetivo: str | None, implicitas: list[str] = ()) -> list[dict]:
    if objetivo is None:
        return []
    achadas = [(q["objetivos"][objetivo], q) for q in cat["qualidades"]
               if objetivo in q["objetivos"] and q["id"] not in implicitas]
    return [q for _, q in sorted(achadas, key=lambda par: par[0])][:MOSTRADAS]


def _faceta_a_perguntar(dados: dict[str, dict], cat: dict) -> dict | None:
    """A primeira faceta sem resposta cuja pergunta vale e que decide alguma regra em aberto."""
    valores = _valores(dados)
    abertas = [r for r in cat["regras"] if catalog.avaliar(r["vale_quando"], valores, cat) is None]
    citadas = {f for r in abertas for f in catalog.citadas(r["vale_quando"])}
    for faceta in cat["facetas"]:
        chave = faceta["chave"]
        if chave in dados or chave not in citadas:
            continue
        if "quando" in faceta and catalog.avaliar(faceta["quando"], valores, cat) is not True:
            continue
        return faceta
    return None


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
    faceta = _faceta_a_perguntar(dados, cat)
    if faceta:
        return {"chave": faceta["chave"], "pergunta": faceta["pergunta"], "varias": faceta["varias"],
                "max": len(faceta["opcoes"]) if faceta["varias"] else 1, "opcoes": faceta["opcoes"]}
    implicitas = _implicitas(dados, cat)
    if "qualidades" not in dados:
        p = _pergunta(cat, "qualidades")
        return {"chave": "qualidades", "pergunta": p["pergunta"], "varias": True, "max": MAX_QUALIDADES,
                "opcoes": [_opcao(q) for q in _candidatas(cat, objetivo, implicitas)],
                "lista": [_opcao(q) for q in cat["qualidades"] if q["id"] not in implicitas]}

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


def pergunta(arquivo: Path, chave: str, cat: dict | None = None) -> dict:
    """A pergunta de `chave`, respondida ou não, para o rethink trocar a resposta (`L-13`).

    `ValueError` se a chave não é do objetivo, da medida, das facetas ou das qualidades, ou se a
    pergunta não vale com as outras respostas, como o horizonte em produção.
    """
    cat = cat or catalog.carregar()
    dados = {k: v for k, v in _ler(arquivo).items() if k != chave}
    objetivo = _objetivo_do_catalogo(dados)
    facetas = {f["chave"]: f for f in cat["facetas"]}
    if chave == "objetivo":
        p = _pergunta(cat, "objetivo")
        return {"chave": chave, "pergunta": p["pergunta"], "varias": False, "max": 1, "opcoes": p["opcoes"]}
    if chave == "medida-de-sucesso":
        p = _pergunta(cat, chave)
        return {"chave": chave, "pergunta": p["pergunta"], "varias": False, "max": 1,
                "opcoes": p["opcoes_por"]["objetivo"].get(objetivo, []) if objetivo else []}
    if chave in facetas:
        faceta = facetas[chave]
        if "quando" in faceta and catalog.avaliar(faceta["quando"], _valores(dados), cat) is not True:
            raise ValueError(f"{chave}: a pergunta não vale com as respostas atuais")
        return {"chave": chave, "pergunta": faceta["pergunta"], "varias": faceta["varias"],
                "max": len(faceta["opcoes"]) if faceta["varias"] else 1, "opcoes": faceta["opcoes"]}
    if chave == "qualidades":
        implicitas = _implicitas(dados, cat)
        return {"chave": chave, "pergunta": _pergunta(cat, chave)["pergunta"], "varias": True,
                "max": MAX_QUALIDADES,
                "opcoes": [_opcao(q) for q in _candidatas(cat, objetivo, implicitas)],
                "lista": [_opcao(q) for q in cat["qualidades"] if q["id"] not in implicitas]}
    raise ValueError(f"chave sem pergunta própria: {chave!r}")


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

    facetas = {f["chave"]: f for f in cat["facetas"]}
    if chave == "objetivo":
        validos, limite = ids(_pergunta(cat, "objetivo")["opcoes"]), 1
    elif chave == "medida-de-sucesso":
        objetivo = _objetivo_do_catalogo(dados)
        if "objetivo" not in dados:
            raise ValueError("responda o objetivo antes da medida de sucesso")
        validos = ids(_pergunta(cat, "medida-de-sucesso")["opcoes_por"]["objetivo"].get(objetivo, []))
        limite = 1
    elif chave in facetas:
        faceta = facetas[chave]
        if "quando" in faceta and catalog.avaliar(faceta["quando"], _valores(dados), cat) is not True:
            raise ValueError(f"{chave}: a pergunta não vale com as respostas atuais")
        validos = ids(faceta["opcoes"])
        limite = len(faceta["opcoes"]) if faceta["varias"] else 1
        if len(valores) > 1 and "nenhum" in valores and "nenhum" in validos:
            raise ValueError(f"{chave}: 'nenhum' não combina com outro valor")
    elif chave == "qualidades":
        implicitas = _implicitas(dados, cat)
        validos = {q["id"] for q in cat["qualidades"] if q["id"] not in implicitas}
        limite = MAX_QUALIDADES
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

    Ver `responder_afetando`, que também devolve os itens que dependiam do que mudou.
    """
    return responder_afetando(arquivo, chave, valores, origem, consideradas, cat)[0]


def responder_afetando(arquivo: Path, chave: str, valores: list[str], origem: str,
                       consideradas: list[str] | None = None,
                       cat: dict | None = None) -> tuple[list[str] | None, list[tuple[str, str]]]:
    """Como `responder`, e devolve `(ciclo, afetados)`: `[(chave do item, resultado)]` dos itens de
    `## Decisões` que têm como premissa uma resposta que mudou ou foi apagada pela troca (`D-05`).

    Resposta que só entra, ou que repete a anterior, não afeta item algum.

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
    antes = copy.deepcopy(dados)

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
            consideradas = [q["id"] for q in _candidatas(cat, objetivo, _implicitas(dados, cat))]
        restantes = [c for c in (" ".join(str(c).split()).replace(";", ",") for c in consideradas)
                     if c and c not in marcadas and _slug(c) not in marcadas]
        if restantes:
            dados["outras-consideradas"] = {"valores": restantes, "origem": origem, "data": hoje}
        else:
            dados.pop("outras-consideradas", None)

    _atualizar_derivados(dados, cat, hoje)
    mudadas = {k for k, d in antes.items() if dados.get(k, {}).get("valores") != d["valores"]}
    _gravar(arquivo, dados, cat)
    return _ciclo(dados, cat), _itens_afetados(arquivo, mudadas)


def _itens_afetados(arquivo: Path, mudadas: set[str]) -> list[tuple[str, str]]:
    """Os itens de `## Decisões` que citam em `## Premissas` alguma das respostas `mudadas`."""
    if not mudadas:
        return []
    premissas = setup.premissas_de(arquivo)
    resultados = setup.resultados(arquivo)
    return [(item, resultados[item]) for item in resultados if mudadas & set(premissas.get(item, []))]


def _atualizar_derivados(dados: dict[str, dict], cat: dict, hoje: str) -> None:
    """Apaga a resposta de faceta que deixou de valer e regrava as implícitas.

    Se uma qualidade já marcada passou a ser implícita, `qualidades`, `outras-consideradas` e as trocas
    se apagam, e a pergunta volta (`0027-03`).
    """
    for faceta in cat["facetas"]:  # em ordem: a `quando` só cita facetas anteriores
        if faceta["chave"] in dados and "quando" in faceta \
                and catalog.avaliar(faceta["quando"], _valores(dados), cat) is False:
            del dados[faceta["chave"]]

    implicitas = _implicitas(dados, cat)
    if not implicitas:
        dados.pop(_IMPLICITAS, None)
    elif dados.get(_IMPLICITAS, {}).get("valores") != implicitas:
        dados[_IMPLICITAS] = {"valores": implicitas, "origem": _ORIGEM_CODIGO, "data": hoje}

    marcadas = {q[0] for q in _qualidades(dados, cat)}
    if marcadas & set(implicitas):
        for chave in [k for k in dados if k in ("qualidades", "outras-consideradas") or k.startswith("troca-")]:
            del dados[chave]


MAX_OCORRENCIAS = 20


def _arquivos_do_git(raiz: Path) -> list[str] | None:
    """Os arquivos que o git não ignora, rastreados ou não; `None` fora de repositório."""
    try:
        feito = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                               cwd=raiz, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if feito.returncode != 0:
        return None
    return sorted({c for c in feito.stdout.split("\0") if c})


def _conferir(raiz: Path, arquivos: list[str], como_conferir: dict, textos: dict[str, str | None]) -> dict:
    """`{conferida, ocorrencias, total}` de uma regra: `arquivo:linha`, sem o trecho casado (`R-09`)."""
    viola = re.compile(como_conferir["viola"], re.MULTILINE)
    ocorrencias: list[str] = []
    total = 0
    for caminho in arquivos:
        if not any(rules.casa_caminho(p, caminho) for p in como_conferir["paths"]):
            continue
        if caminho not in textos:
            try:
                textos[caminho] = (raiz / caminho).read_bytes().decode("utf-8")
            except (OSError, UnicodeDecodeError):
                textos[caminho] = None
        texto = textos[caminho]
        if texto is None:
            continue
        for achado in viola.finditer(texto):
            total += 1
            if len(ocorrencias) < MAX_OCORRENCIAS:
                ocorrencias.append(f"{caminho}:{texto.count(chr(10), 0, achado.start()) + 1}")
    return {"conferida": True, "ocorrencias": ocorrencias, "total": total}


def _coberta_por(raiz: Path, item: dict) -> list[str]:
    """Os guardrails do projeto que já barram o exemplo proibido do guardrail do catálogo (`L-12`)."""
    if item.get("tipo") != "guardrail" or "proibido" not in item.get("proposta", {}):
        return []
    try:
        existentes = json.loads((Path(raiz) / ".claude" / "guardrails.json").read_text(encoding="utf-8"))["regras"]
    except (OSError, ValueError, KeyError):
        return []
    cobertos = []
    for regra in existentes:
        if regra.get("nome") == item["nome"]:
            continue
        try:
            if guardrail._avaliar(item["proposta"]["proibido"], [regra]):
                cobertos.append(regra["nome"])
        except (re.error, KeyError, TypeError):
            continue
    return cobertos


def regras(arquivo: Path, cat: dict | None = None, conferir_em: Path | None = None,
           novas: bool = False) -> dict[str, list[dict]]:
    """`{entra: [...], sugerida: [...]}`: as regras cuja condição vale para as respostas.

    Regra em aberto (falta resposta) e regra falsa ficam de fora. Cada item é a regra sem
    `vale_quando`, mais `premissas`: as facetas citadas na condição que têm resposta. `## Decisões`
    não entra na conta. Com `conferir_em` (a raiz do projeto), cada item ganha `conferida`; a regra
    com `como_conferir`, num repositório git, ganha também `ocorrencias` e `total`. Com `novas`, só as
    que ainda não estão em `## Decisões`, aceitas ou rejeitadas; `desde` só informa (`D-13`).
    """
    cat = cat or catalog.carregar()
    dados = _ler(arquivo)
    valores = _valores(dados)
    saida: dict[str, list[dict]] = {forca: [] for forca in catalog.FORCAS}
    arquivos = _arquivos_do_git(conferir_em) if conferir_em is not None else None
    textos: dict[str, str | None] = {}
    decididas = set(setup.decididas(arquivo)) if novas else set()
    for regra in cat["regras"]:
        if regra["nome"] in decididas:
            continue
        if catalog.avaliar(regra["vale_quando"], valores, cat) is not True:
            continue
        item = {k: v for k, v in regra.items() if k != "vale_quando"}
        item["premissas"] = [f for f in catalog.citadas(regra["vale_quando"]) if f in dados]
        if conferir_em is not None:
            if arquivos is not None and "como_conferir" in regra:
                item.update(_conferir(conferir_em, arquivos, regra["como_conferir"], textos))
            else:
                item["conferida"] = False
            cobertura = _coberta_por(conferir_em, item)
            if cobertura:
                item["coberta_por"] = cobertura
        saida[regra["forca"]].append(item)
    return saida


def visto(arquivo: Path, cat: dict | None = None) -> int:
    """Grava em `## Respostas` a versão do catálogo vista (`D-13`) e a devolve."""
    cat = cat or catalog.carregar()
    _gravar(arquivo, _ler(arquivo), cat)
    return cat["versao"]


def _contar_principios(raiz: Path) -> int:
    dir_rules = Path(raiz) / ".claude" / "rules"
    return sum(
        len(rules._ENUNCIADO_RE.findall(p.read_text(encoding="utf-8")))
        for p in rules._rules_de_principio(dir_rules)
    )


def _rotulo(chave: str, valor: str, dados: dict[str, dict], cat: dict) -> str:
    """O texto da opção do catálogo; o valor como gravado onde ele não é opção (`L-06`)."""
    if _outro(valor) is not None:
        return valor
    facetas = {f["chave"]: f["opcoes"] for f in cat["facetas"]}
    if chave == "objetivo":
        opcoes = _pergunta(cat, "objetivo")["opcoes"]
    elif chave == "medida-de-sucesso":
        opcoes = _pergunta(cat, "medida-de-sucesso")["opcoes_por"]["objetivo"].get(
            _objetivo_do_catalogo(dados), [])
    elif chave in facetas:
        opcoes = facetas[chave]
    elif chave in ("qualidades", "outras-consideradas", _IMPLICITAS) or chave.startswith("troca-"):
        opcoes = [{"id": i, "texto": t} for i, t in _qualidades(dados, cat)] + cat["qualidades"]
    else:
        return valor
    return next((o["texto"] for o in opcoes if o["id"] == valor), valor)


def _campos(proposta: dict, nivel: int) -> list[str]:
    """A proposta em objeto, um campo por linha da lista, para a pessoa ler (`L-07`)."""
    recuo = "  " * nivel
    linhas = []
    for chave, valor in proposta.items():
        if isinstance(valor, dict):
            linhas += [f"{recuo}- **{chave}:**"] + _campos(valor, nivel + 1)
        elif isinstance(valor, list):
            linhas.append(f"{recuo}- **{chave}:** " + "; ".join(f"`{v}`" for v in valor))
        elif isinstance(valor, str) and "\n" in valor:
            corpo = "\n".join(f"{recuo}  {l}" if l else "" for l in valor.splitlines())
            linhas.append(f"{recuo}- **{chave}:**\n\n{corpo}")
        else:
            linhas.append(f"{recuo}- **{chave}:** {valor}")
    return linhas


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
    saida += [f"- **{k}:** {'; '.join(_rotulo(k, v, dados, cat) for v in d['valores'])} ({d['origem']})"
              for k, d in dados.items()] or ["- nenhuma"]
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
            if isinstance(item.get("proposta"), dict):
                saida += ["- **Proposta:**"] + _campos(item["proposta"], 1)
            elif item.get("proposta"):
                saida.append(f"- **Proposta:** {item['proposta']}")
    if problemas:
        saida += ["", "## Problemas", ""] + [f"- {p}" for p in problemas]
    return "\n".join(saida) + "\n", problemas
