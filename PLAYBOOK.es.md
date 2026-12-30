# Playbook: de la carpeta vacía al pixel en línea

Cómo construir este kit desde cero, con Claude Code o Codex. Si solo quiere usarlo, siga el [README](README.es.md).

## Qué va a tener al final

```
pixel-meta-no-ar/
├── pixel.py                      genera el código y revisa el sitio
├── modelos/
│   ├── pixel-com-aviso.html      el código con aviso de cookies
│   ├── privacidade.md            el texto para la página de privacidad (y .en, .es)
│   └── PixelMeta.tsx             la llamada para Next.js
├── exemplo/site/                 cinco páginas de práctica, tres con error
├── testes/teste_pixel.py         24 pruebas
└── FICHA.es.md                    la revisión que hace usted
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

Pida a la IA:

> Vamos a crear un kit en Python 3.9+, solo con la biblioteca estándar. Reglas: nunca escribir un ID de pixel real en un archivo del proyecto, usar FB_PIXEL_ID en su lugar; nunca mostrar el ID completo en la pantalla; no pedir contraseña ni clave.

## Paso 2. El código con aviso

> Crea modelos/pixel-com-aviso.html. Es un bloque script con el código base del pixel de Meta dentro de una función que solo se ejecuta después de que la persona hace clic en Aceptar. Antes de eso, no se envía ninguna solicitud a Meta. El aviso debe estar en español latinoamericano, con el título Cookies de publicidad y los botones Rechazar, Aceptar y Administrar, con Rechazar y Aceptar del mismo tamaño. El botón del pie de página para volver a abrir el aviso se llama Preferencias de cookies. La elección se guarda en localStorage. Expón pixelMeta.abrir() para volver a abrir el aviso y pixelMeta.evento(nome, dados), que solo envía si la persona aceptó. Si rechaza después de haber aceptado, llama a fbq('consent','revoke') y borra _fbp y _fbc. No uses la imagen noscript.

**Comprobación:** abra la página con la pestaña Red del navegador abierta y filtre por `facebook`. La lista queda vacía hasta que haga clic en Aceptar.

## Paso 3. El generador

> Crea el comando `pixel.py gerar --id`. Valida el ID (solo números, de 14 a 17), reemplaza FB_PIXEL_ID en el modelo, acepta --idioma pt, en o es, y guarda en pixel-pronto/. No sobrescribas nada sin --trocar.

```bash
python3 pixel.py gerar --id FB_PIXEL_ID
```

**Comprobación:** el comando de arriba tiene que rechazarlo, porque el ID de ejemplo no es un número.

## Paso 4. El revisor

> Crea el comando `pixel.py conferir`, que acepta una dirección o una carpeta. Para cada página, indica: ¿tiene el código principal? ¿El ID es válido y aparece una vez? ¿PageView aparece una vez? ¿El pixel espera el consentimiento? ¿Hay imagen noscript? ¿autoConfig está desactivado? ¿Hay datos de la persona en el init? En la carpeta, cuenta cuántas páginas tienen el pixel y haz una lista de las que no lo tienen. Ignora el código dentro de comentarios. Si la página llama a pixel-meta.js, abre ese archivo y revisa lo que contiene, sin salir de la carpeta del sitio. El nombre suelto en el texto no cuenta, y un archivo que falta es un error.

## Paso 5. El sitio de práctica

> Crea cinco páginas de una panadería ficticia en exemplo/site: la de inicio y la de privacidad correctas, una con el código pegado dos veces, una sin pixel y una con el ID de ejemplo. Usa un número que no sea de nadie, como 000000000000001.

```bash
python3 pixel.py conferir exemplo/site
```

**Comprobación:** aparece `4 de 5 páginas têm o pixel.` (4 de 5 páginas tienen el pixel.)

## Paso 6. Las pruebas

> Escribe las pruebas con unittest. Todo caso que dice correcto o incorrecto pasa por tres entradas: una correcta, una incorrecta y la correcta escrita de otra forma.

```bash
python3 -m unittest discover -s testes -p 'teste_*.py'
```

**Comprobación:** `Ran 24 tests` y `OK`.

## Paso 7. En su sitio

1. Cree el pixel en Meta y copie el ID.
2. Cree la página de privacidad a partir de `modelos/privacidade.es.md`. Cambie `SEU_ID` y `/privacidade/` por los suyos y ejecute `python3 pixel.py gerar --id SEU_ID --idioma es --privacidade /privacidad/`
3. Ponga el código en la plantilla común de las páginas.
4. `python3 pixel.py conferir pasta-do-site`
5. Publique y pruebe con la [ficha](FICHA.es.md).

## Paso 8. De vez en cuando

Una página nueva suele nacer sin el pixel. Una vez al mes, o después de hacer cambios en el sitio, ejecute el revisor otra vez. Para programarlo en Linux, el día 1 de cada mes a las 9 h:

```bash
0 9 1 * * cd /caminho/pixel-meta-no-ar && python3 pixel.py conferir https://seusite.com >> conferencia.txt
```
