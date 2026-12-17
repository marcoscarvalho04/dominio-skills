import sys
import tempfile
import unittest
from pathlib import Path

RAIZ_DO_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ_DO_REPO))

import instalar  # noqa: E402


class TestInstalar(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        base = Path(temporaria.name)
        self.origem = base / "skills"
        self.destino = base / "instaladas"
        for nome in ("dominio-descrever", "dominio-alterar"):
            (self.origem / nome).mkdir(parents=True)
            (self.origem / nome / "SKILL.md").write_bytes(f"---\nname: {nome}\n---\nversão 1\r\n".encode())
        self.destino.mkdir()

    def instalada(self, nome):
        return (self.destino / nome / "SKILL.md").read_bytes()

    def fonte(self, nome):
        return (self.origem / nome / "SKILL.md").read_bytes()

    def test_c1_copia_byte_a_byte(self):
        instalar.instalar(self.origem, self.destino)
        for nome in ("dominio-descrever", "dominio-alterar"):
            self.assertEqual(self.instalada(nome), self.fonte(nome))
            self.assertFalse((self.destino / nome / "SKILL.md").is_symlink())

    def test_c1_rodar_de_novo_apos_editar_sobrescreve(self):
        instalar.instalar(self.origem, self.destino)
        (self.origem / "dominio-alterar" / "SKILL.md").write_bytes(b"versao 2\n")
        instalar.instalar(self.origem, self.destino)
        self.assertEqual(self.instalada("dominio-alterar"), b"versao 2\n")

    def test_skill_alheia_de_mesmo_nome_nao_e_sobrescrita(self):
        alheia = self.destino / "dominio-descrever"
        alheia.mkdir()
        (alheia / "SKILL.md").write_bytes(b"de outro lugar\n")
        with self.assertRaises(instalar.SkillAlheia):
            instalar.instalar(self.origem, self.destino)
        self.assertEqual(self.instalada("dominio-descrever"), b"de outro lugar\n")
        self.assertFalse((self.destino / "dominio-alterar").exists())


class TestSkillsDoRepo(unittest.TestCase):
    SKILLS = (
        "dominio-alterar",
        "dominio-codificar",
        "dominio-descrever",
        "dominio-especificar",
        "dominio-historiar",
        "dominio-homologar",
        "dominio-orquestrar",
        "dominio-perguntar",
        "dominio-verificar",
    )

    def test_c1_instala_as_skills_do_repo(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta)
            instaladas = instalar.instalar(instalar.ORIGEM, destino)
            self.assertEqual(tuple(instaladas), self.SKILLS)
            for nome in self.SKILLS:
                fonte = (instalar.ORIGEM / nome / "SKILL.md").read_bytes()
                self.assertEqual((destino / nome / "SKILL.md").read_bytes(), fonte)

    def test_c22_frontmatter_name_igual_a_pasta(self):
        for nome in self.SKILLS:
            texto = (instalar.ORIGEM / nome / "SKILL.md").read_text(encoding="utf-8")
            frontmatter = texto.split("---", 2)[1]
            self.assertIn(f"\nname: {nome}\n", frontmatter)
            self.assertIn("\ndescription: ", frontmatter)

    def test_c22_perguntar_aponta_as_outras_skills_e_e_so_leitura(self):
        texto = (instalar.ORIGEM / "dominio-perguntar" / "SKILL.md").read_text(encoding="utf-8")
        descricao = texto.split("---", 2)[1]
        self.assertIn("NÃO use para", descricao)
        self.assertIn("dominio-descrever", descricao)
        self.assertIn("dominio-alterar", descricao)
        self.assertIn("Só leitura, sem exceção", texto)
        self.assertIn("não consta no catálogo", texto)


def descricao(nome):
    texto = (instalar.ORIGEM / nome / "SKILL.md").read_text(encoding="utf-8")
    return texto.split("---", 2)[1]


class TestDoisCaminhosDeMudanca(unittest.TestCase):
    """d2 C13: dominio-alterar e a cadeia com spec se apontam nas descriptions."""

    def test_c13_alterar_aponta_a_cadeia_com_spec(self):
        self.assertIn("NÃO use", descricao("dominio-alterar"))
        self.assertIn("`dominio-especificar`", descricao("dominio-alterar"))

    def test_c13_especificar_aponta_o_caminho_curto(self):
        self.assertIn("NÃO use para mudança pequena", descricao("dominio-especificar"))
        self.assertIn("`dominio-alterar`", descricao("dominio-especificar"))


def corpo(nome):
    return (instalar.ORIGEM / nome / "SKILL.md").read_text(encoding="utf-8")


class TestCadeiaComSpec(unittest.TestCase):
    """d2: frases fixas da cadeia dominio-especificar → dominio-orquestrar."""

    CADEIA = ("dominio-especificar", "dominio-codificar", "dominio-verificar", "dominio-homologar", "dominio-orquestrar")

    def test_c2_cada_skill_da_cadeia_diz_quando_nao_usar(self):
        for nome in self.CADEIA:
            self.assertIn("NÃO use", descricao(nome), nome)

    def test_c3_spec_no_branch_do_central(self):
        texto = corpo("dominio-especificar")
        self.assertIn("<central>/specs/<slug>.md", texto)
        self.assertIn("branch `dominio/<slug>` do central", texto)

    def test_c8_codificar_faz_push_do_branch_sem_force(self):
        texto = corpo("dominio-codificar")
        self.assertIn("git -C <pasta> push -u origin dominio/<slug>", texto)
        self.assertIn("nunca `push --force`", texto)

    def test_c9_molde_do_veredito(self):
        texto = corpo("dominio-verificar")
        self.assertIn('"- **<ID>** — atendido|não atendido|não verificável"', texto)
        self.assertIn('"- **<produtor> → <consumidor>** — compatível|incompatível|não verificável"', texto)
        self.assertIn("Saída em <central>/specs/<slug>-veredito.md.", texto)

    def test_c12_roteamento_pelo_veredito(self):
        texto = corpo("dominio-orquestrar")
        self.assertIn("| `não atendido` / `incompatível` | volta para `dominio-codificar` |", texto)
        self.assertIn("| `não verificável` | sobe para o humano", texto)



class TestAjustesDaAvaliacao(unittest.TestCase):
    """Segredos, máquina sem pastas locais e travas comuns."""

    def test_descrever_proibe_valor_de_segredo(self):
        texto = corpo("dominio-descrever")
        self.assertIn("**Segredos nunca entram nas páginas.**", texto)
        self.assertIn("nunca o valor", texto)

    def test_claude_md_tem_segredos_maquina_nova_e_travas(self):
        texto = (RAIZ_DO_REPO / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("**Segredos nunca entram nas páginas.**", texto)
        self.assertIn("## Máquina sem pastas locais", texto)
        self.assertIn("## Travas comuns", texto)

    def test_quem_reescreve_paginas_cita_a_regra_de_segredos(self):
        for nome in ("dominio-alterar", "dominio-homologar"):
            self.assertIn("nunca valores", corpo(nome), nome)

    def test_perguntar_clona_em_pasta_temporaria_sem_gravar(self):
        texto = corpo("dominio-perguntar")
        self.assertIn("clone o `remoto` do `index.md` numa pasta temporária fora do central", texto)
        self.assertIn("sem gravar nada no `locais.toml`", texto)

    def test_testes_com_dados_exigem_ambiente_isolado(self):
        for nome in ("dominio-alterar", "dominio-codificar", "dominio-verificar", "dominio-homologar"):
            self.assertIn("não rodou — ambiente não confirmado como isolado", corpo(nome), nome)

    def test_historiar_comita_no_branch_da_spec(self):
        texto = corpo("dominio-historiar")
        self.assertIn("Comite o arquivo no branch `dominio/<slug>` do central", texto)
        self.assertNotIn("branch atual do central", texto)

    def test_push_declarado_no_que_o_humano_aprova(self):
        self.assertIn("Push: dominio/<slug> em", corpo("dominio-alterar"))
        self.assertIn("push de `dominio/<slug>`: sim | só local", corpo("dominio-especificar"))
        self.assertIn("push de dominio/<slug>: sim", corpo("dominio-codificar"))

if __name__ == "__main__":
    unittest.main()
