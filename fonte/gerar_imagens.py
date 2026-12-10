# -*- coding: utf-8 -*-
"""Gera og-image.jpg (1200x630), apple-touch-icon.png (180) e favicon-32.png.

O ambiente de geração não tem as fontes do site (Instrument Serif e Albert Sans),
então usa as mais parecidas instaladas: Bitter (títulos) e Inter (texto).
Ajuste os caminhos abaixo se rodar em outro computador.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import build as B

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "..", "site")

BITTER = "/usr/share/fonts/truetype/google-fonts/ofl/bitter/Bitter[wght].ttf"
BITTER_IT = "/usr/share/fonts/truetype/google-fonts/ofl/bitter/Bitter-Italic[wght].ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
INTER_MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

PAPEL = (247, 243, 238)
LINHO = (236, 229, 220)
SALVIA = (98, 115, 94)
FLORESTA = (75, 90, 72)
ARGILA = (61, 85, 96)
TINTA = (42, 35, 29)


def fonte(caminho, tam, variacao=None):
    try:
        f = ImageFont.truetype(caminho, tam)
        if variacao:
            try:
                f.set_variation_by_name(variacao)
            except Exception:
                pass
        return f
    except OSError:
        return ImageFont.load_default()


def cantos(img, raio):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], raio, fill=255)
    img.putalpha(m)
    return img


def estrela(d, x, y, r, cor):
    d.ellipse([x - r, y - r, x + r, y + r], fill=cor)


def og():
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), PAPEL)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 360, H], fill=(231, 221, 208))

    # foto central (rosto no meio: a miniatura quadrada do WhatsApp corta o centro)
    foto = Image.open(os.path.join(AQUI, "fotos", "original-hero-poltrona.png")).convert("RGB")
    fw, fh = 440, 540
    # recorte em volta do rosto
    cx, cy = 400, 620
    escala = 1.15
    cw, ch = int(fw * escala), int(fh * escala)
    box = (cx - cw // 2, max(0, cy - ch // 2 - 40), cx + cw // 2, max(0, cy - ch // 2 - 40) + ch)
    foto = foto.crop(box).resize((fw, fh), Image.LANCZOS)
    foto = cantos(foto.convert("RGBA"), 4)
    fx, fy = (W - fw) // 2, (H - fh) // 2
    im.paste(foto, (fx, fy), foto)

    # coluna esquerda: nome e profissão
    f_nome = fonte(BITTER, 50, "Regular")
    f_prof = fonte(INTER, 20)
    x0 = 52
    d.text((x0, 196), "Sara", font=f_nome, fill=TINTA)
    d.text((x0, 252), "Lopes", font=f_nome, fill=TINTA)
    linhas = ["Constelação", "Sistêmica e", "Hipnose", "Terapêutica"]
    for i, l in enumerate(linhas):
        d.text((x0, 334 + i * 28), l, font=f_prof, fill=FLORESTA)

    # coluna direita: frase, cidade e selo
    f_frase = fonte(BITTER_IT, 30, "Italic")
    f_cid = fonte(INTER, 19)
    f_selo = fonte(INTER_MED, 18)
    x1 = fx + fw + 50
    for i, l in enumerate(["Sabedoria", "para liberar", "bloqueios"]):
        d.text((x1, 180 + i * 38), l, font=f_frase, fill=TINTA)
    d.text((x1, 312), "Ribeirão Preto/SP", font=f_cid, fill=FLORESTA)
    d.text((x1, 338), "e online", font=f_cid, fill=FLORESTA)
    selo = "Agende pelo WhatsApp"
    tw = d.textlength(selo, font=f_selo)
    d.rectangle([x1, 392, x1 + tw + 40, 438], fill=SALVIA)
    d.text((x1 + 20, 403), selo, font=f_selo, fill=(255, 255, 255))

    im.save(os.path.join(SAIDA, "og-image.jpg"), "JPEG", quality=86, optimize=True, progressive=True)


def icone(tam, nome):
    escala = 4
    T = tam * escala
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    raio = int(T * 0.22) if tam >= 100 else T // 2
    d.rounded_rectangle([0, 0, T - 1, T - 1], raio, fill=SALVIA + (255,))
    # pequena constelação: três pontos ligados
    p = [(T * 0.30, T * 0.66), (T * 0.50, T * 0.32), (T * 0.72, T * 0.58)]
    d.line([p[0], p[1], p[2]], fill=(220, 226, 214, 255), width=max(2, int(T * 0.035)))
    for i, (x, y) in enumerate(p):
        r = T * (0.085 if i == 1 else 0.065)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 226, 214, 255) if i == 1 else (245, 238, 227, 255))
    im = im.resize((tam, tam), Image.LANCZOS)
    if tam >= 100:
        fundo = Image.new("RGB", (tam, tam), SALVIA)
        fundo.paste(im, (0, 0), im)
        fundo.save(os.path.join(SAIDA, nome))
    else:
        im.save(os.path.join(SAIDA, nome))


def icones():
    """Usa os ícones com a logo (pasta icones/) se existirem; senão desenha um simples."""
    import shutil
    pasta = os.path.join(AQUI, "icones")
    for nome, tam in (("apple-touch-icon.png", 180), ("favicon-32.png", 32)):
        origem = os.path.join(pasta, nome)
        if os.path.exists(origem):
            shutil.copy(origem, os.path.join(SAIDA, nome))
        else:
            icone(tam, nome)


def og_final():
    """Usa a arte feita em og/compartilhamento.html (og/og-image.jpg) se existir."""
    import shutil
    pronta = os.path.join(AQUI, "og", "og-image.jpg")
    if os.path.exists(pronta):
        shutil.copy(pronta, os.path.join(SAIDA, "og-image.jpg"))
    else:
        og()


if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True)
    og_final()
    icones()
    print("og-image.jpg, apple-touch-icon.png e favicon-32.png gerados")
