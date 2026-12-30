import contextlib, io, re, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import pixel  # noqa: E402

ID, OUTRO = "000000000000001", "000000000000002"
SRC = "<script>f('https://connect.facebook.net/en_US/fbevents.js');"
CERTO = SRC + f"fbq('consent','revoke');fbq('set','autoConfig',false,'{ID}');fbq('init','{ID}');fbq('track','PageView');</script>"


def roda(*a):
    s = io.StringIO()
    with contextlib.redirect_stdout(s):
        c = pixel.main([str(x) for x in a])
    return c, s.getvalue()


def niveis(t):
    return [n for n, _ in pixel.analisa(t)[0]]


def frases(t):
    return " ".join(f for _, f in pixel.analisa(t)[0])


class Gerar(unittest.TestCase):
    def test_gera_nos_tres_idiomas_e_confere(self):
        for lang, palavra in (("pt", "Recusar"), ("en", "Reject"), ("es", "Rechazar")):
            with tempfile.TemporaryDirectory() as d:
                c, s = roda("gerar", "--id", ID, "--idioma", lang, "--saida", d)
                self.assertEqual(c, 0)
                self.assertNotIn(ID, s)
                h = (Path(d) / "pixel-meta.html").read_text()
                self.assertIn(palavra, h)
                self.assertNotIn(pixel.VAGO, h)
                self.assertNotIn("__", h)
                self.assertEqual(set(niveis(h)), {"OK"})
                priv = (Path(d) / "privacidade.md").read_text()
                self.assertIn({"pt": "Sua escolha", "en": "Your choice", "es": "Tu elección"}[lang], priv)

    def test_formato_js_sem_tag(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(roda("gerar", "--id", ID, "--formato", "js", "--saida", d)[0], 0)
            j = (Path(d) / "pixel-meta.js").read_text()
            self.assertNotIn("<script", j)
            self.assertIn(f"var ID = '{ID}'", j)

    def test_id_errado_nao_gera(self):
        for ruim in ("", "FB_PIXEL_ID", "12345", "1" * 15, ID + "'"):
            with tempfile.TemporaryDirectory() as d:
                self.assertEqual(roda("gerar", "--id", ruim, "--saida", d)[0], 2)
                self.assertEqual(list(Path(d).iterdir()), [])

    def test_nao_sobrescreve_sem_trocar(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "pixel-meta.html"
            f.write_text("meu")
            self.assertEqual(roda("gerar", "--id", ID, "--saida", d)[0], 1)
            self.assertEqual(f.read_text(), "meu")
            self.assertEqual(roda("gerar", "--id", ID, "--saida", d, "--trocar")[0], 0)
            self.assertIn(ID, f.read_text())

    def test_endereco_da_privacidade_nao_quebra_o_codigo(self):
        t = pixel.monta(ID, "pt", "/p'\"></script><b>")
        self.assertEqual(t.count("</script>"), 1)
        self.assertNotIn("/p'", t)


class Conferir(unittest.TestCase):
    def test_certo(self):
        self.assertEqual(set(niveis(CERTO)), {"OK"})

    def test_certo_escrito_de_outro_jeito(self):
        t = CERTO.replace("'", '"').replace("(\"init\",", '( "init" , ')
        self.assertEqual(set(niveis(t)), {"OK"})

    def test_sem_pixel_e_em_comentario(self):
        self.assertEqual(niveis("<h1>oi</h1>"), ["Falta"])
        self.assertEqual(niveis(f"<!-- {CERTO} -->"), ["Falta"])

    def test_id_de_exemplo(self):
        self.assertIn("texto de exemplo", frases(CERTO.replace(ID, "FB_PIXEL_ID")))

    def test_duplicado(self):
        self.assertIn("ligado 2 vezes", frases(CERTO + CERTO))
        self.assertIn("PageView aparece 2 vezes", frases(CERTO + CERTO))

    def test_kit_colado_duas_vezes(self):
        k = pixel.monta(ID)
        self.assertIn("colado 2 vezes", frases(k + k))
        self.assertNotIn("PageView aparece", frases(k + k))

    def test_sem_pageview(self):
        self.assertIn(("Falta", "Falta avisar a visita (PageView)."), pixel.analisa(CERTO.replace("'track','PageView'", "'track','Lead'"))[0])

    def test_sem_consentimento_e_sem_autoconfig(self):
        t = SRC + f"fbq('init','{ID}');fbq('track','PageView');</script>"
        self.assertIn("segure o pixel", frases(t))
        self.assertIn("falta a linha autoConfig", frases(t))

    def test_noscript_com_outro_id(self):
        t = CERTO + f'<noscript><img src="https://www.facebook.com/tr?id={OUTRO}&ev=PageView"></noscript>'
        self.assertIn("ID diferente", frases(t))
        self.assertIn("sem perguntar", frases(t))

    def test_dados_da_pessoa(self):
        self.assertIn("correspondência avançada", frases(CERTO.replace(f"'init','{ID}'", f"'init','{ID}',{{em:'x'}}")))
        self.assertNotIn("correspondência avançada", frases(CERTO.replace(f"'init','{ID}'", f"'init','{ID}',{{}}")))

    def test_gerenciador_de_tags(self):
        self.assertEqual(niveis('<script src="https://www.googletagmanager.com/gtm.js?id=GTM-X"></script>'), ["Atenção"])

    def test_pasta_conta_as_paginas_e_esconde_o_id(self):
        c, s = roda("conferir", RAIZ / "exemplo/site")
        self.assertEqual(c, 1)
        self.assertIn("4 de 5 páginas têm o pixel.", s)
        self.assertIn("contato.html", s)
        self.assertNotIn(ID, s)

    def test_arquivo_js_chamado_por_dentro_do_programa(self):
        # Next.js: sem <script src>, só o nome do arquivo na página
        pag = '<link rel="preload" href="/pixel-meta.js" as="script"/><script>x.push("{\\"src\\":\\"/pixel-meta.js\\"}")</script>'
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "b").mkdir()
            for n in ("index.html", "b/index.html"):
                (Path(d) / n).write_text(pag)
            c, s = roda("conferir", d)
            self.assertEqual(c, 1)                      # chama, mas o arquivo não foi publicado
            self.assertIn("0 de 2 páginas", s)
            roda("gerar", "--id", ID, "--formato", "js", "--saida", d)
            c, s = roda("conferir", d)
            self.assertIn("2 de 2 páginas", s)
            self.assertIn("Nenhum problema", s)
            (Path(d) / "index.html").write_text(pag + CERTO)
            self.assertIn("há outro pixel escrito", roda("conferir", d)[1])

    def test_arquivo_js_nao_le_fora_da_pasta(self):
        with tempfile.TemporaryDirectory() as d:
            site = Path(d) / "site"
            site.mkdir()
            (Path(d) / "pixel-meta.js").write_text(pixel.MARCA)
            (site / "i.html").write_text('<script src="../pixel-meta.js"></script>')
            self.assertIn("0 de 1 páginas", roda("conferir", site)[1])

    def test_nome_do_arquivo_solto_no_texto_nao_conta(self):
        for t in ("<p>O pixel-meta.js ainda não foi instalado.</p>", "<!-- <script src='/pixel-meta.js'></script> -->"):
            self.assertEqual(pixel.analisa(t, lambda c: (pixel.MARCA, True)), ([("Falta", "Não achei o pixel nesta página.")], False))

    def test_site_num_subendereco(self):
        with tempfile.TemporaryDirectory() as d:
            roda("gerar", "--id", ID, "--formato", "js", "--saida", d)
            (Path(d) / "i.html").write_text('<script src="/loja/pixel-meta.js"></script>')
            c, s = roda("conferir", d)
            self.assertEqual(c, 1)
            self.assertIn("0 de 1 páginas têm o pixel. A confirmar: 1.", s)
            self.assertIn("o arquivo está em outro lugar da pasta", s)
            self.assertNotIn("Nenhum problema", s)

    def test_sem_pixel_manda_olhar_antes_de_colar(self):
        self.assertIn("Antes de colar", roda("conferir", RAIZ / "exemplo/site")[1])

    def test_sites_de_treino_nos_tres_idiomas_dao_o_mesmo_resultado(self):
        base = roda("conferir", RAIZ / "exemplo/site")
        for l in ("en", "es"):
            self.assertEqual(roda("conferir", RAIZ / f"exemplo/site-{l}"), base)

    def test_pasta_vazia_ou_inexistente(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(roda("conferir", d)[0], 2)
        self.assertEqual(roda("conferir", "nao-existe")[0], 2)

    def test_endereco(self):
        with mock.patch.object(pixel, "baixa", return_value=CERTO):
            self.assertEqual(roda("conferir", "https://exemplo.test")[0], 0)
        with mock.patch.object(pixel, "baixa", side_effect=OSError("sem rede")):
            self.assertEqual(roda("conferir", "https://exemplo.test")[0], 2)


if __name__ == "__main__":
    unittest.main()
