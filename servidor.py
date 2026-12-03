"""Servidor local, só leitura, do catálogo de domínios.

    python servidor.py [--porta 8765] [--raiz dominios] [--locais locais.toml]

Lê o disco a cada requisição: sem cache e sem índice, para que colar uma
pasta nova em dominios/ apareça no próximo F5.
"""

import argparse
import html
import re
import sys
import tomllib
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ARQUIVOS_DO_REPO = ("index.md", "oferece.md", "depende.md", "mapa.md", "como-trabalhar.md")
ENDERECO = "127.0.0.1"
WIKILINK = re.compile(r"\[\[([^\[\]]+)\]\]")
CODIGO_INLINE = re.compile(r"`([^`]+)`")


# ---------------------------------------------------------------- catálogo

class Catalogo:
    """Visão do disco num instante: domínios, repos e páginas."""

    def __init__(self, raiz: Path, locais: Path):
        self.raiz = raiz
        self.locais = locais

    def dominios(self) -> list[str]:
        if not self.raiz.is_dir():
            return []
        return sorted(p.name for p in self.raiz.iterdir() if p.is_dir() and not p.name.startswith("."))

    def repos(self, dominio: str) -> list[str]:
        pasta = self.raiz / dominio
        return sorted(p.name for p in pasta.iterdir() if p.is_dir() and (p / "index.md").is_file())

    def todos_os_repos(self) -> dict[str, str]:
        """repo -> domínio onde está colado."""
        return {repo: dominio for dominio in self.dominios() for repo in self.repos(dominio)}

    def pasta_do_repo(self, dominio: str, repo: str) -> Path | None:
        # Só nomes que existem na listagem: fecha a porta para ../ na URL.
        if dominio in self.dominios() and repo in self.repos(dominio):
            return self.raiz / dominio / repo
        return None

    def pastas_locais(self) -> dict[str, str]:
        if not self.locais.is_file():
            return {}
        try:
            dados = tomllib.loads(self.locais.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError:
            return {}
        return {chave: valor for chave, valor in dados.items() if isinstance(valor, str)}


def ler_pagina(caminho: Path) -> tuple[dict[str, str], str]:
    """Separa o frontmatter `chave: valor` do corpo markdown."""
    texto = caminho.read_text(encoding="utf-8")
    linhas = texto.splitlines()
    if not linhas or linhas[0].strip() != "---":
        return {}, texto
    for fim in range(1, len(linhas)):
        if linhas[fim].strip() == "---":
            break
    else:
        return {}, texto
    campos = {}
    for linha in linhas[1:fim]:
        chave, separador, valor = linha.partition(":")
        if separador:
            campos[chave.strip()] = valor.strip().strip('"')
    return campos, "\n".join(linhas[fim + 1:])


def secao(corpo: str, titulo: str) -> str:
    """Texto sob `## titulo` até o próximo `## `."""
    capturando, achado = False, []
    for linha in corpo.splitlines():
        if linha.startswith("## "):
            capturando = linha[3:].strip() == titulo
            continue
        if capturando:
            achado.append(linha)
    return "\n".join(achado)


def url_navegavel(remoto: str) -> str | None:
    """git@host:dono/repo.git e ssh://git@host/dono/repo.git viram https://host/dono/repo."""
    remoto = remoto.strip()
    ssh_curto = re.fullmatch(r"[\w.-]+@([\w.-]+):(.+)", remoto)
    if ssh_curto:
        remoto = f"https://{ssh_curto.group(1)}/{ssh_curto.group(2)}"
    ssh_longo = re.fullmatch(r"ssh://(?:[\w.-]+@)?([\w.-]+)(?::\d+)?/(.+)", remoto)
    if ssh_longo:
        remoto = f"https://{ssh_longo.group(1)}/{ssh_longo.group(2)}"
    if not remoto.startswith(("https://", "http://")):
        return None
    return remoto.removesuffix(".git")


# ---------------------------------------------------------------- markdown

class Renderizador:
    """Markdown mínimo: títulos, listas, parágrafos, código, tabelas e [[...]]."""

    def __init__(self, repos: dict[str, str]):
        self.repos = repos

    def link(self, alvo: str) -> str:
        repo, _, pagina = alvo.strip().partition("/")
        dominio = self.repos.get(repo)
        existe = dominio is not None and (not pagina or f"{pagina}.md" in ARQUIVOS_DO_REPO)
        texto = html.escape(alvo)
        if not existe:
            return f'<span class="nao-resolvido" title="não resolvido">[[{texto}]]</span>'
        ancora = f"#{pagina}" if pagina else ""
        return f'<a href="/r/{dominio}/{repo}{ancora}">{texto}</a>'

    def inline(self, texto: str) -> str:
        partes = []
        for indice, pedaco in enumerate(CODIGO_INLINE.split(texto)):
            if indice % 2:
                partes.append(f"<code>{html.escape(pedaco)}</code>")
            else:
                for j, trecho in enumerate(WIKILINK.split(pedaco)):
                    partes.append(self.link(trecho) if j % 2 else html.escape(trecho, quote=False))
        return "".join(partes)

    def bloco(self, markdown: str) -> str:
        saida: list[str] = []
        linhas = markdown.splitlines()
        i = 0
        while i < len(linhas):
            linha = linhas[i]
            despida = linha.strip()
            if not despida:
                i += 1
            elif despida.startswith("```"):
                i = self._codigo(linhas, i, saida)
            elif re.match(r"#{1,6} ", despida):
                nivel = len(despida) - len(despida.lstrip("#"))
                saida.append(f"<h{nivel}>{self.inline(despida[nivel:].strip())}</h{nivel}>")
                i += 1
            elif re.match(r"[-*] ", despida):
                i = self._lista(linhas, i, saida)
            elif despida.startswith("|"):
                i = self._tabela(linhas, i, saida)
            else:
                i = self._paragrafo(linhas, i, saida)
        return "\n".join(saida)

    def _codigo(self, linhas, i, saida):
        conteudo = []
        i += 1
        while i < len(linhas) and not linhas[i].strip().startswith("```"):
            conteudo.append(linhas[i])
            i += 1
        saida.append(f"<pre><code>{html.escape(chr(10).join(conteudo))}</code></pre>")
        return i + 1

    def _lista(self, linhas, i, saida):
        itens = []
        while i < len(linhas) and re.match(r"\s*[-*] ", linhas[i]):
            itens.append(f"<li>{self.inline(linhas[i].strip()[2:])}</li>")
            i += 1
        saida.append("<ul>" + "".join(itens) + "</ul>")
        return i

    def _tabela(self, linhas, i, saida):
        celulas = []
        while i < len(linhas) and linhas[i].strip().startswith("|"):
            linha = linhas[i].strip().strip("|")
            if not re.fullmatch(r"[\s:|-]+", linha):
                celulas.append([c.strip() for c in linha.split("|")])
            i += 1
        cabecalho, *corpo = celulas or [[]]
        partes = ["<table><tr>" + "".join(f"<th>{self.inline(c)}</th>" for c in cabecalho) + "</tr>"]
        for linha in corpo:
            partes.append("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in linha) + "</tr>")
        saida.append("".join(partes) + "</table>")
        return i

    def _paragrafo(self, linhas, i, saida):
        texto = []
        while i < len(linhas):
            despida = linhas[i].strip()
            if not despida or despida.startswith(("```", "|")) or re.match(r"(#{1,6}|[-*]) ", despida):
                break
            texto.append(despida)
            i += 1
        saida.append(f"<p>{self.inline(' '.join(texto))}</p>")
        return i


# ---------------------------------------------------------------- páginas

ESTILO = """body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}
nav a{margin-right:1rem}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:.2rem .5rem;text-align:left}
code{background:#f3f3f3;padding:0 .2rem}pre{background:#f3f3f3;padding:.5rem;overflow:auto}
.nao-resolvido{color:#b00;text-decoration:underline dotted}.aviso{background:#fff3cd;border:1px solid #e0c060;padding:.3rem .6rem}.arquivo{color:#666;font-size:.85rem;border-top:1px solid #ddd;margin-top:2rem;padding-top:.5rem}"""


def documento(titulo: str, corpo: str) -> str:
    return (
        f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{html.escape(titulo)}</title>'
        f"<style>{ESTILO}</style></head><body>"
        '<nav><a href="/">domínios</a><a href="/dependencias">dependências</a>'
        '<form action="/busca" style="display:inline"><input name="q" placeholder="buscar"></form></nav>'
        f"{corpo}</body></html>"
    )


def pagina_inicial(catalogo: Catalogo) -> str:
    itens = []
    for dominio in catalogo.dominios():
        repos = "".join(
            f'<li><a href="/r/{html.escape(dominio)}/{html.escape(repo)}">{html.escape(repo)}</a></li>'
            for repo in catalogo.repos(dominio)
        )
        itens.append(f"<li><strong>{html.escape(dominio)}</strong><ul>{repos}</ul></li>")
    return documento("domínios", "<h1>Domínios</h1><ul>" + "".join(itens) + "</ul>")


def pagina_do_repo(catalogo: Catalogo, dominio: str, repo: str) -> str | None:
    pasta = catalogo.pasta_do_repo(dominio, repo)
    if pasta is None:
        return None
    renderizador = Renderizador(catalogo.todos_os_repos())
    campos_index, _ = ler_pagina(pasta / "index.md")
    partes = [f"<h1>{html.escape(repo)}</h1><p>domínio: {html.escape(dominio)}</p>"]
    partes.append(aviso_de_dominio(dominio, campos_index))
    partes.append(origem(catalogo, repo, campos_index))
    for arquivo in ARQUIVOS_DO_REPO:
        caminho = pasta / arquivo
        if not caminho.is_file():
            partes.append(f'<p class="arquivo" id="{arquivo[:-3]}">{arquivo} — ausente</p>')
            continue
        _, corpo = ler_pagina(caminho)
        partes.append(f'<p class="arquivo" id="{arquivo[:-3]}">{arquivo}</p>{renderizador.bloco(corpo)}')
    return documento(repo, "".join(partes))


def aviso_de_dominio(dominio: str, campos_index: dict[str, str]) -> str:
    """Avisa quando o campo `dominio` do index.md não bate com a pasta (pasta movida sem reescrever o campo)."""
    declarado = campos_index.get("dominio")
    if declarado is None or declarado == dominio:
        return ""
    return (
        f'<p class="aviso">aviso: o <code>index.md</code> diz <code>dominio: {html.escape(declarado)}</code>, '
        f"mas o repositório está na pasta <code>{html.escape(dominio)}</code></p>"
    )


def origem(catalogo: Catalogo, repo: str, campos_index: dict[str, str]) -> str:
    remoto = campos_index.get("remoto", "")
    navegavel = url_navegavel(remoto)
    if navegavel:
        linha_remoto = f'remoto: <a href="{html.escape(navegavel)}">{html.escape(remoto)}</a>'
    else:
        linha_remoto = f"remoto: {html.escape(remoto) or 'nenhum'}"
    pasta_local = catalogo.pastas_locais().get(repo)
    if pasta_local:
        linha_local = f"clonado em <code>{html.escape(pasta_local)}</code>"
    else:
        linha_local = "não clonado nesta máquina"
    detalhes = " · ".join(
        f"{chave}: {html.escape(campos_index[chave])}" for chave in ("linguagens", "commit", "atualizado") if chave in campos_index
    )
    return f"<p>{linha_remoto}<br>{linha_local}<br>{detalhes}</p>"


def arestas(catalogo: Catalogo) -> list[tuple[str, str, bool]]:
    """(origem, destino, destino_existe) a partir de `## Depende de` de cada depende.md."""
    repos = catalogo.todos_os_repos()
    encontradas = []
    for repo, dominio in sorted(repos.items()):
        caminho = catalogo.raiz / dominio / repo / "depende.md"
        if not caminho.is_file():
            continue
        _, corpo = ler_pagina(caminho)
        vistos = []
        for alvo in WIKILINK.findall(secao(corpo, "Depende de")):
            destino = alvo.strip().partition("/")[0]
            if destino != repo and destino not in vistos:
                vistos.append(destino)
                encontradas.append((repo, destino, destino in repos))
    return encontradas


def pagina_dependencias(catalogo: Catalogo) -> str:
    renderizador = Renderizador(catalogo.todos_os_repos())
    linhas = "".join(
        f"<tr><td>{renderizador.link(de)}</td><td>→</td><td>{renderizador.link(para)}</td></tr>"
        for de, para, _ in arestas(catalogo)
    )
    corpo = "<h1>Dependências</h1>"
    corpo += f"<table><tr><th>repositório</th><th></th><th>depende de</th></tr>{linhas}</table>" if linhas else "<p>nenhuma</p>"
    return documento("dependências", corpo)


def pagina_busca(catalogo: Catalogo, termo: str) -> str:
    termo_normal = termo.strip().casefold()
    achados = []
    if termo_normal:
        for repo, dominio in sorted(catalogo.todos_os_repos().items()):
            pasta = catalogo.raiz / dominio / repo
            textos = (p.read_text(encoding="utf-8") for p in pasta.glob("*.md"))
            if any(termo_normal in texto.casefold() for texto in textos):
                achados.append(f'<li><a href="/r/{html.escape(dominio)}/{html.escape(repo)}">{html.escape(repo)}</a> — {html.escape(dominio)}</li>')
    resultado = "<ul>" + "".join(achados) + "</ul>" if achados else "<p>nada encontrado</p>"
    return documento(f"busca: {termo}", f"<h1>Busca: {html.escape(termo)}</h1>{resultado}")


# ---------------------------------------------------------------- HTTP

def criar_servidor(raiz: Path, locais: Path, porta: int) -> ThreadingHTTPServer:
    catalogo = Catalogo(raiz, locais)

    class Requisicao(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urllib.parse.urlsplit(self.path)
            segmentos = [urllib.parse.unquote(s) for s in url.path.split("/") if s]
            if not segmentos:
                self._responder(200, pagina_inicial(catalogo))
            elif segmentos == ["dependencias"]:
                self._responder(200, pagina_dependencias(catalogo))
            elif segmentos == ["busca"]:
                termo = urllib.parse.parse_qs(url.query).get("q", [""])[0]
                self._responder(200, pagina_busca(catalogo, termo))
            elif len(segmentos) == 3 and segmentos[0] == "r":
                conteudo = pagina_do_repo(catalogo, segmentos[1], segmentos[2])
                self._responder(*((200, conteudo) if conteudo else (404, documento("404", "<h1>não encontrado</h1>"))))
            else:
                self._responder(404, documento("404", "<h1>não encontrado</h1>"))

        def _responder(self, status: int, conteudo: str):
            dados = conteudo.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def log_message(self, formato, *args):
            pass

    return ThreadingHTTPServer((ENDERECO, porta), Requisicao)


def main(argv=None):
    aqui = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Serve o catálogo de domínios em 127.0.0.1.")
    parser.add_argument("--porta", type=int, default=8765)
    parser.add_argument("--raiz", type=Path, default=aqui / "dominios")
    parser.add_argument("--locais", type=Path, default=aqui / "locais.toml")
    args = parser.parse_args(argv)
    servidor = criar_servidor(args.raiz, args.locais, args.porta)
    print(f"http://{ENDERECO}:{servidor.server_address[1]}/  (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()


if __name__ == "__main__":
    sys.exit(main())
