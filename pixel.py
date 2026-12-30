#!/usr/bin/env python3
"""pixel.py — gera o código do pixel da Meta com aviso de cookies e confere se ele está certo no site.

  python3 pixel.py gerar --id SEU_ID             cria a pasta pixel-pronto/ (código + texto de privacidade)
  python3 pixel.py conferir https://seusite.com  olha uma página no ar
  python3 pixel.py conferir pasta-do-site        olha todos os .html de uma pasta e diz quantos têm o pixel

Só biblioteca padrão do Python 3.9+. Não usa IA, não entra na sua conta da Meta, não muda o seu site.
O ID aparece sempre escondido na tela (só os 4 últimos números).
"""
import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VERSAO = "1.0.0"
AQUI = Path(__file__).resolve().parent
VAGO = "FB_PIXEL_ID"
MARCA = 'id="pixel-meta-no-ar"'
MAX_BYTES = 5_000_000
CHAMADA = re.compile(r"""(?:src|href)\\*["']?\s*[:=]\s*\\*["']?([^"'\\\s>]*pixel-meta\.js)""", re.I)
AVISO_FALTA = ("  Antes de colar o código, abra Testar eventos: o pixel pode ser carregado por outro arquivo ou pela plataforma, "
               "e colar de novo contaria a visita em dobro.")

TEXTOS = {
    "pt": {"titulo": "Cookies de publicidade", "texto": "Com o seu sim, o pixel da Meta (Facebook e Instagram) registra "
           "a sua visita para medir e mostrar anúncios. Sem ele, o site funciona igual.", "politica": "Política de privacidade",
           "recusar": "Recusar", "aceitar": "Aceitar", "gerenciar": "Gerenciar", "salvar": "Salvar escolha",
           "necessarios": "Necessários para o site funcionar", "publicidade": "Publicidade (Meta)"},
    "en": {"titulo": "Advertising cookies", "texto": "If you agree, the Meta pixel (Facebook and Instagram) records your "
           "visit to measure and show ads. The site works the same without it.", "politica": "Privacy policy",
           "recusar": "Reject", "aceitar": "Accept", "gerenciar": "Manage", "salvar": "Save choice",
           "necessarios": "Necessary for the site to work", "publicidade": "Advertising (Meta)"},
    "es": {"titulo": "Cookies de publicidad", "texto": "Si aceptas, el píxel de Meta (Facebook e Instagram) registra tu "
           "visita para medir y mostrar anuncios. Sin él, el sitio funciona igual.", "politica": "Política de privacidad",
           "recusar": "Rechazar", "aceitar": "Aceptar", "gerenciar": "Administrar", "salvar": "Guardar elección",
           "necessarios": "Necesarias para que el sitio funcione", "publicidade": "Publicidad (Meta)"},
}


PRIVACIDADE = {"pt": "privacidade.md", "en": "privacidade.en.md", "es": "privacidade.es.md"}


def esconde(pid):
    return f"terminado em {pid[-4:]}" if re.fullmatch(r"\d{8,}", pid) else "que não parece um ID"


# ---------- gerar ----------

def id_valido(pid):
    return bool(re.fullmatch(r"\d{14,17}", pid)) and len(set(pid)) > 1


def monta(pid, idioma="pt", privacidade="/privacidade/"):
    t = (AQUI / "modelos/pixel-com-aviso.html").read_text(encoding="utf-8")
    textos = json.dumps(TEXTOS[idioma], ensure_ascii=False).replace("</", "<\\/")
    return (t.replace("__TEXTOS__", textos)
             .replace("__PRIVACIDADE__", html.escape(privacidade, quote=True).replace("\\", "").replace("'", "&#39;"))
             .replace(VAGO, pid))


