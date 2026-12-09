"""Cria exemplos de todos os status da fila, passando pela API (transições válidas + auditoria).

A importação do Forms só cria itens "Na fila"; os demais status vêm das ações da
equipe. Este script simula essas ações sobre itens já importados:

* Aguardando confirmação 24h (no prazo)
* Aguardando confirmação 24h com o prazo VENCIDO (exige ``--db``)
* Confirmado / agendado no AGHU
* Sem resposta 24h (e alguns que voltaram para a fila)
* Cancelado

Uso (com a API no ar, ex.: ./dev.sh):
    python scripts/popular_fila_demo.py --importar --db data/app.db

Dados 100% fictícios; a escolha dos itens é reproduzível (semente fixa).
"""

from __future__ import annotations

import argparse
import json
import random
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

RAIZ = Path(__file__).resolve().parent.parent
PLANILHA = RAIZ / "frontend" / "public" / "modelo_planilha_forms.csv"
SEMENTE = 20261209

# quantos itens em cada situação final
QTD = {
    "aguardando": 12,
    "aguardando_vencido": 6,
    "confirmado": 10,
    "sem_resposta": 8,
    "voltou_fila": 3,
    "cancelado": 6,
}


class Api:
    """Cliente mínimo da API (stdlib), autenticado por Bearer."""

    def __init__(self, base: str, usuario: str, senha: str) -> None:
        self.base = base.rstrip("/")
        dados = urllib.parse.urlencode({"username": usuario, "password": senha}).encode()
        resposta = self._pedir("POST", "/api/login", dados, {"Content-Type": "application/x-www-form-urlencoded"})
        self.token = resposta["access_token"]

    def _pedir(self, metodo: str, caminho: str, corpo: Optional[bytes] = None,
               cabecalhos: Optional[Dict[str, str]] = None) -> Any:
        req = urllib.request.Request(self.base + caminho, data=corpo, method=metodo, headers=cabecalhos or {})
        if getattr(self, "token", None):
            req.add_header("Authorization", f"Bearer {self.token}")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                bruto = resp.read()
                return json.loads(bruto) if bruto else None
        except urllib.error.HTTPError as erro:
            raise SystemExit(f"{metodo} {caminho} -> HTTP {erro.code}: {erro.read().decode()[:300]}")

    def listar_na_fila(self) -> List[Dict[str, Any]]:
        itens = self._pedir("GET", "/api/exames/fila?status_operacional=NA_FILA&status_higienizacao=VALIDA&limit=500")
        return list(itens or [])

    def mudar_status(self, item_id: int, status: str, **extra: Any) -> None:
        corpo = json.dumps({"statusOperacional": status, **extra}).encode()
        self._pedir("PATCH", f"/api/exames/fila/{item_id}/status", corpo, {"Content-Type": "application/json"})

    def importar(self, arquivo: Path) -> None:
        limite = uuid.uuid4().hex
        conteudo = arquivo.read_bytes()
        corpo = (
            f"--{limite}\r\nContent-Disposition: form-data; name=\"arquivo\"; filename=\"{arquivo.name}\"\r\n"
            f"Content-Type: text/csv\r\n\r\n"
        ).encode() + conteudo + f"\r\n--{limite}--\r\n".encode()
        self._pedir("POST", "/api/importacoes/forms", corpo, {"Content-Type": f"multipart/form-data; boundary={limite}"})


def vencer_prazos(db: Path, ids: List[int], rng: random.Random) -> int:
    """Move ``prazo_confirmacao_em`` para o passado (o prazo de 24h só vence com o tempo)."""
    agora = datetime.now(timezone.utc).replace(tzinfo=None)
    conexao = sqlite3.connect(db)
    try:
        for item_id in ids:
            vencido = agora - timedelta(hours=rng.randint(2, 60))
            conexao.execute(
                "UPDATE acompanhamento_fila SET prazo_confirmacao_em = ? WHERE id = ?",
                (vencido.strftime("%Y-%m-%d %H:%M:%S.%f"), item_id),
            )
        conexao.commit()
    finally:
        conexao.close()
    return len(ids)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:8000", help="URL da API (padrão: %(default)s)")
    ap.add_argument("--usuario", default="admin")
    ap.add_argument("--senha", default="admin")
    ap.add_argument("--importar", action="store_true", help="importa a planilha de exemplo antes, se faltarem itens 'Na fila'")
    ap.add_argument("--db", type=Path, help="caminho do SQLite (ex.: data/app.db) para criar prazos vencidos")
    args = ap.parse_args()

    api = Api(args.base, args.usuario, args.senha)
    itens = api.listar_na_fila()
    necessarios = sum(QTD.values())
    if len(itens) < necessarios and args.importar:
        api.importar(PLANILHA)
        itens = api.listar_na_fila()
    if len(itens) < necessarios:
        sys.exit(f"Só há {len(itens)} itens 'Na fila'; preciso de {necessarios}. Use --importar.")

    rng = random.Random(SEMENTE)
    ids = sorted(int(i["id"]) for i in itens)
    rng.shuffle(ids)
    fatias: Dict[str, List[int]] = {}
    inicio = 0
    for nome, qtd in QTD.items():
        fatias[nome] = ids[inicio:inicio + qtd]
        inicio += qtd

    agora = datetime.now(timezone.utc)
    for i in fatias["aguardando"] + fatias["aguardando_vencido"] + fatias["confirmado"] + fatias["sem_resposta"] + fatias["voltou_fila"]:
        api.mudar_status(i, "AGUARDANDO_CONFIRMACAO_24H", observacoes="Contato iniciado com o paciente (exemplo).")
    for i in fatias["confirmado"]:
        api.mudar_status(i, "CONFIRMADO_AGENDADO_AGHU", dataAgendadaAghu=(agora + timedelta(days=rng.randint(3, 25))).isoformat(),
                         preparoOrientado=True, observacoes="Paciente confirmou e foi agendado no AGHU (exemplo).")
    for i in fatias["sem_resposta"] + fatias["voltou_fila"]:
        api.mudar_status(i, "SEM_RESPOSTA_24H", observacoes="Paciente não respondeu em 24h (exemplo).")
    for i in fatias["voltou_fila"]:
        api.mudar_status(i, "NA_FILA", observacoes="Devolvido à fila após nova tentativa (exemplo).")
    for i in fatias["cancelado"]:
        api.mudar_status(i, "CANCELADO", observacoes="Paciente desistiu / pedido cancelado (exemplo).")

    vencidos = 0
    if args.db:
        vencidos = vencer_prazos(args.db, fatias["aguardando_vencido"], rng)

    print("Exemplos criados:")
    print(f"  Aguardando confirmação 24h (no prazo): {len(fatias['aguardando'])}")
    print(f"  Aguardando com prazo vencido:          {vencidos if args.db else '0 (use --db para criar)'}"
          + ("" if args.db else f" -> {len(fatias['aguardando_vencido'])} ficaram no prazo"))
    print(f"  Confirmado / agendado no AGHU:         {len(fatias['confirmado'])}")
    print(f"  Sem resposta 24h:                      {len(fatias['sem_resposta'])}")
    print(f"  Voltaram para a fila:                  {len(fatias['voltou_fila'])}")
    print(f"  Cancelado:                             {len(fatias['cancelado'])}")


if __name__ == "__main__":
    main()
