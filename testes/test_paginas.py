"""Conferência do formato das páginas (C2, C4, C16, C20).

Vale para as páginas que existirem em dominios/ (o catálogo deste central, que
pode estar vazio) e para os repositórios fictícios das fixtures, que garantem
que a conferência roda mesmo sem catálogo.
"""

import re
import sys
import unittest
from pathlib import Path

RAIZ_DO_REPO = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "dominios"
sys.path.insert(0, str(RAIZ_DO_REPO))

import servidor  # noqa: E402

SECOES_OBRIGATORIAS = {
    "index.md": ("repositorio", ["O que faz", "Páginas"]),
    "oferece.md": ("oferece", ["APIs", "Eventos", "Tabelas", "Arquivos"]),
    "depende.md": ("depende", ["Depende de", "Usado por"]),
    "mapa.md": ("mapa", ["Onde fica o quê"]),
    "como-trabalhar.md": ("como-trabalhar", ["Comandos", "Convenções", "Instruções do repositório"]),
}
CAMINHO_LOCAL = r"(?<![A-Za-z])[A-Za-z]:[\\/]"
FICTICIO = FIXTURES / "ficticio"
REPOS_DA_FIXTURE = [FICTICIO / "loja-back", FICTICIO / "loja-front"]


def pastas_do_catalogo():
    return sorted(p for p in (RAIZ_DO_REPO / "dominios").glob("*/*") if p.is_dir())


class ConferenciaDeFormato:
    """C2 e C16 para uma lista de pastas de repositório."""

    def pastas(self):
        raise NotImplementedError

    def test_c2_cada_repo_tem_exatamente_os_cinco_arquivos_com_frontmatter(self):
        for pasta in self.pastas():
            with self.subTest(repo=pasta.name):
                self.assertEqual(sorted(p.name for p in pasta.iterdir()), sorted(SECOES_OBRIGATORIAS))
                for arquivo, (tipo, secoes) in SECOES_OBRIGATORIAS.items():
                    campos, corpo = servidor.ler_pagina(pasta / arquivo)
                    nome = pasta.name if arquivo == "index.md" else f"{pasta.name}/{arquivo[:-3]}"
                    self.assertEqual(campos.get("name"), nome)
                    self.assertTrue(campos.get("description"))
                    self.assertEqual(campos.get("type"), tipo)
                    titulos = re.findall(r"^## (.+)$", corpo, re.MULTILINE)
                    self.assertEqual(titulos, secoes)

    def test_c16_index_tem_remoto_e_nao_tem_caminho_local(self):
        for pasta in self.pastas():
            with self.subTest(repo=pasta.name):
                campos, _ = servidor.ler_pagina(pasta / "index.md")
                self.assertTrue(campos.get("remoto"))
                self.assertNotIn("caminho", campos)
                for pagina in pasta.glob("*.md"):
                    self.assertNotRegex(pagina.read_text(encoding="utf-8"), CAMINHO_LOCAL)


class TestCatalogo(ConferenciaDeFormato, unittest.TestCase):
    """Todas as pastas sob dominios/<dominio>/ deste central; vazio passa."""

    def pastas(self):
        return pastas_do_catalogo()

    def test_c20_index_declara_o_dominio_da_pasta(self):
        for pasta in self.pastas():
            with self.subTest(repo=pasta.name):
                campos, _ = servidor.ler_pagina(pasta / "index.md")
                self.assertEqual(campos.get("dominio"), pasta.parent.name)


class TestFixture(ConferenciaDeFormato, unittest.TestCase):
    """Os repositórios fictícios válidos das fixtures, para a conferência não rodar no vazio."""

    def pastas(self):
        return REPOS_DA_FIXTURE

    def test_c20_index_com_dominio_declara_o_da_pasta(self):
        campos, _ = servidor.ler_pagina(FICTICIO / "loja-back" / "index.md")
        self.assertEqual(campos.get("dominio"), "ficticio")

    def test_c4_depende_do_front_liga_o_back_em_depende_de(self):
        _, corpo = servidor.ler_pagina(FICTICIO / "loja-front" / "depende.md")
        self.assertIn("[[loja-back]]", servidor.secao(corpo, "Depende de"))


if __name__ == "__main__":
    unittest.main()