def gerar(a):
    pid = a.id.strip()
    if not id_valido(pid):
        print("O ID do pixel tem só números (em geral 15 ou 16). Copie de novo do Gerenciador de Eventos.")
        return 2
    codigo, saida = monta(pid, a.idioma, a.privacidade), Path(a.saida)
    nome = "pixel-meta.html"
    if a.formato == "js":
        nome = "pixel-meta.js"
        codigo = re.search(r"<script[^>]*>\n(.*?)</script>", codigo, re.S).group(1)
        codigo = '/* id="pixel-meta-no-ar" */\n' + codigo
    alvos = {nome: codigo, "privacidade.md": (AQUI / "modelos" / PRIVACIDADE[a.idioma]).read_text(encoding="utf-8")}
    ja = [n for n in alvos if (saida / n).exists()]
    if ja and not a.trocar:
        print(f"Já existe em {saida}: {', '.join(ja)}. Nada foi mudado. Para trocar, repita com --trocar.")
        return 1
    saida.mkdir(parents=True, exist_ok=True)
    for n, c in alvos.items():
        (saida / n).write_text(c, encoding="utf-8")
    print(f"Pronto, com o ID {esconde(pid)}:")
    if a.formato == "js":
        print(f"  {saida / nome}  → arquivo do site, chamado em todas as páginas")
    else:
        print(f"  {saida / nome}  → cole antes de </head>, em todas as páginas")
    print(f"  {saida / 'privacidade.md'}  → texto para ajustar na sua página de privacidade")
    print(f"O aviso aponta para {a.privacidade}: essa página precisa existir no seu site (mude com --privacidade).")
    print("Falta: um link no rodapé que chame pixelMeta.abrir(), para a pessoa mudar de ideia.")
    return 0


# ---------- conferir ----------

def tira_comentario(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)


def sem_arquivo(t):
    return t.replace("pixel-meta.js", "")


