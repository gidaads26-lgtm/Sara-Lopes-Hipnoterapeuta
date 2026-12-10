# Site da Sara Lopes

Site de uma página da Sara Lopes (Constelação Sistêmica e Hipnose Terapêutica, Ribeirão Preto/SP).

## Pastas

- `site/`: é o que vai para a hospedagem (`index.html`, `og-image.jpg`, `apple-touch-icon.png`, `favicon-32.png`).
- `fonte/`: é onde se edita.
  - `template.html`: layout, estilos, efeitos e textos.
  - `build.py`: dados da profissional, formação, depoimentos, domínio e fotos.
  - `gerar_imagens.py`: copia a imagem de compartilhamento e os ícones para `site/`.
  - `og/compartilhamento.html`: a arte da prévia do WhatsApp (1200×630). Depois de editar, rode `python3 gerar_og.py` (precisa de Playwright e Chrome) e em seguida o `build.py`.
  - `fotos/`: fotos usadas no site e os originais (`original-*.png`).
- `vercel.json`: publica a pasta `site/` na Vercel, sem etapa de build.
- `fonte/logo-sara.svg`: a logo em vetor, nas cores do site.
- `fonte/icones/`: ícone da aba e da tela inicial do celular, feitos a partir da logo.

## Como atualizar

1. Abra `fonte/build.py` e altere o que precisar no topo do arquivo:
   - `DOMINIO`: endereço final do site, sem barra no fim;
   - `FORMACAO`: lista de cursos e instituições (vazia, a biografia não cita cursos);
   - `DEPOIMENTOS`: até 3 depoimentos reais e autorizados (vazia, a seção fica escondida);
   - `WHATSAPP`, `INSTAGRAM`, `GOOGLE_NEGOCIO` e o endereço.
2. Para trocar uma foto, coloque o arquivo novo em `fonte/fotos/` com o mesmo nome (`hero.jpg`, `sobre.jpg`, `local.jpg`, `sala2.jpg`, `reiki.jpg`, `hipnose.jpg`). Use JPG com no máximo 1000px de largura.
3. Rode, dentro de `fonte/`:

   ```
   python3 build.py
   ```

   O comando gera `site/index.html` com as fotos embutidas, mais a imagem de compartilhamento e os ícones. Precisa de Python 3 com a biblioteca Pillow (`pip install pillow`).

## Publicação na Vercel

O projeto já está pronto: o `vercel.json` publica a pasta `site/` como site estático, sem instalação nem etapa de build. A pasta `fonte/` fica no repositório, mas não vai para o ar.

1. Na Vercel, clique em **Add New > Project** e importe o repositório `Sara-Lopes-Hipnoterapeuta`.
2. Deixe **Framework Preset** como **Other** e não mude mais nada. Clique em **Deploy**.
3. Depois do deploy, confira o endereço que a Vercel deu ao projeto. O `build.py` já está com o domínio próprio, `https://www.saralopeshipnoterapeuta.com.br`. Se o endereço for outro (ou quando ligar um domínio próprio), troque `DOMINIO` no `build.py`, rode `python3 build.py`, faça o commit e o push: a Vercel publica sozinha a cada push.
4. Abra o site publicado, veja o código da página e confira que `og:image` aponta para o domínio certo.
5. O WhatsApp guarda a prévia em cache: a cada troca da imagem de compartilhamento, aumente `OG_VERSAO` no `build.py`. Para testar, mande o link com `?v=` e o número atual no fim.

## Versões anteriores

A pasta `fonte/versoes/` guarda os visuais anteriores: `template-constelacao.html` e `template-sala-de-estar.html`. Para voltar a um deles, copie o arquivo por cima de `fonte/template.html` e rode o build.
