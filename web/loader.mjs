// Starts module.wasm, in the way that wrapper.mjs expects of Emscripten's factory. The game asks the system for nothing but text output.
export default async function factory() {
  const text = new TextDecoder(); let memory;
  const missing = new Proxy({}, { get: (_, name) => name === "fd_write" ? (fd, list, count, done) => {
    const view = new DataView(memory.buffer); let size = 0, line = "";
    for (let i = 0; i < count; i++) {
      const at = view.getUint32(list + i * 8, true), length = view.getUint32(list + i * 8 + 4, true);
      line += text.decode(new Uint8Array(memory.buffer, at, length)); size += length;
    }
    if (line.trim()) console.log(line.trim());
    view.setUint32(done, size, true); return 0;
  } : name === "proc_exit" ? code => { throw new Error("The game stopped with " + code); } : () => name.startsWith("fd_prestat") ? 8 : 0 });      // 8: there are no files
  const bytes = await (await fetch(new URL("module.wasm", import.meta.url))).arrayBuffer();
  const module = await WebAssembly.compile(bytes), wanted = {};
  for (const { module: from, name } of WebAssembly.Module.imports(module)) (wanted[from] ??= {})[name] = missing[name];
  const { exports } = await WebAssembly.instantiate(module, wanted);
  memory = exports.memory; exports._initialize?.();
  const out = { get HEAPU8() { return new Uint8Array(memory.buffer); } };
  for (const [name, value] of Object.entries(exports)) out["_" + name] = value;
  return out;
}
