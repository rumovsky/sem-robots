#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.sitl"
mkdir -p run
cd run
../ardurover --model JSON --defaults ../../wildthumper.parm -w -I0 &
rover=$!
trap 'kill "$rover" 2>/dev/null || true; wait "$rover" 2>/dev/null || true' EXIT
sleep 1
kill -0 "$rover"
../venv/bin/mavproxy.py --master=tcp:127.0.0.1:5760 --default-modules=log,ftp,param,arm,mode,rc,misc,cmdlong,output "$@"