def analisa(pagina, abre=None):
    """Lista de (nível, frase) sobre UMA página, e se ela tem o pixel. Lê o texto da página; não executa nada.

    abre(caminho) devolve (texto do pixel-meta.js, se estava no endereço pedido), ou None. Next.js e parecidos chamam o arquivo por dentro
    do programa ("src":"/pixel-meta.js"), sem <script src> visível. Só o nome solto no texto não conta."""
    kit = MARCA in pagina
    t = tira_comentario(pagina)
    sem_nos = re.sub(r"<noscript.*?</noscript>", "", t, flags=re.S | re.I)
    r = []
    base = re.findall(r"connect\.facebook\.net/[^\"'\s]*fbevents\.js", sem_nos)
    # no modelo do kit o ID fica numa variável
    ids = re.findall(r"fbq\(\s*['\"]init['\"]\s*,\s*['\"]([^'\"]*)['\"]", sem_nos)
    if kit:
        ids += re.findall(r"var ID = '([^']*)'", sem_nos)
    nos = re.findall(r"facebook\.com/tr/?\?(?:[^\"'>]*?(?:&amp;|&))?id=([^&\"'>\s]*)", t)
    arq = CHAMADA.search(tira_comentario(pagina))
    if arq and not kit:
        codigo, no_lugar = (abre(arq.group(1)) if abre else None) or (None, True)
        if codigo and MARCA in codigo:
            outros, tem = analisa(sem_arquivo(pagina)) if (base or ids) else ([], False)
            itens = [("OK", "A página chama o arquivo pixel-meta.js do kit.")] + analisa(codigo)[0]
            if not no_lugar:
                itens[0] = ("Atenção", f"A página pede {arq.group(1)}, mas o arquivo está em outro lugar da pasta. Se o site não fica "
                                       "nesse subendereço, o pixel não carrega. Confira a página no ar em Testar eventos.")
            if tem:
                itens.append(("Atenção", "Além do arquivo do kit, há outro pixel escrito na página: a visita pode contar em dobro."))
            return itens, True if no_lugar else None        # None = não dá para afirmar
        if not base and not ids:
            return [("Falta", "A página chama o pixel-meta.js, mas não achei o código do kit nesse arquivo. Confira se ele foi "
                              "publicado junto com o site.")], False
    if not base and not ids:
        if nos:
            return [("Atenção", "Só a imagem de reserva do pixel está na página; falta o código principal.")], True
        if re.search(r"googletagmanager\.com/(gtm|ns)", t):
            return [("Atenção", "Não achei o pixel, mas a página usa o Gerenciador de Tags do Google. Ele pode estar lá dentro: "
                                "confira em Testar eventos.")], False
        return [("Falta", "Não achei o pixel nesta página.")], False

    r.append(("OK", "O código principal do pixel está na página.") if base else
             ("Falta", "O ID está na página, mas falta a parte que baixa o programa da Meta (fbevents.js)."))
    ruins = [i for i in ids if not id_valido(i)]
    bons = [i for i in ids if id_valido(i)]
    if ruins:
        r.append(("Falta", "O lugar do ID ainda está com o texto de exemplo ou com um número inválido."))
    elif not ids:
        r.append(("Atenção", "Não achei o ID escrito na página. Ele pode vir de outro arquivo."))
    for i in dict.fromkeys(bons):
        n = bons.count(i)
        if kit and n > 1 and n == pagina.count(MARCA):
            r.append(("Atenção", f"O código do kit foi colado {n} vezes. Só o primeiro vale; apague os outros."))
            continue
        r.append(("OK", f"ID {esconde(i)} ligado uma vez.") if n == 1 else
                 ("Atenção", f"ID {esconde(i)} ligado {n} vezes: cada visita pode contar em dobro."))
    if len(set(bons)) > 1:
        r.append(("Atenção", f"Há {len(set(bons))} pixels diferentes na página. Confirme se é isso mesmo."))
    if bons and any(n not in bons for n in nos):
        r.append(("Atenção", "A imagem de reserva usa um ID diferente do código principal."))

    vistas = len(re.findall(r"fbq\(\s*['\"]track['\"]\s*,\s*['\"]PageView['\"]", sem_nos))
    if kit:
        vistas -= pagina.count(MARCA) - 1      # as cópias a mais do kit não disparam
    r.append(("Falta", "Falta avisar a visita (PageView).") if vistas == 0 else
             ("OK", "Avisa a visita (PageView) uma vez.") if vistas == 1 else
             ("Atenção", f"PageView aparece {vistas} vezes: a mesma visita pode contar em dobro."))

    if kit:
        r.append(("OK", "O código do kit espera o sim da pessoa antes de chamar a Meta."))
    else:
        rev = re.search(r"fbq\(\s*['\"]consent['\"]\s*,\s*['\"]revoke['\"]", sem_nos)
        ini = re.search(r"fbq\(\s*['\"]init['\"]", sem_nos)
        if rev and ini and rev.start() < ini.start():
            r.append(("OK", "Segura o envio até o consentimento (consent revoke antes do init)."))
        else:
            r.append(("Atenção", "Não achei nada que segure o pixel até a pessoa aceitar. Se você usa outro aviso de cookies, "
                                 "teste em uma janela anônima."))
    if nos:
        r.append(("Atenção", "A imagem de reserva (noscript) avisa a Meta sem perguntar nada."))
    auto = re.search(r"['\"]autoConfig['\"]\s*,\s*['\"]?false", sem_nos)
    r.append(("OK", "Cliques e metadados automáticos desligados no código (autoConfig).") if auto else
             ("Atenção", "Cliques em botões podem ser enviados sozinhos: falta a linha autoConfig."))
    if re.search(r"fbq\(\s*['\"]init['\"]\s*,\s*['\"][^'\"]*['\"]\s*,\s*\{\s*[^}\s]", sem_nos):
        r.append(("Atenção", "O código envia dados da pessoa junto (correspondência avançada). Diga isso na privacidade."))
    return r, True


def baixa(url):
    ped = urllib.request.Request(url, headers={"User-Agent": f"pixel-meta-no-ar/{VERSAO}"})
    with urllib.request.urlopen(ped, timeout=20) as s:
        cs = s.headers.get_content_charset() or "utf-8"
        return s.read(MAX_BYTES).decode(cs, "replace")


