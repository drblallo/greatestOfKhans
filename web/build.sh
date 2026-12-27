#!/usr/bin/env bash
# Builds the page that people play in: ziglang links the game to WebAssembly. Needs no Emscripten.
set -eu
cd "$(dirname "$0")/.."
out=$1
stdlib=.venv/lib/rlc/stdlib
mkdir -p "$out"
.venv/bin/rlc web/page.rl "$stdlib/ui/canvas_entry.rl" -i src --interpret=emit_ui -o "$out/panel.mjs" &
.venv/bin/rlc web/page.rl "$stdlib/learn.rl" -i src --javascript -o "$out/wrapper.mjs" &
.venv/bin/rlc web/page.rl "$stdlib/learn.rl" -i src --target=wasm32-unknown-emscripten --compile -O2 -o "$out/game.o"
wait
# zig has no --export-all, so it exports each function of the game that the wrapper names.
names=$(.venv/bin/python - "$out" <<'PY'
import re, subprocess, sys
out = sys.argv[1]; wrapper = open(out + "/wrapper.mjs").read()
data = open(out + "/game.o", "rb").read()
named = set(re.findall(r'"(rl_[A-Za-z0-9_]+)"', wrapper))
print("\n".join("-Wl,--export=" + n for n in sorted(named) if n.encode() in data))
PY
)
echo "$names" > "$out/exports.rsp"
.venv/bin/python -m ziglang cc --target=wasm32-wasi -mexec-model=reactor -O2 "$out/game.o" web/runtime/Runtime.c -Iweb/runtime \
  "@$out/exports.rsp" -Wl,--export=malloc -Wl,--export=free -Wl,-z,stack-size=8388608 -o "$out/module.wasm"
cp web/loader.mjs "$out/module.mjs"
cp "$stdlib/ui/canvas/base.mjs" web/index.html "$out/"
if [ -d images ]; then cp -r images/. "$out/"; fi
