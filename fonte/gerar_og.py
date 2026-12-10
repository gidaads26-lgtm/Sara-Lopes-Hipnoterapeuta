# -*- coding: utf-8 -*-
"""Gera og/og-image.jpg (1200x630) a partir de og/compartilhamento.html.

Precisa de Python com Playwright e um Chrome instalado. Ajuste CHROME se
o Chrome estiver em outro caminho. Depois rode o build.py normalmente.
"""
import asyncio
import os
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
CHROME = "/usr/bin/google-chrome"


async def gerar():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        await pg.goto("file://" + os.path.join(AQUI, "og", "compartilhamento.html"))
        await pg.wait_for_timeout(400)
        png = os.path.join(AQUI, "og", "og-image.png")
        await pg.screenshot(path=png)
        await b.close()
    Image.open(png).convert("RGB").save(os.path.join(AQUI, "og", "og-image.jpg"), "JPEG", quality=86, optimize=True, progressive=True)
    os.remove(png)
    print("og/og-image.jpg gerado")


if __name__ == "__main__":
    asyncio.run(gerar())
