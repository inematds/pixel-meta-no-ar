# Píxel de Meta en Marcha

[![Píxel de Meta en Marcha: hicieron clic en tu anuncio, ¿y después?](guia/assets/banner-es.jpg)](https://inematds.github.io/pixel-meta-no-ar/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Quieres saber qué pasa en tu sitio web después de que alguien hace clic en tu anuncio. Píxel de Meta en Marcha es una guía con un kit gratuito para quienes tienen un sitio web y se anuncian en Instagram y Facebook. Muestra cómo crear el píxel, arma el código con aviso de cookies, revisa si todas las páginas tienen el píxel y explica por qué funciona. Necesitas un sitio web, una cuenta publicitaria en Meta y, para la forma más fácil, Claude Code o Codex.

## 📖 Guía de uso

Guía completa: **https://inematds.github.io/pixel-meta-no-ar/guia/es/** · Construir desde cero: **[PLAYBOOK.es.md](PLAYBOOK.es.md)** · Para marcar: **[FICHA.es.md](FICHA.es.md)**

## Pide a tu IA que lo haga contigo

```
Lee el repositorio https://github.com/inematds/pixel-meta-no-ar (README y pixel.py). Explícame en lenguaje sencillo qué hace el kit y qué no hace. No cambies nada antes de que yo diga que sí.
Después de mi sí:
1. Descarga el kit en una carpeta separada de mi sitio web y ejecuta las pruebas.
2. Revisa si mi sitio web ya tiene un píxel de Meta. Si lo tiene, avísame y no pongas otro.
3. Pídeme el ID del píxel (solo números). Nunca me pidas contraseñas ni claves.
4. Genera el código con aviso de cookies y muéstrame dónde va a quedar. Solo cambia el sitio web si yo digo que sí.
5. Pon un enlace "Preferencias de cookies" en el pie de página y adapta el texto de privacidad del kit a mi sitio web.
6. Revisa todas las páginas y dime cuántas tienen el píxel y cuáles quedaron sin él.
7. Guíame en la prueba con la pantalla Probar eventos de Meta.
No publiques el sitio web si no te lo pido.
```

## Cuánto cuesta

La guía, el kit y la creación del píxel son gratis. Pagas los anuncios, si te anuncias, y tu sitio web, si tiene una mensualidad. La ayuda de la IA usa la suscripción de Claude o de ChatGPT que ya tienes: consulta el precio en el sitio oficial. El kit no usa servicios que se cobren por uso.

## Qué incluye el kit

Este kit sirve para que pongas el píxel de Meta en tu sitio web de la manera correcta y sepas que está funcionando. Para eso, recibes:

**Un programa (`pixel.py`):**

| Pieza | Para qué sirve | Comando |
|---|---|---|
| Armador del código | Une tu número, el aviso de cookies (portugués, inglés o español) y el píxel que espera el sí | `gerar` |
| Revisor del sitio web | Mira una página publicada o una carpeta y dice qué está bien, qué falta y qué está repetido | `conferir` |

**Y lo que viene incluido:**

- **[Texto de privacidad](modelos/privacidade.md)**: un modelo para adaptar.
- **[Pieza para Next.js](modelos/PixelMeta.tsx)**: llama al archivo generado en el diseño principal (layout).
- **[Ficha de revisión](FICHA.es.md)**: lo que hay que marcar, desde la creación hasta la prueba.
- **[Sitio web de práctica](exemplo/site/)**: una panadería ficticia con tres errores puestos a propósito.
- **[Playbook](PLAYBOOK.es.md)**: cómo construir el kit a partir de una carpeta vacía.
- **[19 pruebas](testes/)**: revisan si el programa funciona en tu computadora.

---

## Instalación técnica

Un solo archivo, que usa solo la biblioteca estándar de Python 3.9+. Probado en Linux, con Python 3.12, el 30/12/2026.

```bash
git clone https://github.com/inematds/pixel-meta-no-ar
cd pixel-meta-no-ar
python3 -m unittest discover -s testes -p 'teste_*.py'
python3 pixel.py conferir exemplo/site
```

El último comando muestra `3 de 4 páginas têm o pixel.` (3 de 4 páginas tienen el píxel.) y los errores puestos a propósito en el sitio web de práctica.

### Generar el código

```bash
python3 pixel.py gerar --id SEU_ID --privacidade /privacidade/
```

Crea la carpeta `pixel-pronto/` con `pixel-meta.html` (pégalo antes de `</head>`, en todas las páginas) y `privacidade.md`.

El idioma del aviso de cookies se elige con `--idioma es` para español.

| Opción | Qué hace |
|---|---|
| `--idioma pt`, `en` o `es` | idioma del aviso de cookies |
| `--formato js` | genera `pixel-meta.js`, para llamarlo como archivo (Next.js y similares) |
| `--saida pasta` | otra carpeta de salida |
| `--trocar` | reemplaza lo que ya se generó; sin esta opción, no se sobrescribe nada |

En el pie de página del sitio web, pon un botón para que la persona pueda cambiar de opinión:

```html
<button type="button" onclick="pixelMeta.abrir()">Preferencias de cookies</button>
```

### Avisar una acción

`pixelMeta.evento` solo envía si la persona aceptó las cookies. Los nombres están en la [lista oficial de Meta](https://developers.facebook.com/documentation/meta-pixel/reference).

```js
pixelMeta.evento('Purchase', { currency: 'BRL', value: 59.90 })
pixelMeta.evento('CompleteRegistration')
```

### Revisar

```bash
python3 pixel.py conferir https://seusite.com
python3 pixel.py conferir pasta-do-site
```

Termina con `0` si no falta nada, con `1` si falta algo y con `2` si no pudo revisar. El ID aparece solo con los últimos 4 números. El revisor lee lo que está escrito en el HTML: no ejecuta la página, no ve lo que está dentro de Google Tag Manager y no sabe si Meta recibió los datos.

## Cómo funciona por dentro

1. La página se abre y el código busca la elección guardada en el navegador.
2. Si no hay una elección, muestra el aviso con Rechazar, Aceptar y Administrar. No se le pide nada a Meta.
3. Con el sí, descarga `fbevents.js`, desactiva los eventos automáticos (`autoConfig`), activa el ID y avisa `PageView`.
4. Si la persona cambia de opinión, envía `consent revoke` y borra las cookies `_fbp` y `_fbc`.

**El código original de Meta, para comparar:** se activa de inmediato y trae una imagen `noscript`, que avisa la visita sin preguntar. El kit no usa esa imagen.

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

**Sitio web con política de seguridad de contenido (CSP):** Meta pide permitir scripts de `https://connect.facebook.net`. Permite también las conexiones e imágenes de `https://www.facebook.com`.

**Sitio web que cambia de página sin recargar (SPA):** según la [documentación](https://developers.facebook.com/documentation/meta-pixel/implementation/tag_spa), el píxel ya avisa el cambio de dirección. No agregues otro `PageView` sin probar.

## El proceso, de principio a fin

| # | Paso | Comando o lugar | Quién |
|---|---|---|---|
| 1 | Crear el conjunto de datos de tipo Web y copiar el ID | Administrador de eventos de Meta | 🧠 tú |
| 2 | Conectar el conjunto de datos a la cuenta publicitaria | Configuración del negocio | 🧠 tú |
| 3 | Ver si el sitio web ya tiene píxel | `python3 pixel.py conferir https://seusite.com` | ⚙️ programa |
| 4 | Generar el código y el texto de privacidad | `python3 pixel.py gerar --id SEU_ID` | ⚙️ programa |
| 5 | Ponerlo en el sitio web, con el enlace en el pie de página | Claude Code o Codex, con tu sí | 🧠 tú + IA |
| 6 | Revisar todas las páginas | `python3 pixel.py conferir pasta-do-site` | ⚙️ programa |
| 7 | Publicar el sitio web | de la forma que ya usas | 🧠 tú |
| 8 | Probar con tu propia visita | Administrador de eventos → Probar eventos | 🧠 tú |

## Qué no se probó

- El efecto de la línea `autoConfig` con un píxel real. Está en la [documentación de Meta](https://developers.facebook.com/documentation/meta-pixel/advanced); nosotros solo revisamos que el código la envíe antes de activar el ID.
- El aviso de página en un sitio web que cambia de pantalla sin recargar.
- La pieza de Next.js dentro de un proyecto publicado.
- Windows y macOS.

## Fuentes

- [Documentación del píxel de Meta](https://developers.facebook.com/documentation/meta-pixel/get-started), [consentimiento](https://developers.facebook.com/documentation/meta-pixel/implementation/gdpr) y [uso avanzado](https://developers.facebook.com/documentation/meta-pixel/advanced).
- [Guía de cookies de la ANPD](https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia-orientativo-cookies-e-protecao-de-dados-pessoais.pdf) (la autoridad de protección de datos de Brasil; en portugués), octubre de 2022, páginas 24, 25 y 33.

Kit independiente, sin vínculo con Meta. El aviso de cookies y el texto de privacidad son un punto de partida, no una opinión jurídica. Licencia MIT.
