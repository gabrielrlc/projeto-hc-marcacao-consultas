#!/bin/bash
# Prepara o banco local para a demonstração (dados 100% fictícios).
#
#   scripts/preparar_demo.sh limpo      -> banco novo e vazio: a importação é feita ao vivo
#   scripts/preparar_demo.sh completo   -> banco novo, planilha importada e exemplos de todos os status
#
# Antes de apagar, guarda uma cópia: data/app.db.bak-AAAAMMDD-HHMM.
# Pare o ./dev.sh antes de rodar (o banco não pode estar em uso).
# Depois, suba o sistema com ./dev.sh.

set -euo pipefail
cd "$(dirname "$0")/.."

MODO="${1:-}"
DB="${DEMO_DB:-data/app.db}"
PORTA="${DEMO_PORT:-8000}"
export APP_DB_URL="sqlite+aiosqlite:///$DB"
export SQLITE_DSN="$APP_DB_URL"

if [[ "$MODO" != "limpo" && "$MODO" != "completo" ]]; then
    echo "Uso: scripts/preparar_demo.sh [limpo|completo]"
    exit 1
fi

if curl -s -o /dev/null --max-time 2 "http://127.0.0.1:$PORTA/api/health"; then
    echo "❌ Há uma API no ar na porta $PORTA. Pare o ./dev.sh (Ctrl+C) e rode de novo."
    exit 1
fi

mkdir -p "$(dirname "$DB")"
if [[ -f "$DB" ]]; then
    COPIA="$DB.bak-$(date +%Y%m%d-%H%M)"
    cp "$DB" "$COPIA"
    rm "$DB"
    echo "💾 Cópia do banco anterior: $COPIA"
fi

echo "🗄️  Criando banco e aplicando migrações..."
uv run alembic upgrade head > /dev/null
uv run python -m src.resources.seed_exames

if [[ "$MODO" == "limpo" ]]; then
    echo "✅ Banco limpo e pronto. Rode ./dev.sh e faça a importação ao vivo."
    echo "   (Depois da importação: uv run python scripts/popular_fila_demo.py --db $DB)"
    exit 0
fi

echo "🚀 Subindo a API temporariamente para importar e criar os exemplos..."
uv run uvicorn src.main:app --host 127.0.0.1 --port "$PORTA" > /dev/null 2>&1 &
PID_API=$!
trap 'pkill -P $PID_API 2>/dev/null || true; kill $PID_API 2>/dev/null || true' EXIT

for _ in $(seq 1 30); do
    curl -s -o /dev/null --max-time 2 "http://127.0.0.1:$PORTA/api/health" && break
    sleep 1
done
curl -s -o /dev/null --max-time 2 "http://127.0.0.1:$PORTA/api/health" || { echo "❌ A API não subiu."; exit 1; }

uv run python scripts/popular_fila_demo.py --base "http://127.0.0.1:$PORTA" --importar --db "$DB"

echo
echo "📊 Itens válidos por status:"
sqlite3 "$DB" "select status_operacional || ': ' || count(*) from acompanhamento_fila where status_higienizacao='VALIDA' group by status_operacional;"
echo "✅ Banco completo e pronto. Rode ./dev.sh para abrir o sistema."
