#!/usr/bin/env python3
"""Generate a Google-Authenticator-style export QR from FAKE accounts (for demos/tests).

Usage:  pip install qrcode pillow && python3 scripts/make_sample_qr.py examples/sample-export.png
"""
import base64, sys, urllib.parse
import qrcode

def varint(n):
    out = b""
    while True:
        b = n & 0x7F; n >>= 7
        if n: out += bytes([b | 0x80])
        else: return out + bytes([b])

def ld(field, data): return varint(field << 3 | 2) + varint(len(data)) + data
def vi(field, v):    return varint(field << 3) + varint(v)

def account(secret, name, issuer, algo=1, digits=1, typ=2):
    # algo: 1=SHA1 2=SHA256 3=SHA512 | digits: 1=6 2=8 | type: 1=HOTP 2=TOTP
    return ld(1, ld(1, secret) + ld(2, name.encode()) + ld(3, issuer.encode())
              + vi(4, algo) + vi(5, digits) + vi(6, typ))

FAKE = [  # fixed, publicly-known / made-up secrets - NOT real accounts
    (bytes.fromhex("48656c6c6f21deadbeef"), "demo@example.com", "Example Analytics"),
    (b"12345678901234567890",               "ops@example.org",  "Acme Cloud"),
    (bytes(range(1, 21)),                   "alice",            "Demo Bank"),
]

payload = b"".join(account(*a) for a in FAKE) + vi(2, 1) + vi(3, 1) + vi(4, 0) + vi(5, 424242)
uri = "otpauth-migration://offline?data=" + urllib.parse.quote(base64.b64encode(payload).decode())
out = sys.argv[1] if len(sys.argv) > 1 else "sample-export.png"
qrcode.make(uri, box_size=10, border=4).save(out)
print("wrote", out)
