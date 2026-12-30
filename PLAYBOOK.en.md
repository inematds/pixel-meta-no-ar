# Playbook: from an empty folder to a live pixel

How to build this kit from scratch, with Claude Code or Codex. If you only want to use it, follow the [README](README.en.md).

## What you will have at the end

```
pixel-meta-no-ar/
├── pixel.py                      creates the code and checks the site
├── modelos/
│   ├── pixel-com-aviso.html      the code with the cookie notice
│   ├── privacidade.md            the text for the privacy page (also .en, .es)
│   └── PixelMeta.tsx             the call for Next.js
├── exemplo/site/                 five practice pages, three with errors
├── testes/teste_pixel.py         24 tests
└── FICHA.en.md                    the check you do yourself
```

```
visit → is there a saved choice?
            ├─ no        → shows the notice, nothing goes to Meta
            ├─ rejected  → nothing is loaded
            └─ accepted  → downloads fbevents.js → autoConfig → init → PageView
```

## Step 1. Folder and rules

```bash
mkdir pixel-meta-no-ar && cd pixel-meta-no-ar && git init
mkdir -p modelos exemplo/site testes
```

Ask the AI:

> Let's create a kit in Python 3.9+, using only the standard library. Rules: never write a real pixel ID in a project file, use FB_PIXEL_ID instead; never show the full ID on the screen; do not ask for a password or key.

## Step 2. The code with the notice

> Create modelos/pixel-com-aviso.html. It is a script block with the Meta pixel base code inside a function that only runs after the person clicks Accept. Before that, no request goes to Meta. The cookie notice must be in English. It has Reject, Accept and Manage, with Reject and Accept the same size. The window where the person manages the choice is called Cookie preferences. The choice is stored in localStorage. Expose pixelMeta.abrir() to reopen the notice and pixelMeta.evento(nome, dados), which only sends if the person accepted. When someone rejects after accepting, call fbq('consent','revoke') and delete _fbp and _fbc. Do not use the noscript image.

**Proof:** open the page with the browser's Network tab open and filter by `facebook`. The list stays empty until you click Accept.

## Step 3. The generator

> Create the command `pixel.py gerar --id`. It validates the ID (numbers only, 14 to 17), replaces FB_PIXEL_ID in the template, accepts --idioma pt, en or es, and saves in pixel-pronto/. Do not overwrite anything without --trocar.

```bash
python3 pixel.py gerar --id FB_PIXEL_ID
```

**Proof:** the command above must refuse, because the example ID is not a number.

## Step 4. The checker

> Create the command `pixel.py conferir`, which accepts a web address or a folder. For each page, say: does it have the main code? Is the ID valid and does it appear once? Does PageView appear once? Does the pixel wait for consent? Is there a noscript image? Is autoConfig turned off? Is there personal data in init? For a folder, count how many pages have the pixel and list the ones that don't. Ignore code inside comments. If the page calls pixel-meta.js, open that file and check what is in it, without leaving the site folder. The name alone in the text does not count, and a missing file is an error.

## Step 5. The practice site

> Create five pages for a made-up bakery in exemplo/site, written in Portuguese: the home page and the privacy page done correctly, one with the code pasted twice, one without a pixel and one with the example ID. Use a number that belongs to no one, such as 000000000000001.

```bash
python3 pixel.py conferir exemplo/site
```

**Proof:** you see `4 de 5 páginas têm o pixel.` (4 of 5 pages have the pixel.)

## Step 6. The tests

> Write the tests with unittest. Every case that says right or wrong goes through three inputs: a right one, a wrong one and the right one written in a different way.

```bash
python3 -m unittest discover -s testes -p 'teste_*.py'
```

**Proof:** `Ran 24 tests` and `OK`.

## Step 7. On your site

1. Create the pixel in Meta and copy the ID.
2. Create the privacy page and run `python3 pixel.py gerar --id SEU_ID --idioma en --privacidade /privacy/`
3. Put the code in the template that all your pages share.
4. `python3 pixel.py conferir pasta-do-site`
5. Publish and test with the [checklist](FICHA.en.md).

## Step 8. From time to time

New pages are often created without the pixel. Once a month, or after changing the site, run the checker again. To schedule it on Linux, on the 1st of every month at 9 a.m.:

```bash
0 9 1 * * cd /caminho/pixel-meta-no-ar && python3 pixel.py conferir https://seusite.com >> conferencia.txt
```
