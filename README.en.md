# Pixel da Meta no Ar

[![Pixel da Meta no Ar: they clicked your ad, now what?](guia/assets/banner-en.jpg)](https://inematds.github.io/pixel-meta-no-ar/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

You want to know what happens on your website after someone clicks your ad. Pixel da Meta no Ar is a guide with a free kit for people who have a website and advertise on Instagram and Facebook. It shows how to create the pixel, builds the code with a cookie notice, checks that every page has the pixel and explains why it works. You need a website, a Meta ad account and, for the easiest way, Claude Code or Codex.

## 📖 User guide

Full guide: **https://inematds.github.io/pixel-meta-no-ar/guia/en/** · Build from scratch: **[PLAYBOOK.en.md](PLAYBOOK.en.md)** · Checklist to tick off: **[FICHA.en.md](FICHA.en.md)**

## Ask your AI to do it with you

```
Read the repository https://github.com/inematds/pixel-meta-no-ar (README and pixel.py). Explain to me in simple language what the kit does and what it does not do. Do not change anything before I say yes.
After I say yes:
1. Download the kit into a folder separate from my website and run the tests.
2. Check whether my website already has a Meta pixel. If it does, tell me and do not add another one.
3. Ask me for the pixel ID (numbers only). Never ask me for a password or a key.
4. Generate the code with a cookie notice in English, pointing to my privacy page (if there is none, create it with the text from the kit). Show me where it will go and only change the website after I say yes.
5. Put a "Cookie preferences" link in the footer, on every page.
6. Check all the pages and tell me how many have the pixel and which ones are missing it.
7. Guide me through the test with Meta's Test events screen.
Do not publish the website unless I ask.
```

## How much it costs

The guide, the kit and creating the pixel are free. You pay for the ads, if you advertise, and for your website, if it has a monthly fee. The AI help uses the Claude or ChatGPT subscription you already have: check the price on the official website. The kit does not use any pay-per-use service.

## What's in the kit

This kit is for putting the Meta pixel on your website the right way and knowing that it is working. For that, you get:

**A program (`pixel.py`):**

| Part | What it is for | Command |
|---|---|---|
| Code builder | Puts together your number, the cookie notice (Portuguese, English or Spanish) and the pixel that waits for a yes | `gerar` |
| Website checker | Looks at a live page or a folder and says what is right, what is missing and what is repeated | `conferir` |

**And what comes with it:**

- **[Privacy text](modelos/privacidade.en.md)**: a template for you to adjust, in Portuguese, English and Spanish.
- **[Component for Next.js](modelos/PixelMeta.tsx)**: loads the generated file in the main layout.
- **[Checklist](FICHA.en.md)**: what to tick off, from creation to testing.
- **[Practice website](exemplo/site-en/)**: a pretend bakery with three mistakes made on purpose, in Portuguese, English and Spanish.
- **[Playbook](PLAYBOOK.en.md)**: how to build the kit starting from an empty folder.
- **[25 tests](testes/)**: check that the program works on your computer.

---

## Technical installation

A single file, using only the standard library of Python 3.9+. Tested on Linux, with Python 3.12, on 30/12/2026.

```bash
git clone https://github.com/inematds/pixel-meta-no-ar
cd pixel-meta-no-ar
python3 -m unittest discover -s testes -p 'teste_*.py'
python3 pixel.py conferir exemplo/site-en
```

The last command shows `4 de 5 páginas têm o pixel.` (4 of 5 pages have the pixel.) and the mistakes planted in the practice website. It exits with code 1 on purpose, because it found a problem.

### Generate the code

Replace `SEU_ID` with the number copied from Events Manager and `/privacy/` with the address of your privacy page. Don't have the page yet? First adjust the text in [modelos/privacidade.en.md](modelos/privacidade.en.md).

```bash
python3 pixel.py gerar --id SEU_ID --idioma en --privacidade /privacy/
```

It creates the `pixel-pronto/` folder with `pixel-meta.html` (paste it before `</head>`, on every page) and `privacidade.md`, in the same language as the notice. In the command above, `pt` means Portuguese; for English, use `en`. The notice points to the address given in `--privacidade`: that page must exist on your website.

| Option | What it does |
|---|---|
| `--idioma pt`, `en` or `es` | language of the cookie notice |
| `--privacidade /endereco/` | your website's privacy page, which the notice points to |
| `--formato js` | generates `pixel-meta.js`, to be loaded as a file (Next.js and similar) |
| `--saida pasta` | a different output folder |
| `--trocar` | replaces what was already generated; without it, nothing is overwritten |

In the website footer, add a button so people can change their mind:

```html
<button type="button" onclick="pixelMeta.abrir()">Cookie preferences</button>
```

### Next.js

1. Create the privacy page, if it does not exist yet, with the adjusted text from [modelos/privacidade.en.md](modelos/privacidade.en.md). Write down its address.
2. `python3 pixel.py gerar --id SEU_ID --idioma en --formato js --privacidade /privacy/` and copy only `pixel-meta.js` to the `public/` folder. Before running it, replace `SEU_ID` with the number copied from Events Manager and `/privacy/` with the address you wrote down.
3. Copy `modelos/PixelMeta.tsx` to `components/` and put `<PixelMeta />` in the main layout, inside `<body>`.

Checked on an exported Next.js website, on 30/12/2026: notice on the first visit, nothing requested from Meta before the yes, and 5 of 5 pages recognized.

### Report an action

`pixelMeta.evento` only sends if the person accepted the cookies. The names are in [Meta's official list](https://developers.facebook.com/documentation/meta-pixel/reference). In the purchase example, `BRL` is the Brazilian real: use your own currency code.

```js
pixelMeta.evento('Purchase', { currency: 'BRL', value: 59.90 })
pixelMeta.evento('CompleteRegistration')
```

### Check

```bash
python3 pixel.py conferir https://seusite.com
python3 pixel.py conferir pasta-do-site
```

It exits with `0` if nothing is missing, `1` if something is missing and `2` if it could not look. The ID is shown with only its last 4 digits. The checker reads what is written in the HTML and in the kit's `pixel-meta.js`: it does not run the page, does not see what is inside Google Tag Manager and does not know whether Meta received anything.

## How it works inside

1. The page opens and the code looks for the choice saved in the browser.
2. With no choice saved, it shows the notice with Reject, Accept and Manage. Nothing is requested from Meta.
3. After a yes, it downloads `fbevents.js`, turns off automatic events (`autoConfig`), connects the ID and reports `PageView`.
4. If the person changes their mind, it sends `consent revoke` and deletes the `_fbp` and `_fbc` cookies.

**Meta's original code, for comparison:** it starts right away and includes a `noscript` image, which reports the visit without asking. The kit does not use that image.

```html
<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', 'FB_PIXEL_ID');
fbq('track', 'PageView');
</script>
```

**Website with a Content Security Policy (CSP):** Meta asks you to allow scripts from `https://connect.facebook.net`. Also allow connections and images from `https://www.facebook.com`.

**Website that changes pages without reloading (SPA):** according to the [documentation](https://developers.facebook.com/documentation/meta-pixel/implementation/tag_spa), the pixel already reports the address change. Do not add another `PageView` without testing.

## The process, from start to finish

| # | Step | Command or place | Who |
|---|---|---|---|
| 1 | Create the Web type dataset and copy the ID | Meta Events Manager | 🧠 you |
| 2 | Connect the dataset to the ad account. The account must be in the business portfolio or, if it belongs to an agency, use the dataset as a partner | Business settings → Accounts → Ad accounts | 🧠 you |
| 3 | See whether the website already has a pixel | `python3 pixel.py conferir https://seusite.com` | ⚙️ program |
| 4 | Generate the code and the privacy text (replace `SEU_ID` with the pixel number) | `python3 pixel.py gerar --id SEU_ID --idioma en --privacidade /privacy/` | ⚙️ program |
| 5 | Put it on the website, with the link in the footer | Claude Code or Codex, after your yes | 🧠 you + AI |
| 6 | Check all the pages | `python3 pixel.py conferir pasta-do-site` | ⚙️ program |
| 7 | Publish the website | the way you already do it | 🧠 you |
| 8 | Test with your own visit | Events Manager → Test events | 🧠 you |

## What was not tested

- The effect of the `autoConfig` line with a real pixel. It is in [Meta's documentation](https://developers.facebook.com/documentation/meta-pixel/advanced); we only checked that the code sends it before connecting the ID.
- The page view report on a website that changes screens without reloading.
- Bringing an ad account into the business portfolio, the step that stopped our installation.
- Windows and macOS.

## Sources

- [Meta pixel documentation](https://developers.facebook.com/documentation/meta-pixel/get-started), [consent](https://developers.facebook.com/documentation/meta-pixel/implementation/gdpr) and [advanced use](https://developers.facebook.com/documentation/meta-pixel/advanced).
- [ANPD cookie guide](https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia-orientativo-cookies-e-protecao-de-dados-pessoais.pdf) (from Brazil's data protection authority, in Portuguese), October 2022, pages 24, 25 and 33.

Independent kit, not affiliated with Meta. The cookie notice and the privacy text are a starting point, not legal advice. MIT License.
