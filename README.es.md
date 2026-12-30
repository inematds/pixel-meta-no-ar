# Píxel de Meta en Marcha

[![Píxel de Meta en Marcha: hicieron clic en tu anuncio, ¿y después?](guia/assets/banner-es.jpg)](https://inematds.github.io/pixel-meta-no-ar/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Quieres saber qué pasa en tu sitio después de que alguien hace clic en tu anuncio. Píxel de Meta en Marcha es una guía con un kit gratuito para quienes tienen un sitio web y se anuncian en Instagram y Facebook. Muestra cómo crear el píxel, arma el código con aviso de cookies, revisa si todas las páginas tienen el píxel y explica por qué funciona. Necesitas un sitio web, una cuenta publicitaria en Meta y, para la forma más fácil, Claude Code o Codex.

## 📖 Guía de uso

Guía completa: **https://inematds.github.io/pixel-meta-no-ar/guia/es/** · Construir desde cero: **[PLAYBOOK.es.md](PLAYBOOK.es.md)** · Para marcar: **[FICHA.es.md](FICHA.es.md)**

## Pídele a tu IA que lo haga contigo

```
Lee el repositorio https://github.com/inematds/pixel-meta-no-ar (README y pixel.py). Explícame en lenguaje sencillo qué hace el kit y qué no hace. No cambies nada antes de que yo diga que sí.
Después de que yo diga que sí:
1. Descarga el kit en una carpeta separada de mi sitio y ejecuta las pruebas.
2. Revisa si mi sitio ya tiene un píxel de Meta. Si lo tiene, avísame y no pongas otro.
3. Pídeme el ID del píxel (solo números). Nunca me pidas contraseñas ni claves.
4. Genera el código con el aviso de cookies en español latinoamericano, apuntando a mi página de privacidad (si no existe, créala con el texto del kit). Muéstrame dónde va a quedar y cambia el sitio solo si yo digo que sí.
5. Pon un enlace "Preferencias de cookies" en el pie de página, en todas las páginas.
6. Revisa todas las páginas y dime cuántas tienen el píxel y cuáles quedaron sin él.
7. Guíame en la prueba con la pantalla Probar eventos de Meta.
No publiques el sitio si yo no te lo pido.
```

## Cuánto cuesta

La guía, el kit y la creación del píxel son gratis. Pagas los anuncios, si te anuncias, y tu sitio web, si tiene una mensualidad. La ayuda de la IA usa la suscripción de Claude o de ChatGPT que ya tienes: consulta el precio en el sitio oficial. El kit no usa ningún servicio que cobre por uso.

## Qué incluye el kit

Este kit sirve para que pongas el píxel de Meta en tu sitio de la forma correcta y sepas que está funcionando. Para eso, recibes:

**Un programa (`pixel.py`):**

| Pieza | Para qué sirve | Comando |
|---|---|---|
| Armador del código | Une tu número, el aviso de cookies (portugués, inglés o español) y el píxel que espera tu sí | `gerar` |
| Revisor del sitio | Mira una página publicada o una carpeta y dice qué está bien, qué falta y qué está repetido | `conferir` |

**Y lo que viene junto:**

- **[Texto de privacidad](modelos/privacidade.es.md)**: un modelo para ajustar, en portugués, inglés y español.
- **[Pieza para Next.js](modelos/PixelMeta.tsx)**: llama al archivo generado desde el layout principal.
- **[Ficha de revisión](FICHA.es.md)**: qué marcar, desde la creación hasta la prueba.
- **[Sitio de práctica](exemplo/site-es/)**: una panadería ficticia con tres errores puestos a propósito, en portugués, inglés y español.
- **[Playbook](PLAYBOOK.es.md)**: cómo construir el kit partiendo de una carpeta vacía.
- **[25 pruebas](testes/)**: revisan si el programa funciona en tu computadora.

---

## Instalación técnica

Un solo archivo, que usa únicamente la biblioteca estándar de Python 3.9+. Probado en Linux, con Python 3.12, el 30/12/2026.

```bash
git clone https://github.com/inematds/pixel-meta-no-ar
cd pixel-meta-no-ar
python3 -m unittest discover -s testes -p 'teste_*.py'
python3 pixel.py conferir exemplo/site-es
```

El último comando muestra `4 de 5 páginas têm o pixel.` (4 de 5 páginas tienen el píxel.) y los errores puestos en el sitio de práctica. Termina con código 1 a propósito, porque encontró problemas.

### Generar el código

Cambia `SEU_ID` por el número que copiaste del Administrador de eventos y `/privacidad/` por la dirección de tu página de privacidad. ¿Todavía no tienes la página? Primero ajusta el texto de [modelos/privacidade.es.md](modelos/privacidade.es.md).

```bash
python3 pixel.py gerar --id SEU_ID --idioma es --privacidade /privacidad/
```

Crea la carpeta `pixel-pronto/` con `pixel-meta.html` (pégalo antes de `</head>`, en todas las páginas) y `privacidade.md`, en el mismo idioma del aviso. El aviso apunta a la dirección de `--privacidade`: esa página debe existir en tu sitio.

| Opción | Qué hace |
|---|---|
| `--idioma pt`, `en` o `es` | idioma del aviso de cookies |
| `--privacidade /endereco/` | página de privacidad de tu sitio, a la que apunta el aviso |
| `--formato js` | genera `pixel-meta.js`, para llamarlo como archivo (Next.js y similares) |
| `--saida pasta` | otra carpeta de salida |
| `--trocar` | reemplaza lo que ya se generó; sin esta opción, no se sobrescribe nada |

En el pie de página del sitio, pon un botón para que la persona pueda cambiar de opinión:

```html
<button type="button" onclick="pixelMeta.abrir()">Preferencias de cookies</button>
```

### Next.js

1. Crea la página de privacidad, si todavía no existe, con el texto ajustado de [modelos/privacidade.es.md](modelos/privacidade.es.md). Anota su dirección.
2. `python3 pixel.py gerar --id SEU_ID --idioma es --formato js --privacidade /privacidad/` y copia solo `pixel-meta.js` a la carpeta `public/`. Antes, cambia `SEU_ID` por el número que copiaste del Administrador de eventos y `/privacidad/` por la dirección que anotaste.
3. Copia `modelos/PixelMeta.tsx` a `components/` y pon `<PixelMeta />` en el layout principal, dentro de `<body>`.

Revisado en un sitio Next.js exportado, el 30/12/2026: aviso en la primera visita, nada solicitado a Meta antes del sí y 5 de 5 páginas reconocidas.

### Avisar una acción

`pixelMeta.evento` solo envía si la persona aceptó las cookies. Los nombres están en la [lista oficial de Meta](https://developers.facebook.com/documentation/meta-pixel/reference).

En el ejemplo de compra, `BRL` es el real brasileño. Usa el código de tu propia moneda.

```js
pixelMeta.evento('Purchase', { currency: 'BRL', value: 59.90 })
pixelMeta.evento('CompleteRegistration')
```

### Revisar

```bash
python3 pixel.py conferir https://seusite.com
python3 pixel.py conferir pasta-do-site
```

Termina con `0` si no falta nada, `1` si falta algo y `2` si no pudo revisar. El ID aparece solo con los últimos 4 números. El revisor lee lo que está escrito en el HTML y en el `pixel-meta.js` del kit: no ejecuta la página, no ve lo que está dentro del Administrador de etiquetas de Google y no sabe si Meta lo recibió.

## Cómo funciona por dentro

1. La página se abre y el código busca la elección guardada en el navegador.
2. Si no hay elección, muestra el aviso con Rechazar, Aceptar y Administrar. No se le pide nada a Meta.
3. Con el sí, descarga `fbevents.js`, desactiva los eventos automáticos (`autoConfig`), activa el ID y avisa `PageView`.
4. Si la persona cambia de opinión, envía `consent revoke` y borra las cookies `_fbp` y `_fbc`.

**El código original de Meta, para comparar:** se activa de inmediato e incluye una imagen `noscript`, que avisa la visita sin preguntar. El kit no usa esa imagen.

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

**Sitio con política de seguridad de contenido (CSP):** Meta pide permitir los scripts de `https://connect.facebook.net`. Permite también las conexiones e imágenes de `https://www.facebook.com`.

**Sitio que cambia de página sin recargar (SPA):** según la [documentación](https://developers.facebook.com/documentation/meta-pixel/implementation/tag_spa), el píxel ya avisa el cambio de dirección. No agregues otro `PageView` sin probar.

## El proceso, de principio a fin

| # | Paso | Comando o lugar | Quién |
|---|---|---|---|
| 1 | Crear el conjunto de datos de tipo Web y copiar el ID | Administrador de eventos de Meta | 🧠 tú |
| 2 | Conectar el conjunto de datos a la cuenta publicitaria. La cuenta debe estar en el portafolio comercial o, si es de la agencia, usar el conjunto de datos como socia | Configuración del negocio → Cuentas → Cuentas publicitarias | 🧠 tú |
| 3 | Ver si el sitio ya tiene píxel | `python3 pixel.py conferir https://seusite.com` | ⚙️ programa |
| 4 | Generar el código y el texto de privacidad (cambia `SEU_ID` por el número del píxel) | `python3 pixel.py gerar --id SEU_ID --idioma es --privacidade /privacidad/` | ⚙️ programa |
| 5 | Ponerlo en el sitio, con el enlace en el pie de página | Claude Code o Codex, con tu sí | 🧠 tú + IA |
| 6 | Revisar todas las páginas | `python3 pixel.py conferir pasta-do-site` | ⚙️ programa |
| 7 | Publicar el sitio | como ya lo haces | 🧠 tú |
| 8 | Probar con tu propia visita | Administrador de eventos → Probar eventos | 🧠 tú |

## Lo que no se probó

- El efecto de la línea `autoConfig` con un píxel real. Está en la [documentación de Meta](https://developers.facebook.com/documentation/meta-pixel/advanced); solo revisamos que el código la envíe antes de activar el ID.
- El aviso de página en un sitio que cambia de pantalla sin recargar.
- Traer una cuenta publicitaria al portafolio comercial, el paso que detuvo nuestra instalación.
- Windows y macOS.

## Fuentes

- [Documentación del píxel de Meta](https://developers.facebook.com/documentation/meta-pixel/get-started), [consentimiento](https://developers.facebook.com/documentation/meta-pixel/implementation/gdpr) y [uso avanzado](https://developers.facebook.com/documentation/meta-pixel/advanced).
- [Guía de cookies de la ANPD](https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia-orientativo-cookies-e-protecao-de-dados-pessoais.pdf), octubre de 2022, páginas 24, 25 y 33.

Kit independiente, sin vínculo con Meta. El aviso de cookies y el texto de privacidad son un punto de partida, no una opinión legal. Licencia MIT.
