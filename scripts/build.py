#!/usr/bin/env python3
"""Inline jsQR + ZXing (WASM) into src/template.html -> authenticator-export-decoder.html.

Usage:  npm install && python3 scripts/build.py
"""
import base64, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent
nm = root / "node_modules"

def read(p, mode="r"):
    path = nm / p
    if not path.exists():
        sys.exit(f"missing {path} - run `npm install` first")
    return path.read_bytes() if mode == "rb" else path.read_text()

jsqr = read("jsqr/dist/jsQR.js")
zxing = read("zxing-wasm/dist/iife/reader/index.js")
wasm = base64.b64encode(read("zxing-wasm/dist/reader/zxing_reader.wasm", "rb")).decode()

for name, src in (("jsQR", jsqr), ("zxing", zxing)):
    assert "</script" not in src.lower(), f"{name} contains a closing script tag"

html = (root / "src" / "template.html").read_text()
html = (html.replace("/*__JSQR__*/", jsqr)
            .replace("/*__ZXING__*/", zxing)
            .replace("__WASM_B64__", wasm))
out = root / "authenticator-export-decoder.html"
out.write_text(html)
print(f"wrote {out} ({len(html) // 1024} KB)")
