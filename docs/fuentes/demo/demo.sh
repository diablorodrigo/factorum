#!/usr/bin/env bash
# Factorum de demostración para las capturas, el video y las guías, en tu máquina.
#
# Compila Factorum con el código del repo, crea una base nueva en un Postgres local, arma los
# comprobantes inventados (generar.js), levanta un Arcanum y una IA de mentira (solo en 127.0.0.1)
# y carga todo (demo.js). Factorum no queda configurado con nada de afuera: ni ARCA, ni R2, ni
# correo, ni canales.
#
# Uso:  docs/fuentes/demo/demo.sh up      (queda en http://localhost:18970)
#       docs/fuentes/demo/demo.sh down
#
# Variables:
#   DEMO_PG       Postgres donde crear la base (por defecto postgres://localhost:5432)
#                 (ej.: DEMO_PG=postgres://factorum@localhost:5433 DEMO_PG_OPC=host=/tmp)
#   DEMO_PG_OPC   opciones de conexión (por defecto sslmode=disable)
#   DEMO_DIR      dónde guardar el binario, los datos y los logs (por defecto /tmp/factorum-demo)
#   ARCANUM_DIR   el repositorio de Arcanum, para el modelo de PDF de las facturas (por defecto ../arcanum)
#   CHROMIUM_PATH un Chromium propio, si Playwright no trae el suyo
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
RAIZ=$(cd "$AQUI/../../.." && pwd)
DIR=${DEMO_DIR:-/tmp/factorum-demo}
PG=${DEMO_PG:-postgres://localhost:5432}
OPC=${DEMO_PG_OPC:-sslmode=disable}
BASE=factorum_demo
PUERTO=18970; P_ARC=18972; P_IA=18973

bajar() {
  for n in factorum arcanum ia; do
    [ -f "$DIR/$n.pid" ] && kill "$(cat "$DIR/$n.pid")" 2>/dev/null
    rm -f "$DIR/$n.pid"
  done
  sleep 1
}
if [ "${1:-up}" = down ]; then
  bajar
  psql "$PG/postgres?$OPC" -q -c "drop database if exists $BASE" 2>/dev/null
  echo "demo abajo"; exit 0
fi
bajar
mkdir -p "$DIR"
rm -rf "$DIR/datos"; mkdir -p "$DIR/datos"

echo "compilando Factorum..."
(cd "$RAIZ" && go build -o "$DIR/factorum" ./cmd/factorum) || { echo "falló la compilación"; exit 1; }

psql "$PG/postgres?$OPC" -q -c "drop database if exists $BASE" -c "create database $BASE" || { echo "no pude crear la base en $PG"; exit 1; }

if [ ! -f "$DIR/comprobantes/harinera-12001.pdf" ] || [ "$AQUI/datos.js" -nt "$DIR/comprobantes/harinera-12001.pdf" ] || [ "$AQUI/generar.js" -nt "$DIR/comprobantes/harinera-12001.pdf" ]; then
  echo "armando los comprobantes..."
  rm -rf "$DIR/comprobantes"
  node "$AQUI/generar.js" "$DIR/comprobantes" || exit 1
fi

node "$AQUI/arcanum-falso.js" $P_ARC > "$DIR/arcanum.log" 2>&1 & echo $! > "$DIR/arcanum.pid"
node "$AQUI/ia-falsa.js" $P_IA > "$DIR/ia.log" 2>&1 & echo $! > "$DIR/ia.pid"

FACTORUM_DATABASE_URL="$PG/$BASE?$OPC" \
FACTORUM_MASTER_KEY="$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')" \
FACTORUM_PUERTO=$PUERTO FACTORUM_DATOS="$DIR/datos" TZ=America/Argentina/Buenos_Aires \
  "$DIR/factorum" serve > "$DIR/factorum.log" 2>&1 & echo $! > "$DIR/factorum.pid"
for _ in $(seq 1 60); do curl -sf "localhost:$PUERTO/healthz" >/dev/null && break; sleep 0.5; done
curl -sf "localhost:$PUERTO/healthz" >/dev/null || { echo "Factorum no arrancó:"; tail -20 "$DIR/factorum.log"; exit 1; }

ARCANUM_FALSO="http://127.0.0.1:$P_ARC" IA_FALSA="http://127.0.0.1:$P_IA" \
  node "$AQUI/demo.js" "http://localhost:$PUERTO" "$DIR/datos" "$DIR/comprobantes" || exit 1
psql "$PG/$BASE?$OPC" -q -f "$AQUI/envejecer.sql" || exit 1
echo "http://localhost:$PUERTO  (valeria@estudio.example / Demo-Factorum-2026)"
