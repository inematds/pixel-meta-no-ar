# Playbook: de la carpeta vacía al píxel en línea

Cómo armar este kit desde cero, con Claude Code o Codex. Si solo quieres usarlo, sigue el [README](README.es.md).

## Lo que vas a tener al final

```
pixel-meta-no-ar/
├── pixel.py                      genera el código y revisa el sitio
├── modelos/
│   ├── pixel-com-aviso.html      el código con aviso de cookies
│   ├── privacidade.md            el texto para la página de privacidad (y .en, .es)
│   └── PixelMeta.tsx             la llamada para Next.js
├── exemplo/site/                 cinco páginas de práctica, tres con errores
├── testes/teste_pixel.py         24 pruebas
└── FICHA.es.md                    la revisión que haces tú
```

```
visita → ¿tiene una elección guardada?
            ├─ no       → muestra el aviso, nada se envía a Meta
            ├─ rechazó  → no se carga nada
            └─ aceptó   → descarga fbevents.js → autoConfig → init → PageView
```

## Paso 1. Carpeta y reglas

```bash
mkdir pixel-meta-no-ar && cd pixel-meta-no-ar && git init
mkdir -p modelos exemplo/site testes
```

Pídele a la IA:

> Vamos a crear un kit en Python 3.9+, solo con la biblioteca estándar. Reglas: nunca escribir un ID de píxel real en un archivo del proyecto, usar FB_PIXEL_ID en su lugar; nunca mostrar el ID completo en la pantalla; no pedir contraseñas ni claves.

## Paso 2. El código con aviso

> Crea modelos/pixel-com-aviso.html. Es un bloque script con el código base del píxel de Meta dentro de una función que solo se ejecuta después de que la persona hace clic en Aceptar. Antes de eso, ninguna solicitud va a Meta. El aviso de cookies debe estar en español latinoamericano, con el título Preferencias de cookies y los botones Rechazar, Aceptar y Administrar, con Rechazar y Aceptar del mismo tamaño. La elección se guarda en localStorage. Expón pixelMeta.abrir() para volver a abrir el aviso y pixelMeta.evento(nome, dados), que solo envía si la persona aceptó. Si rechaza después de haber aceptado, llama a fbq('consent','revoke') y borra _fbp y _fbc. No uses la imagen noscript.

**Comprobación:** abre la página con la pestaña Red del navegador abierta y filtra por `facebook`. La lista queda vacía hasta que haces clic en Aceptar.

## Paso 3. El generador

> Crea el comando `pixel.py gerar --id`. Valida el ID (solo números, de 14 a 17), reemplaza FB_PIXEL_ID en el modelo, acepta --idioma pt, en o es, y guarda en pixel-pronto/. No sobrescribas nada sin --trocar.

```bash
python3 pixel.py gerar --id FB_PIXEL_ID
```

**Comprobación:** el comando de arriba tiene que rechazarlo, porque el ID de ejemplo no es un número.

## Paso 4. El revisor

> Crea el comando `pixel.py conferir`, que acepta una dirección o una carpeta. Para cada página, indica: ¿tiene el código principal? ¿El ID es válido y aparece una vez? ¿PageView aparece una vez? ¿El píxel espera el consentimiento? ¿Hay imagen noscript? ¿autoConfig está desactivado? ¿Hay datos de la persona en init? En la carpeta, cuenta cuántas páginas tienen el píxel y haz una lista de las que no lo tienen. Ignora el código dentro de comentarios. Si la página llama a pixel-meta.js, abre ese archivo y revisa lo que contiene, sin salir de la carpeta del sitio. El nombre suelto en el texto no cuenta, y un archivo que falta es un error.

## Paso 5. El sitio de práctica

> Crea cinco páginas de una panadería ficticia en exemplo/site: la de inicio y la de privacidad correctas, una con el código pegado dos veces, una sin píxel y una con el ID de ejemplo. Usa un número que no sea de nadie, como 000000000000001.

```bash
python3 pixel.py conferir exemplo/site
```

**Comprobación:** aparece `4 de 5 páginas têm o pixel.` (4 de 5 páginas tienen el píxel.)

## Paso 6. Las pruebas

> Escribe las pruebas con unittest. Todo caso que diga si algo está bien o mal pasa por tres entradas: una correcta, una incorrecta y la correcta escrita de otra forma.

```bash
python3 -m unittest discover -s testes -p 'teste_*.py'
```

**Comprobación:** `Ran 24 tests` y `OK`.

## Paso 7. En tu sitio

1. Crea el píxel en Meta y copia el ID.
2. Crea la página de privacidad y ejecuta `python3 pixel.py gerar --id SEU_ID --idioma es --privacidade /privacidad/`
3. Pon el código en la plantilla común de las páginas.
4. `python3 pixel.py conferir pasta-do-site`
5. Publica y prueba con la [ficha](FICHA.es.md).

## Paso 8. De vez en cuando

Las páginas nuevas suelen crearse sin el píxel. Una vez al mes, o después de hacer cambios en el sitio, ejecuta el revisor de nuevo. Para programarlo en Linux, el día 1 de cada mes a las 9 h:

```bash
0 9 1 * * cd /caminho/pixel-meta-no-ar && python3 pixel.py conferir https://seusite.com >> conferencia.txt
```
