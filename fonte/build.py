# -*- coding: utf-8 -*-
"""
Gera o site da Sara Lopes.

Como usar:
    python3 build.py

Edite os dados logo abaixo (nome, WhatsApp, endereço, domínio, depoimentos,
formação) e rode o comando. O resultado sai em ../site/index.html.
Para trocar uma foto, substitua o arquivo em fotos/ mantendo o mesmo nome
(ou mude o nome no dicionário FOTOS) e rode de novo.
"""
import base64
import datetime
import html
import json
import os
import re
import subprocess
import sys
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "..", "site")

# ------------------------------------------------------------------
# DADOS DA PROFISSIONAL
# ------------------------------------------------------------------
NOME = "Sara Lopes"
PRIMEIRO_NOME = "Sara"
PROFISSAO = "Constelação Sistêmica e Hipnose Terapêutica"
LEMA = "Sabedoria para liberar bloqueios"

WHATSAPP = "5516991649001"          # DDI + DDD + número, só dígitos
INSTAGRAM = "https://www.instagram.com/sara.terapiaholistica/"
INSTAGRAM_USUARIO = "sara.terapiaholistica"
GOOGLE_NEGOCIO = (
    "https://www.google.com/maps/place/Constela%C3%A7%C3%A3o+Sist%C3%AAmica,"
    "+Hipnose+Terap%C3%AAutica-+Sara+Lopes/@-21.2154573,-47.7871828,17z/"
    "data=!3m1!4b1!4m6!3m5!1s0x94b9b96d96c175d1:0xbab65631fc387373!8m2!3d-21.2154573"
    "!4d-47.7871828!16s%2Fg%2F11mlgp408k"
)

RUA = "R. Benedito Milani, 316"
BAIRRO = "City Ribeirão"
CIDADE = "Ribeirão Preto"
UF = "SP"
CEP = "14021-500"
LATITUDE = -21.2154573
LONGITUDE = -47.7871828

# Endereço final do site (sem barra no fim). Troque quando o domínio existir.
DOMINIO = "https://sara-lopes-hipnoterapeuta.vercel.app"
OG_VERSAO = 5   # aumente a cada troca da imagem de compartilhamento

# Formação: deixe a lista vazia até ter os dados. Cada item vira uma linha
# na seção "Quem sou eu". Exemplo:
#   FORMACAO = ["Constelação Sistêmica pelo Instituto X", "Hipnose Clínica pela Escola Y"]
FORMACAO = []

# Depoimentos reais (até 3). Lista vazia = seção escondida.
# Os atuais foram copiados das avaliações públicas do perfil da Sara no Google
# (texto como a pessoa escreveu, sem os emojis). "foto" é opcional: nome de um
# arquivo em fotos/. Sem foto, aparece um círculo com a inicial.
DEPOIMENTOS = [
    {"nome": "Tatiana A.", "tema": "Avaliação no Google", "nota": 5,
     "texto": "A Sara é incrível. Existe uma Tatiana antes e outra muito melhor depois de conhecer a Sara. Só gratidão!"},
    {"nome": "Fernanda R.", "tema": "Avaliação no Google", "nota": 5,
     "texto": "Sara é uma excelente profissional. Empática e ética. Além de ser muito acolhedora, humana e sensível. Recomendo a todos!"},
    {"nome": "Maryalda P.", "tema": "Avaliação no Google", "nota": 5,
     "texto": "A Sara é uma profissional excelente, muito sensível e acolhedora!! Super indico seu atendimento!!"},
]

FOTOS = {
    "hero": "hero.jpg",        # retrato de óculos, sentada à mesa
    "sobre": "sobre.jpg",      # Quem sou eu (vertical)
    "local": "local.jpg",      # sala do consultório
    "sala2": "sala2.jpg",      # sala com o armário azul
    "reiki": "reiki.jpg",      # atendimento de reiki
    "hipnose": "hipnose.jpg",  # atendimento de hipnose
}

MSG_AGENDAR = f"Olá, {PRIMEIRO_NOME}! Vim pelo site e gostaria de agendar uma consulta de avaliação."
MSG_DUVIDA = f"Olá, {PRIMEIRO_NOME}! Vim pelo site e tenho uma dúvida antes de agendar."

DESCRICAO = (
    "Terapeuta holística em Ribeirão Preto/SP e online: constelação sistêmica, hipnose "
    "terapêutica, reiki e radiestesia para relacionamentos, conflitos e padrões que se repetem."
)
# ------------------------------------------------------------------


def data_uri(nome):
    caminho = os.path.join(AQUI, "fotos", nome)
    with open(caminho, "rb") as f:
        dados = base64.b64encode(f.read()).decode()
    tipo = "image/png" if nome.lower().endswith(".png") else "image/jpeg"
    return f"data:{tipo};base64,{dados}"


def esc(t):
    return html.escape(t, quote=True)


def bloco_formacao():
    if not FORMACAO:
        return ""
    itens = "".join(f"<li>{esc(i)}</li>" for i in FORMACAO)
    return f'<ul class="formacao" data-reveal="fade">{itens}</ul>'


