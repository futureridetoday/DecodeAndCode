#!/usr/bin/env python3
"""Ponto de entrada do hook `PreToolUse` — liga stdin e stdout ao mecanismo, sem decidir nada.

Unidade 0001-04. Toda a decisão vive em `guardrail.decidir`; este arquivo só lê o payload
de stdin, resolve `.claude/guardrails.json` do projeto que iniciou a sessão, e escreve a
resposta no formato que o hook espera. Roda em toda chamada de ferramenta — nada de I/O além
da leitura do arquivo de regras, e nada de import pesado, porque cada milissegundo pesa em toda
chamada. A
exceção é a recusa: só quando nega, o hook grava o bloqueio em `.claude/log/eventos.jsonl` (plano
0018, `D-05`) — a regra e o nome da ferramenta, **nunca** valor de `tool_input`, que pode ter
segredo. O `eventos` só é importado nesse caminho.

`CLAUDE_PROJECT_DIR`, não `__file__`. Medido em 2026-09-04 contra o pacote instalado num
projeto consumidor: `Path(__file__).resolve().parent.parent` acerta rodando da
fonte — `.claude/hooks/` fica dois níveis abaixo de `.claude/`, onde `guardrails.json`
também mora —, mas erra empacotado: `empacotar._copiar_hooks` escreve `hooks/` sem o
prefixo `.claude/` (irmã de `skills/`, `agents/`; `_escrever_hooks_json` documenta a troca
de âncora). `parent.parent` a partir do hook instalado cai na raiz da versão do plugin,
comum a qualquer projeto que instale a mesma versão — o oposto do que `guardrail.py`
declara ("a instância vive no `guardrails.json` do projeto que instala, e é só ela que não
viaja no plugin"). `CLAUDE_PROJECT_DIR` resolve os dois casos pelo mesmo caminho: descreve o
processo do hook, não a posição do arquivo no disco.

Não contradiz `lib.py` ("`CLAUDE_PROJECT_DIR`... inexistente para um script invocado por
Bash") — mede outro processo. `lib.repo_root()` serve script que Claude chama via Bash
(`rules.py`, `registry.py`...), onde a variável de fato não chega. Este arquivo é hook — o
dispatcher do Claude Code invoca o processo diretamente —, e a doc oficial
(`code.claude.com/docs/en/hooks`, *Exec form and shell form*) é explícita: hook, servidor
MCP stdio e LSP de plugin recebem a variável no ambiente do processo; comando de Bash, não.

Sem `.claude/guardrails.json` o hook sai com 0 e não escreve nada (`P-05` do plano
`apply-plugin-review`). O hook viaja no plugin e roda em toda chamada de ferramenta (`matcher: "*"`),
então num projeto que não declarou guardrail o aviso "falha aberta" saía a cada chamada, por um
arquivo que ninguém tinha motivo de escrever. O aviso fica para o arquivo que existe e não se lê
— JSON malformado, regra inválida, payload ilegível —, que é falha de quem declarou o guardrail.

Antes do `guardrails.json`, a regra do método `huddle-so-pelo-dc` (plano 0031, `D-05`): `Edit`,
`Write` e `MultiEdit` em `<plan_root>/system/huddle/*.md` são negados, com ou sem guardrail do
projeto — o huddle se grava pelo `dc.py`, que confere de quem é o arquivo. É mecanismo, não
instância: não mora no `guardrails.json`. O `lib`, para o `plan_root`, só é importado quando a
ferramenta é uma dessas três, ou um `Bash` cujo comando cita `system/huddle`.

O `Bash` também é negado quando altera o huddle sem o `dc.py` (`L-01`: no BrandMachine o arquivo do
outro usuário foi renomeado por `git mv` e absorvido): `mv`, `git mv`, `rm`, `git rm`, `cp` para o
caminho, `sed -i`, `tee`, `truncate` e `>`/`>>` para o caminho. Leitura e o `dc.py` passam. É
leitura do texto do comando, não um parser de shell: o que vem por variável ou por `cd` para dentro
da pasta escapa — a regra pega o caso comum, e o `dc.py` segue conferindo o dono do arquivo.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "decode-and-code" / "scripts"))
import guardrail  # noqa: E402

PROJETO = Path(os.environ.get("CLAUDE_PROJECT_DIR", ""))
REGRAS = PROJETO / ".claude" / "guardrails.json"

_ESCRITA = ("Edit", "Write", "MultiEdit")
_HUDDLE = {
    "regra": "huddle-so-pelo-dc",
    "mensagem": (
        "o huddle se grava só pelo dc.py (huddle-abrir, huddle-fechar, huddle-concluir, huddle-migrar), "
        "que confere de quem é o arquivo; a edição à mão pelo Claude, por Edit, Write ou Bash, é recusada"
    ),
}


def _pasta_huddle() -> str:
    import lib

    return f"{Path(lib.config()['plan_root']).as_posix()}/system/huddle"


_SEGMENTO_RE = re.compile(r"&&|\|\||;|\||\n")
_REDIRECIONA_RE = re.compile(r">>?\s*['\"]?([^\s'\";|&]+)")


def _bash_no_huddle(comando: str) -> bool:
    """O comando `Bash` altera o huddle: o verbo que escreve, com o caminho do huddle (`L-01`)."""
    if "system/huddle" not in comando:
        return False
    pasta = _pasta_huddle()
    for segmento in _SEGMENTO_RE.split(comando):
        if any(pasta in alvo for alvo in _REDIRECIONA_RE.findall(segmento)):
            return True
        try:
            partes = shlex.split(segmento)
        except ValueError:
            partes = segmento.split()
        while partes and re.match(r"^\w+=", partes[0]):
            partes = partes[1:]
        if not partes:
            continue
        verbo, args = os.path.basename(partes[0]), partes[1:]
        nos_args = [a for a in args if pasta in a]
        if not nos_args:
            continue
        if verbo == "git":
            sub = next((a for a in args if not a.startswith("-")), "")
            if sub in ("mv", "rm"):
                return True
        elif verbo in ("mv", "rm", "tee", "truncate"):
            return True
        elif verbo == "cp":
            posicionais = [a for a in args if not a.startswith("-")]
            if posicionais and pasta in posicionais[-1]:
                return True
        elif verbo == "sed" and any(a.startswith("-i") or a.startswith("--in-place") for a in args):
            return True
    return False


def _no_huddle(payload: str) -> bool:
    """A chamada escreve num arquivo de huddle: `<projeto>/<plan_root>/system/huddle/*.md`."""
    try:
        dados = json.loads(payload)
        if dados.get("tool_name") == "Bash":
            return _bash_no_huddle(str(dados.get("tool_input", {}).get("command") or ""))
        if dados.get("tool_name") not in _ESCRITA:
            return False
        caminho = Path(dados.get("tool_input", {}).get("file_path") or "")
    except (ValueError, AttributeError, TypeError):
        return False
    if not caminho.name:
        return False
    pasta = (PROJETO / _pasta_huddle()).resolve()
    alvo = (PROJETO / caminho).resolve()  # absoluto fica como está; relativo é do projeto
    return alvo.suffix == ".md" and alvo.parent == pasta


def _negar(payload: str, decisao: dict) -> None:
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": f"{decisao['regra']}: {decisao['mensagem']}",
            }
        },
        sys.stdout,
    )
    _registrar_bloqueio(payload, decisao["regra"])


def main() -> int:
    payload = sys.stdin.read()
    if _no_huddle(payload):
        _negar(payload, _HUDDLE)
        return 0
    if not os.path.exists(REGRAS):
        return 0
    decisao, aviso = guardrail.decidir(payload, REGRAS)
    if aviso:
        print(aviso, file=sys.stderr)
    if decisao is not None:
        _negar(payload, decisao)
    return 0


def _registrar_bloqueio(payload: str, regra: str) -> None:
    try:
        import eventos

        ferramenta = json.loads(payload).get("tool_name", "")
        eventos.registrar(PROJETO, {"classe": "bloqueio", "regra": regra, "tool_name": ferramenta})
    except Exception:
        pass


if __name__ == "__main__":
    sys.exit(main())
