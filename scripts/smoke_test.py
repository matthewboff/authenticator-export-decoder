#!/usr/bin/env python3
"""Headless smoke test: load the page, upload the sample QR, check decoded setup keys.

Usage:  pip install playwright && playwright install chromium
        python3 scripts/smoke_test.py
"""
import asyncio, pathlib
from playwright.async_api import async_playwright

root = pathlib.Path(__file__).resolve().parent.parent
EXPECTED = ["JBSWY3DPEHPK3PXP", "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto((root / "authenticator-export-decoder.html").as_uri())
        await page.set_input_files("#file", str(root / "examples" / "sample-export.png"))
        await page.wait_for_selector(".acc", timeout=15000)
        await page.click("#toggleAll")
        text = await page.inner_text("#out")
        await b.close()
    assert not errors, errors
    for key in EXPECTED:
        assert key in text, f"missing {key}"
    print("OK:", len(EXPECTED), "expected keys found")

asyncio.run(main())
