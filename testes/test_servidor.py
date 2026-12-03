import ast
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

RAIZ_DO_REPO = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(RAIZ_DO_REPO))

import servidor  # noqa: E402


class ServidorNoAr:
    """Sobe numa porta livre de 127.0.0.1 e derruba ao sair do with."""

    def __init__(self, raiz: Path, locais: Path):
        self.http = servidor.criar_servidor(raiz, locais, 0)
        self.linha = threading.Thread(target=self.http.serve_forever, daemon=True)

    def __enter__(self):
        self.linha.start()
        return self

    def __exit__(self, *_):
        self.http.shutdown()
        self.http.server_close()
        self.linha.join(timeout=5)

    def get(self, caminho: str) -> tuple[int, str]:
        url = f"http://127.0.0.1:{self.http.server_address[1]}{caminho}"
        try:
            with urllib.request.urlopen(url, timeout=5) as resposta:
                return resposta.status, resposta.read().decode("utf-8")
        except urllib.error.HTTPError as erro:
            return erro.code, erro.read().decode("utf-8")


class TestComFixtures(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.base = Path(temporaria.name)
        shutil.copytree(FIXTURES, self.base, dirs_exist_ok=True)
        self.raiz = self.base / "dominios"
        self.locais = self.base / "locais.toml"
        self.no_ar = ServidorNoAr(self.raiz, self.locais)
        self.no_ar.__enter__()
        self.addCleanup(self.no_ar.__exit__)

    def get(self, caminho):
        return self.no_ar.get(caminho)


class TestStdlib(unittest.TestCase):
    def test_c6_todo_import_e_da_biblioteca_padrao(self):
        arvore = ast.parse((RAIZ_DO_REPO / "servidor.py").read_text(encoding="utf-8"))
        modulos = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                modulos.update(a.name.split(".")[0] for a in no.names)
            elif isinstance(no, ast.ImportFrom):
                modulos.add(no.module.split(".")[0])
        self.assertTrue(modulos)
        self.assertEqual(modulos - set(sys.stdlib_module_names), set())

    def test_escuta_so_em_127_0_0_1(self):
        http = servidor.criar_servidor(FIXTURES / "dominios", FIXTURES / "locais.toml", 0)
        try:
            self.assertEqual(http.server_address[0], "127.0.0.1")
        finally:
            http.server_close()


class TestInicial(TestComFixtures):
    def test_c7_um_item_por_dominio_e_um_link_por_repo_com_index(self):
        status, corpo = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn("<strong>ficticio</strong>", corpo)
        self.assertIn("<strong>vazio</strong>", corpo)
        self.assertIn('href="/r/ficticio/loja-back"', corpo)
        self.assertIn('href="/r/ficticio/loja-front"', corpo)
        self.assertNotIn("rascunho-sem-index", corpo)

    def test_c17_inicial_funciona_sem_locais_toml(self):
        self.locais.unlink()
        status, _ = self.get("/")
        self.assertEqual(status, 200)


class TestPaginaDoRepo(TestComFixtures):
    def test_c8_cada_titulo_h2_dos_cinco_arquivos_vira_h2(self):
        status, corpo = self.get("/r/ficticio/loja-back")
        self.assertEqual(status, 200)
        for titulo in ("O que faz", "Páginas", "APIs", "Eventos", "Tabelas", "Arquivos",
                       "Depende de", "Usado por", "Onde fica o quê", "Comandos", "Convenções",
                       "Instruções do repositório"):
            self.assertIn(f"<h2>{titulo}</h2>", corpo)

    def test_c8_conteudo_do_markdown_e_escapado(self):
        _, corpo = self.get("/r/ficticio/loja-back")
        self.assertNotIn("<script>", corpo)
        self.assertIn("&lt;script&gt;", corpo)

    def test_c8_renderiza_tabela_codigo_e_lista(self):
        _, corpo = self.get("/r/ficticio/loja-back")
        self.assertIn("<table>", corpo)
        self.assertIn("<pre><code>python -m unittest</code></pre>", corpo)
        self.assertIn("<code>GET /api/v1/Announcements</code>", corpo)
        self.assertIn("<li>", corpo)

    def test_c9_link_para_repo_existente_vira_ancora(self):
        _, corpo = self.get("/r/ficticio/loja-front")
        self.assertIn('<a href="/r/ficticio/loja-back">loja-back</a>', corpo)

    def test_c9_link_para_pagina_do_repo_vira_ancora(self):
        _, corpo = self.get("/r/ficticio/loja-back")
        self.assertIn('<a href="/r/ficticio/loja-back#oferece">loja-back/oferece</a>', corpo)

    def test_c11_link_nao_resolvido_e_texto_marcado_e_responde_200(self):
        status, corpo = self.get("/r/ficticio/loja-front")
        self.assertEqual(status, 200)
        self.assertIn('class="nao-resolvido"', corpo)
        self.assertIn("[[pagamentos-fantasma]]", corpo)
        self.assertNotIn('href="/r/ficticio/pagamentos-fantasma"', corpo)
        self.assertNotIn("<a href=\"/r/ficticio/pagamentos-fantasma", corpo)

    def test_repo_inexistente_ou_caminho_fora_responde_404(self):
        self.assertEqual(self.get("/r/ficticio/nao-existe")[0], 404)
        self.assertEqual(self.get("/r/ficticio/rascunho-sem-index")[0], 404)
        self.assertEqual(self.get("/r/..%2F..%2F/loja-back")[0], 404)

    def test_c17_remoto_ssh_vira_link_https_e_mostra_clonado(self):
        _, corpo = self.get("/r/ficticio/loja-back")
        self.assertIn('<a href="https://github.com/exemplo/loja-back">git@github.com:exemplo/loja-back.git</a>', corpo)
        self.assertIn("clonado em <code>C:/codigo/loja-back</code>", corpo)

    def test_c17_remoto_https_vira_link_e_mostra_nao_clonado(self):
        _, corpo = self.get("/r/ficticio/loja-front")
        self.assertIn('<a href="https://github.com/exemplo/loja-front">', corpo)
        self.assertIn("não clonado nesta máquina", corpo)

    def test_c17_sem_locais_toml_nenhum_repo_aparece_clonado(self):
        self.locais.unlink()
        status, corpo = self.get("/r/ficticio/loja-back")
        self.assertEqual(status, 200)
        self.assertIn("não clonado nesta máquina", corpo)

    def test_c20_dominio_igual_a_pasta_nao_avisa(self):
        _, corpo = self.get("/r/ficticio/loja-back")
        self.assertNotIn('class="aviso"', corpo)

    def test_c20_repo_sem_campo_dominio_nao_avisa(self):
        _, corpo = self.get("/r/ficticio/loja-front")
        self.assertNotIn('class="aviso"', corpo)

    def test_c20_dominio_divergente_da_pasta_mostra_aviso(self):
        index = self.raiz / "ficticio" / "loja-back" / "index.md"
        index.write_text(index.read_text(encoding="utf-8").replace("dominio: ficticio", "dominio: pagamentos"), encoding="utf-8")
        status, corpo = self.get("/r/ficticio/loja-back")
        self.assertEqual(status, 200)
        self.assertIn('class="aviso"', corpo)
        self.assertIn("<code>dominio: pagamentos</code>", corpo)
        self.assertIn("na pasta <code>ficticio</code>", corpo)


class TestDependencias(TestComFixtures):
    def test_c10_aresta_derivada_do_link_em_depende(self):
        status, corpo = self.get("/dependencias")
        self.assertEqual(status, 200)
        self.assertIn(
            '<tr><td><a href="/r/ficticio/loja-front">loja-front</a></td><td>→</td>'
            '<td><a href="/r/ficticio/loja-back">loja-back</a></td></tr>',
            corpo,
        )

    def test_c10_usado_por_nao_gera_aresta(self):
        self.assertNotIn(("loja-back", "loja-front", True), servidor.arestas(servidor.Catalogo(self.raiz, self.locais)))

    def test_c10_sem_o_link_a_aresta_some(self):
        depende = self.raiz / "ficticio" / "loja-front" / "depende.md"
        depende.write_text(depende.read_text(encoding="utf-8").replace("[[loja-back]]", "loja-back"), encoding="utf-8")
        _, corpo = self.get("/dependencias")
        self.assertNotIn('<td><a href="/r/ficticio/loja-back">loja-back</a></td></tr>', corpo)


class TestBusca(TestComFixtures):
    def test_c12_busca_sem_diferenciar_maiusculas_lista_repo_com_link(self):
        status, corpo = self.get("/busca?q=announcements")
        self.assertEqual(status, 200)
        self.assertIn('href="/r/ficticio/loja-back"', corpo)
        self.assertNotIn('href="/r/ficticio/loja-front"', corpo)

    def test_c12_termo_sem_ocorrencia_mostra_nada_encontrado(self):
        _, corpo = self.get("/busca?q=xyzzy-inexistente")
        self.assertIn("nada encontrado", corpo)


class TestUrlNavegavel(unittest.TestCase):
    def test_c17_formas_de_remoto(self):
        self.assertEqual(servidor.url_navegavel("git@github.com:dono/repo.git"), "https://github.com/dono/repo")
        self.assertEqual(servidor.url_navegavel("ssh://git@gitlab.com:22/dono/repo.git"), "https://gitlab.com/dono/repo")
        self.assertEqual(servidor.url_navegavel("https://github.com/dono/repo"), "https://github.com/dono/repo")
        self.assertIsNone(servidor.url_navegavel(""))
        self.assertIsNone(servidor.url_navegavel("C:/pasta/local"))


if __name__ == "__main__":
    unittest.main()
