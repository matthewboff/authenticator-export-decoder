<div align="center">

# 🔓 Authenticator Export Decoder

**Turn a Google Authenticator "Export accounts" QR code into plain TOTP setup keys — fully offline, in one HTML file.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Offline](https://img.shields.io/badge/network-blocked%20by%20CSP-success)
![Single file](https://img.shields.io/badge/single%20file-no%20install-informational)
![Dependencies](https://img.shields.io/badge/runtime%20deps-0-brightgreen)

<img src="docs/screenshot.png" alt="Screenshot of the decoder showing three decoded demo accounts" width="640">

<sub>Demo data only. The accounts and secrets above are fake.</sub>

</div>

---

## The problem

You want to move your 2FA codes from **Google Authenticator** to another app: Apple Passwords, 1Password, Bitwarden, Aegis and so on. For some sites you can't do it the clean way:

- the site doesn't let you **re-link / re-enroll** 2FA without going through support or an admin;
- you'd lose access if you disable 2FA and the re-enable flow breaks;
- you have dozens of accounts and don't want to redo each one.

Google Authenticator does have **Transfer accounts → Export accounts**, but it only produces a special `otpauth-migration://` QR code that **only Google Authenticator understands**. Other apps can't import it, and the secret inside is wrapped in a protobuf blob.

> **Myth:** "Copy a few codes in a row and the app will work out the secret." This is false. A 6-digit code is a one-way HMAC of the secret and the current time. No number of codes lets you recover the secret.

The real way is to read the secret out of the export QR code. This tool does that.

## What it does

```mermaid
flowchart LR
    A[Google Authenticator<br/>Export accounts QR] -->|screenshot / photo| B[This page<br/>runs locally]
    B --> C[Setup key<br/>base32 secret]
    B --> D[otpauth:// URI]
    B --> E[Live 6-digit code<br/>to verify]
    C --> F[Apple Passwords<br/>1Password · Bitwarden · Aegis …]
```

1. Reads the QR from an image (screenshot, photo, clipboard).
2. Decodes the migration payload (protobuf) into one entry per account.
3. Shows, for each account: **issuer, account name, setup key (base32), `otpauth://` URI, algorithm, digits, type**.
4. Shows a **live code** computed in the browser, so you can check it against Google Authenticator *before* you delete anything.

## Quick start

1. **Download** [`authenticator-export-decoder.html`](authenticator-export-decoder.html) ([raw](https://github.com/matthewboff/authenticator-export-decoder/raw/main/authenticator-export-decoder.html)) and open it in a browser. Double-clicking works; there's no server and no install.
2. On your phone, open **Google Authenticator → ⋮ / menu → Transfer accounts → Export accounts**, choose the accounts, and **screenshot the QR code**.
   - On Android the export screen often blocks screenshots. Photograph it with another device.
   - Large exports are split into several QR codes. Capture all of them.
3. **Drop the image(s)** onto the page, click to choose files, or paste from the clipboard.
4. Click **Show** next to a setup key. Check that the **live code matches** Google Authenticator.
5. Add it to your new app. For **Apple Passwords** (iOS 18+ / macOS Sequoia+):
   *Passwords → the site's entry → Edit → Add Verification Code → Enter Setup Key* → paste the key.
6. Confirm the new app produces the same codes for a minute or two, then remove the account from Google Authenticator.
7. **Close the tab and delete the screenshots.**

## Privacy and security model

A secret in plain text is as good as the account's second factor, so the tool is designed to keep it on your screen and nowhere else:

| Property | How |
|---|---|
| **No network** | A strict `Content-Security-Policy` (`default-src 'none'`) blocks every request, including `fetch`, images, fonts and WebSockets. You can check the `<meta>` tag at the top of the file or watch the Network tab in DevTools. |
| **No storage** | No cookies, `localStorage`, IndexedDB or analytics. Reloading the page clears everything. |
| **No CDN** | Both decoders (jsQR, ZXing-WASM) are inlined, so nothing is fetched when the page opens. |
| **Auditable** | One file. The readable app code is in [`src/template.html`](src/template.html), and [`scripts/build.py`](scripts/build.py) shows exactly how the bundle is made. |
| **Masked by default** | Secrets show as dots until you click **Show**. |

**Still your responsibility:**
- Run it on a machine you trust, and prefer a browser profile without extensions that read page content.
- Don't upload the export screenshot to cloud chats, online QR decoders or shared drives.
- Delete the screenshot afterwards. Check your photo library's "recently deleted" folder and cloud sync too.
- Moving TOTP into a password manager puts password and second factor in one place. That is convenient, but weaker than keeping them separate if the vault account is compromised.
- Only use it on accounts you own or are authorized to manage. If the account is a shared or company one, check your security policy first.

## How the decoding works

The export QR contains `otpauth-migration://offline?data=<base64>`. The payload is a protobuf `MigrationPayload`:

| Field | Meaning |
|---|---|
| `otp_parameters[]` | one entry per account |
| ├ `secret` (bytes) | raw secret → shown as base32 |
| ├ `name`, `issuer` | labels |
| ├ `algorithm` | 1 SHA1 · 2 SHA256 · 3 SHA512 · 4 MD5 |
| ├ `digits` | 1 → 6 digits · 2 → 8 digits |
| └ `type` / `counter` | 1 HOTP · 2 TOTP |
| `version`, `batch_size`, `batch_index`, `batch_id` | for multi-QR exports |

A small hand-written protobuf reader parses it, the base32 encoder turns the secret into a setup key, and the live code is a standard RFC 6238 TOTP computed with the Web Crypto API.

**QR reading** tries [jsQR](https://github.com/cozmo/jsQR) first, then [ZXing-C++ (WASM)](https://github.com/Sec-ant/zxing-wasm), at several scales, with and without contrast stretching, and flattens transparent PNGs onto white. That covers very dense codes (30+ accounts), inverted dark-mode screens, and rotated or noisy photos.

## Troubleshooting

| Symptom | Try |
|---|---|
| "no QR code found" | Crop to just the QR, or use a screenshot instead of a photo of a screen. Check the size in the message: a tiny image has too few pixels per QR module. |
| "QR found, but it is not a Google Authenticator export" | It's a normal single-account QR. The secret is already in its `secret=` parameter. |
| Only some accounts appear | Large exports are split into several QR codes. Upload all of them (the page shows "batch 1 of N"). |
| Live code shows `n/a` | Web Crypto is unavailable. Open the file in a current Chrome, Firefox, Edge or Safari. |
| Live code differs from Google Authenticator | Check that the device clock is correct. Also check the algorithm and digits row (non-default settings are supported, but not every app accepts them). |

## Build from source

```bash
git clone https://github.com/matthewboff/authenticator-export-decoder.git
cd authenticator-export-decoder
npm install                 # pulls jsqr + zxing-wasm (build-time only)
python3 scripts/build.py    # writes authenticator-export-decoder.html
```

Optional test:

```bash
pip install qrcode pillow playwright && playwright install chromium
python3 scripts/make_sample_qr.py examples/sample-export.png   # fake accounts
python3 scripts/smoke_test.py                                 # headless decode check
```

Try it without touching real data: drop [`examples/sample-export.png`](examples/sample-export.png) onto the page. It contains three **fake** accounts.

## Limitations

- Reads Google Authenticator's export format only. It doesn't decode other apps' backup formats.
- It doesn't write to any app. You paste the setup key yourself.
- A screenshot of a screenshot, heavy glare or very low resolution can still defeat QR detection.
- No guarantee for every phone or browser combination. If a case fails, please open an issue with the image dimensions (not the image).

## License

[MIT](LICENSE). Bundled third-party code is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) (jsQR: Apache-2.0, zxing-wasm: MIT, ZXing-C++: Apache-2.0).

> **Disclaimer:** provided as-is. Use it only on accounts you own or are authorized to manage. Never post real export QR codes, screenshots or setup keys in issues or anywhere public.