def do_disco(raiz, pagina, caminho):
    base = raiz if raiz.is_dir() else raiz.parent
    alvo = (base / caminho.lstrip("/")) if caminho.startswith("/") else (pagina.parent / caminho)
    try:
        alvo = alvo.resolve()
        alvo.relative_to(base.resolve())        # nunca lê fora da pasta do site
        no_lugar = alvo.is_file()
        if not no_lugar and raiz.is_dir():    # pode ser site num subendereço (/loja/pixel-meta.js) ou endereço errado
            alvo = next(raiz.resolve().rglob("pixel-meta.js"))
        return alvo.read_text(encoding="utf-8", errors="replace"), no_lugar
    except (OSError, ValueError, StopIteration):
        return None


def mostra(itens):
    for nivel, frase in itens:
        print(f"  [{nivel}] {frase}")


def saida_de(itens):
    return 1 if any(n == "Falta" for n, _ in itens) else 0


def conferir(a):
    alvo = a.alvo
    if re.match(r"https?://", alvo):
        try:
            pagina = baixa(alvo)
        except (urllib.error.URLError, OSError, ValueError, LookupError) as e:
            print(f"Não consegui abrir a página: {e}. Confira o endereço e a internet.")
            return 2
        def abre(caminho):
            try:
                return baixa(urllib.parse.urljoin(alvo, caminho)), True
            except (urllib.error.URLError, OSError, ValueError, LookupError):
                return None
        itens, tem = analisa(pagina, abre)
        print("Página conferida:")
        mostra(itens)
        if not tem:
            print(AVISO_FALTA)
        print("\nIsto é o que está escrito na página. Para ver se a Meta recebeu, use Testar eventos.")
        return saida_de(itens)
    p = Path(alvo)
    if not p.exists():
        print("Não achei essa pasta. Para um site no ar, comece o endereço com https://")
        return 2
    arqs = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.suffix.lower() in (".html", ".htm")
                                          and not {"node_modules", ".git"} & set(x.relative_to(p).parts))
    if not arqs:
        print("Não achei página .html nessa pasta. Se o site é montado por um programa, confira a pasta final dele.")
        return 2
    com, sem, duvida, grupos, pior = 0, [], [], {}, 0
    for f in arqs:
        itens, tem = analisa(f.read_text(encoding="utf-8", errors="replace"), lambda c, f=f: do_disco(p, f, c))
        nome = str(f.relative_to(p)) if p.is_dir() else f.name
        if tem:
            com += 1
        else:
            (duvida if tem is None else sem).append(nome)
        pior = max(pior, saida_de(itens), int(tem is None))
        for nivel, frase in itens:
            if nivel != "OK" and (tem is not False or nivel == "Atenção"):
                grupos.setdefault((nivel, frase), []).append(nome)
    print(f"{com} de {len(arqs)} páginas têm o pixel." + (f" A confirmar: {len(duvida)}." if duvida else ""))

    def lista(n):
        return ", ".join(n[:5]) + (f" e mais {len(n) - 5}" if len(n) > 5 else "")
    if sem:
        print(f"  [Falta] Sem o pixel: {lista(sem)}")
        print(AVISO_FALTA)
    for (nivel, frase), n in sorted(grupos.items(), key=lambda x: x[0][0] != "Falta"):
        print(f"  [{nivel}] {frase} ({lista(n)})")
    if not sem and not grupos:
        print("  [OK] Nenhum problema no que está escrito nas páginas.")
    print("\nIsto é o que está escrito nas páginas. Para ver se a Meta recebeu, use Testar eventos.")
    return pior


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gera e confere o pixel da Meta.")
    ap.add_argument("--version", action="version", version=VERSAO)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gerar", help="cria o código com aviso de cookies")
    g.add_argument("--id", required=True, help="o ID do pixel (só números)")
    g.add_argument("--idioma", choices=sorted(TEXTOS), default="pt", help="idioma do aviso")
    g.add_argument("--privacidade", default="/privacidade/", help="endereço da sua página de privacidade")
    g.add_argument("--formato", choices=["html", "js"], default="html")
    g.add_argument("--saida", default="pixel-pronto")
    g.add_argument("--trocar", action="store_true", help="substitui os arquivos já gerados")
    g.set_defaults(f=gerar)
    c = sub.add_parser("conferir", help="confere um endereço ou uma pasta")
    c.add_argument("alvo")
    c.set_defaults(f=conferir)
    a = ap.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
