# Playbook: da pasta vazia ao pixel no ar

Como construir este kit do zero, com o Claude Code ou o Codex. Se você só quer usar, siga o [README](README.md).

## O que você vai ter no fim

```
pixel-meta-no-ar/
├── pixel.py                      gera o código e confere o site
├── modelos/
│   ├── pixel-com-aviso.html      o código com aviso de cookies
│   ├── privacidade.md            o texto para a página de privacidade (e .en, .es)
│   └── PixelMeta.tsx             a chamada para Next.js
├── exemplo/site/                 cinco páginas de treino, três com erro (e site-en, site-es)
├── testes/teste_pixel.py         25 testes
└── FICHA.md                      a conferência feita por você
```

```
visita → tem escolha guardada?
            ├─ não      → mostra o aviso, nada vai à Meta
            ├─ recusou  → nada é carregado
            └─ aceitou  → baixa fbevents.js → autoConfig → init → PageView
```

## Passo 1. Pasta e regras

```bash
mkdir pixel-meta-no-ar && cd pixel-meta-no-ar && git init
mkdir -p modelos exemplo/site testes
```

Peça à IA:

> Vamos criar um kit em Python 3.9+, só com a biblioteca padrão. Regras: nunca escrever um ID de pixel real em arquivo do projeto, usar FB_PIXEL_ID no lugar; nunca mostrar o ID inteiro na tela; não pedir senha nem chave.

## Passo 2. O código com aviso

> Crie modelos/pixel-com-aviso.html. É um bloco script com o código-base do pixel da Meta dentro de uma função que só roda depois que a pessoa clica em Aceitar. Antes disso, nenhum pedido vai para a Meta. O aviso tem Recusar, Aceitar e Gerenciar, com Recusar e Aceitar do mesmo tamanho. A escolha fica em localStorage. Exponha pixelMeta.abrir() para reabrir o aviso e pixelMeta.evento(nome, dados), que só envia se a pessoa aceitou. Ao recusar depois de aceitar, chame fbq('consent','revoke') e apague _fbp e _fbc. Não use a imagem noscript.

**Prova:** abra a página com a aba Rede do navegador aberta e filtre por `facebook`. A lista fica vazia até o Aceitar.

## Passo 3. O gerador

> Crie o comando `pixel.py gerar --id`. Ele valida o ID (só números, 14 a 17), troca FB_PIXEL_ID no modelo, aceita --idioma pt, en ou es, e grava em pixel-pronto/. Não sobrescreva nada sem --trocar.

```bash
python3 pixel.py gerar --id FB_PIXEL_ID
```

**Prova:** o comando acima tem de recusar, porque o ID de exemplo não é um número.

## Passo 4. O conferente

> Crie o comando `pixel.py conferir`, que aceita um endereço ou uma pasta. Para cada página, diga: tem o código principal? O ID é válido e aparece uma vez? PageView aparece uma vez? O pixel espera o consentimento? Há imagem noscript? autoConfig está desligado? Há dados da pessoa no init? Na pasta, conte quantas páginas têm o pixel e liste as que não têm. Ignore código dentro de comentário. Se a página chama o pixel-meta.js, abra esse arquivo e confira o que está nele, sem sair da pasta do site. O nome solto no texto não conta, e arquivo que falta é erro.

## Passo 5. O site de treino

> Crie cinco páginas de uma padaria fictícia em exemplo/site: a inicial e a de privacidade certas, uma com o código colado duas vezes, uma sem pixel e uma com o ID de exemplo. Use um número que não seja de ninguém, como 000000000000001.

```bash
python3 pixel.py conferir exemplo/site
```

**Prova:** aparece `4 de 5 páginas têm o pixel.`

## Passo 6. Os testes

> Escreva os testes com unittest. Todo caso que diz certo ou errado passa por três entradas: uma certa, uma errada e a certa escrita de outro jeito.

```bash
python3 -m unittest discover -s testes -p 'teste_*.py'
```

**Prova:** `Ran 25 tests` e `OK`.

## Passo 7. No seu site

1. Crie o pixel na Meta e copie o ID.
2. Crie a página de privacidade a partir de `modelos/privacidade.md`. Troque `SEU_ID` pelo número copiado do Gerenciador de Eventos e `/privacidade/` pelo endereço da sua página, e rode `python3 pixel.py gerar --id SEU_ID --idioma pt --privacidade /privacidade/`
3. Ponha o código no molde comum das páginas.
4. `python3 pixel.py conferir pasta-do-site`
5. Publique e teste com a [ficha](FICHA.md).

## Passo 8. De tempos em tempos

Página nova costuma nascer sem o pixel. Uma vez por mês, ou depois de mexer no site, rode o conferente de novo. Para agendar no Linux, todo dia 1º às 9 h:

```bash
0 9 1 * * cd /caminho/pixel-meta-no-ar && python3 pixel.py conferir https://seusite.com >> conferencia.txt
```
