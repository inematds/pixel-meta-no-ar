# Pixel da Meta no Ar

[![Pixel da Meta no Ar: clicaram no seu anúncio, e depois?](guia/assets/banner.jpg)](https://inematds.github.io/pixel-meta-no-ar/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Você quer saber o que acontece no seu site depois que alguém clica no seu anúncio. O Pixel da Meta no Ar é um guia com kit gratuito para quem tem um site e anuncia no Instagram e no Facebook. Ele mostra como criar o pixel, monta o código com aviso de cookies, confere se todas as páginas têm o pixel e explica por que ele funciona. Você precisa de um site, de uma conta de anúncios na Meta e, para o jeito mais fácil, do Claude Code ou do Codex.

## 📖 Guia de uso

Guia completo: **https://inematds.github.io/pixel-meta-no-ar/guia/** · Construir do zero: **[PLAYBOOK.md](PLAYBOOK.md)** · Para marcar: **[FICHA.md](FICHA.md)**

## Peça para a sua IA fazer com você

```
Leia o repositório https://github.com/inematds/pixel-meta-no-ar (README e pixel.py). Me explique em linguagem simples o que o kit faz e o que não faz. Não mude nada antes do meu sim.
Depois do meu sim:
1. Baixe o kit numa pasta separada do meu site e rode os testes.
2. Confira se o meu site já tem um pixel da Meta. Se tiver, me avise e não coloque outro.
3. Me peça o ID do pixel (só números). Nunca me peça senha nem chave.
4. Gere o código com aviso de cookies em português, apontando para a minha página de privacidade (se não existir, crie com o texto do kit). Me mostre onde vai entrar e só mude o site com o meu sim.
5. Coloque um link "Preferências de cookies" no rodapé, em todas as páginas.
6. Confira todas as páginas e me diga quantas têm o pixel e quais ficaram sem.
7. Me guie no teste com a tela Testar eventos da Meta.
Não publique o site sem eu pedir.
```

## Quanto custa

O guia, o kit e a criação do pixel são grátis. Você paga os anúncios, se anunciar, e o seu site, se ele tiver mensalidade. A ajuda da IA usa a assinatura do Claude ou do ChatGPT que você já tem: confira o preço no site oficial. O kit não usa serviço cobrado por uso.

## O que vem no kit

Este kit serve para você pôr o pixel da Meta no site do jeito certo e saber que ele está funcionando. Para isso, você recebe:

**Um programa (`pixel.py`):**

| Peça | Para que serve | Comando |
|---|---|---|
| Montador do código | Junta o seu número, o aviso de cookies (português, inglês ou espanhol) e o pixel que espera o sim | `gerar` |
| Conferente do site | Olha uma página no ar ou uma pasta e diz o que está certo, o que falta e o que está repetido | `conferir` |

**E o que vem junto:**

- **[Texto de privacidade](modelos/privacidade.md)**: um modelo para ajustar, em português, inglês e espanhol.
- **[Peça para Next.js](modelos/PixelMeta.tsx)**: chama o arquivo gerado no layout principal.
- **[Ficha de conferência](FICHA.md)**: o que marcar, da criação ao teste.
- **[Site de treino](exemplo/site/)**: uma padaria de mentira com três erros de propósito, em português, inglês e espanhol.
- **[Playbook](PLAYBOOK.md)**: como construir o kit desde a pasta vazia.
- **[25 testes](testes/)**: conferem se o programa funciona no seu computador.

---

## Instalação técnica

Um arquivo, só com a biblioteca padrão do Python 3.9+. Testado em Linux, com Python 3.12, em 30/12/2026.

```bash
git clone https://github.com/inematds/pixel-meta-no-ar
cd pixel-meta-no-ar
python3 -m unittest discover -s testes -p 'teste_*.py'
python3 pixel.py conferir exemplo/site
```

O último comando mostra `4 de 5 páginas têm o pixel.` e os erros plantados no site de treino. Ele sai com código 1 de propósito, porque achou problema.

### Gerar o código

Troque `SEU_ID` pelo número copiado do Gerenciador de Eventos e `/privacidade/` pelo endereço da sua página de privacidade. Ainda não tem a página? Ajuste antes o texto de [modelos/privacidade.md](modelos/privacidade.md).

```bash
python3 pixel.py gerar --id SEU_ID --idioma pt --privacidade /privacidade/
```

Cria a pasta `pixel-pronto/` com `pixel-meta.html` (cole antes de `</head>`, em todas as páginas) e `privacidade.md`, no mesmo idioma do aviso. O aviso aponta para o endereço de `--privacidade`: essa página precisa existir no seu site.

| Opção | O que faz |
|---|---|
| `--idioma pt`, `en` ou `es` | idioma do aviso de cookies |
| `--privacidade /endereco/` | página de privacidade do seu site, para onde o aviso aponta |
| `--formato js` | gera `pixel-meta.js`, para chamar por arquivo (Next.js e parecidos) |
| `--saida pasta` | outra pasta de saída |
| `--trocar` | substitui o que já foi gerado; sem ela, nada é sobrescrito |

No rodapé do site, ponha um botão para a pessoa mudar de ideia:

```html
<button type="button" onclick="pixelMeta.abrir()">Preferências de cookies</button>
```

### Next.js

1. Crie a página de privacidade, se ainda não existir, com o texto de [modelos/privacidade.md](modelos/privacidade.md) ajustado. Anote o endereço dela.
2. `python3 pixel.py gerar --id SEU_ID --idioma pt --formato js --privacidade /privacidade/` e copie só o `pixel-meta.js` para a pasta `public/`. Antes, troque `SEU_ID` pelo número copiado do Gerenciador de Eventos e `/privacidade/` pelo endereço que você anotou.
3. Copie `modelos/PixelMeta.tsx` para `components/` e ponha `<PixelMeta />` no layout principal, dentro do `<body>`.

Conferido num site Next.js exportado, em 30/12/2026: aviso na primeira visita, nada pedido à Meta antes do sim e 5 de 5 páginas reconhecidas.

### Avisar uma ação

`pixelMeta.evento` só envia se a pessoa aceitou os cookies. Os nomes estão na [lista oficial da Meta](https://developers.facebook.com/documentation/meta-pixel/reference).

```js
pixelMeta.evento('Purchase', { currency: 'BRL', value: 59.90 })
pixelMeta.evento('CompleteRegistration')
```

### Conferir

```bash
python3 pixel.py conferir https://seusite.com
python3 pixel.py conferir pasta-do-site
```

Sai com `0` se não falta nada, `1` se falta algo e `2` se não conseguiu olhar. O ID aparece só com os 4 últimos números. O conferente lê o que está escrito no HTML e no `pixel-meta.js` do kit: não executa a página, não vê o que está dentro do Gerenciador de Tags do Google e não sabe se a Meta recebeu.

## Como funciona por dentro

1. A página abre e o código procura a escolha guardada no navegador.
2. Sem escolha, mostra o aviso com Recusar, Aceitar e Gerenciar. Nada é pedido à Meta.
3. Com o sim, baixa `fbevents.js`, desliga os eventos automáticos (`autoConfig`), liga o ID e avisa `PageView`.
4. Se a pessoa muda de ideia, manda `consent revoke` e apaga os cookies `_fbp` e `_fbc`.

**O código original da Meta, para comparar:** ele liga na hora e traz uma imagem `noscript`, que avisa a visita sem perguntar. O kit não usa essa imagem.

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

**Site com política de segurança de conteúdo (CSP):** a Meta pede para liberar scripts de `https://connect.facebook.net`. Libere também as conexões e imagens de `https://www.facebook.com`.

**Site que troca de página sem recarregar (SPA):** pela [documentação](https://developers.facebook.com/documentation/meta-pixel/implementation/tag_spa), o pixel já avisa a troca de endereço. Não acrescente outro `PageView` sem testar.

## O processo, do início ao fim

| # | Passo | Comando ou lugar | Quem |
|---|---|---|---|
| 1 | Criar o conjunto de dados do tipo Web e copiar o ID | Gerenciador de Eventos da Meta | 🧠 você |
| 2 | Ligar o conjunto de dados à conta de anúncios. Ela precisa estar no portfólio ou, se for da agência, usar o conjunto de dados como parceira | Configurações do negócio → Contas → Contas de anúncios | 🧠 você |
| 3 | Ver se o site já tem pixel | `python3 pixel.py conferir https://seusite.com` | ⚙️ programa |
| 4 | Gerar o código e o texto de privacidade (troque `SEU_ID` pelo número do pixel) | `python3 pixel.py gerar --id SEU_ID --idioma pt --privacidade /privacidade/` | ⚙️ programa |
| 5 | Pôr no site, com o link no rodapé | Claude Code ou Codex, com o seu sim | 🧠 você + IA |
| 6 | Conferir todas as páginas | `python3 pixel.py conferir pasta-do-site` | ⚙️ programa |
| 7 | Publicar o site | do jeito que você já usa | 🧠 você |
| 8 | Testar com a sua visita | Gerenciador de Eventos → Testar eventos | 🧠 você |

## O que não foi testado

- O efeito da linha `autoConfig` com um pixel real. Ela está na [documentação da Meta](https://developers.facebook.com/documentation/meta-pixel/advanced); nós conferimos só que o código a envia antes de ligar o ID.
- O aviso de página em site que troca de tela sem recarregar.
- Trazer uma conta de anúncios para o portfólio, passo que parou a nossa instalação.
- Windows e macOS.

## Fontes

- [Documentação do pixel da Meta](https://developers.facebook.com/documentation/meta-pixel/get-started), [consentimento](https://developers.facebook.com/documentation/meta-pixel/implementation/gdpr) e [uso avançado](https://developers.facebook.com/documentation/meta-pixel/advanced).
- [Guia de cookies da ANPD](https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/guia-orientativo-cookies-e-protecao-de-dados-pessoais.pdf), outubro de 2022, páginas 24, 25 e 33.

Kit independente, sem vínculo com a Meta. O aviso de cookies e o texto de privacidade são ponto de partida, não parecer jurídico. Licença MIT.