def bloco_depoimentos():
    deps = [d for d in DEPOIMENTOS if d.get("texto")][:3]
    if not deps:
        return ""
    cards = []
    for i, d in enumerate(deps):
        if d.get("foto"):
            avatar = f'<img class="dep-foto" src="{data_uri(d["foto"])}" alt="Foto de {esc(d["nome"])}" width="56" height="56" >'
        else:
            avatar = f'<span class="dep-inicial" aria-hidden="true">{esc(d["nome"][:1].upper())}</span>'
        nota = int(d.get("nota") or 0)
        estrelas = ""
        if nota:
            estrelas = (f'<span class="dep-nota" role="img" aria-label="Nota {nota} de 5">'
                        + '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5l2.6 5.6 6.1.7-4.5 4.2 1.2 6-5.4-3-5.4 3 1.2-6-4.5-4.2 6.1-.7z"/></svg>' * nota
                        + '</span>')
        cards.append(
            f'''<figure class="dep-card" data-reveal="item" style="--i:{i}">
          {estrelas}
          <blockquote><p>{esc(d["texto"])}</p></blockquote>
          <figcaption>{avatar}<span><strong>{esc(d["nome"])}</strong><small>{esc(d.get("tema",""))}</small></span></figcaption>
        </figure>'''
        )
    return f'''
  <section class="secao depoimentos" id="depoimentos" aria-labelledby="t-depoimentos">
    <div class="wrap">
      <span class="ornamento" data-reveal="linha" aria-hidden="true"></span>
      <h2 class="titulo centro" id="t-depoimentos" data-palavras>Quem passou por aqui</h2>
      <p class="lead centro" data-reveal="fade">Avaliações deixadas no perfil da Sara no Google. Cada pessoa vive o processo de um jeito, e nenhum relato é garantia de resultado.</p>
      <div class="dep-grade dep-{len(deps)}">
        {"".join(cards)}
      </div>
      <p class="centro dep-mais" data-reveal="fade"><a class="link-sub" href="{esc(GOOGLE_NEGOCIO)}" data-g target="_blank" rel="noopener">Ver todas as avaliações no Google</a></p>
    </div>
  </section>'''


def jsonld():
    dados = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "name": NOME,
        "description": DESCRICAO,
        "url": DOMINIO + "/",
        "image": f"{DOMINIO}/og-image.jpg",
        "telephone": "+" + WHATSAPP,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": RUA + ", " + BAIRRO,
            "addressLocality": CIDADE,
            "addressRegion": UF,
            "postalCode": CEP,
            "addressCountry": "BR",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": LATITUDE, "longitude": LONGITUDE},
        "areaServed": [CIDADE, "Online"],
        "sameAs": [INSTAGRAM, GOOGLE_NEGOCIO],
        "founder": {"@type": "Person", "name": NOME, "jobTitle": PROFISSAO},
    }
    return json.dumps(dados, ensure_ascii=False, indent=2)


def main():
    with open(os.path.join(AQUI, "template.html"), encoding="utf-8") as f:
        t = f.read()

    trocas = {
        "NOME": esc(NOME),
        "PRIMEIRO_NOME": esc(PRIMEIRO_NOME),
        "PROFISSAO": esc(PROFISSAO),
        "LEMA": esc(LEMA),
        "WHATSAPP": WHATSAPP,
        "WA_AGENDAR": "https://wa.me/%s?text=%s" % (WHATSAPP, urllib.parse.quote(MSG_AGENDAR)),
        "WA_DUVIDA": "https://wa.me/%s?text=%s" % (WHATSAPP, urllib.parse.quote(MSG_DUVIDA)),
        "MSG_AGENDAR": esc(MSG_AGENDAR),
        "MSG_DUVIDA": esc(MSG_DUVIDA),
        "MSG_AGENDAR_JS": json.dumps(MSG_AGENDAR, ensure_ascii=False),
        "MSG_DUVIDA_JS": json.dumps(MSG_DUVIDA, ensure_ascii=False),
        "PRIMEIRO_NOME_JS": json.dumps(PRIMEIRO_NOME, ensure_ascii=False),
        "INSTAGRAM": INSTAGRAM,
        "INSTAGRAM_USUARIO": esc(INSTAGRAM_USUARIO),
        "GOOGLE_NEGOCIO": esc(GOOGLE_NEGOCIO),
        "RUA": esc(RUA),
        "BAIRRO": esc(BAIRRO),
        "CIDADE": esc(CIDADE),
        "UF": UF,
        "CEP": CEP,
        "DOMINIO": DOMINIO,
        "OG_VERSAO": str(OG_VERSAO),
        "DESCRICAO": esc(DESCRICAO),
        "ANO": str(datetime.date.today().year),
        "FORMACAO": bloco_formacao(),
        "DEPOIMENTOS": bloco_depoimentos(),
        "JSONLD": jsonld(),
    }
    for chave, nome in FOTOS.items():
        trocas["IMG_" + chave.upper()] = data_uri(nome)

    def troca(m):
        chave = m.group(1)
        if chave not in trocas:
            raise KeyError("Marcador sem valor no build.py: " + chave)
        return trocas[chave]

    saida = re.sub(r"\{\{([A-Z0-9_]+)\}\}", troca, t)
    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, "index.html"), "w", encoding="utf-8") as f:
        f.write(saida)
    print("site/index.html gerado (%d KB)" % (len(saida.encode()) // 1024))

    # imagem de compartilhamento e ícones
    subprocess.run([sys.executable, os.path.join(AQUI, "gerar_imagens.py")], check=True)


if __name__ == "__main__":
    main()
