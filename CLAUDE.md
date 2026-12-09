# dominio-skills — projeto central de domínios

Ferramenta do catálogo de repositórios agrupados por domínio de negócio: as skills `dominio-descrever`, `dominio-perguntar`, `dominio-alterar` e a cadeia `dominio-especificar` → `dominio-orquestrar` (com `dominio-codificar`, `dominio-verificar`, `dominio-homologar`), o instalador e o servidor HTML. Este repositório é um **projeto central**: as skills o reconhecem por ter `dominios/` e `servidor.py`. Ele nasce sem dados — `dominios/` só tem `.gitkeep` — e cada clone começa o próprio catálogo ali. Specs: `docs/specs/d1-projeto-central.md` (cita o piloto em que foi validada; é registro, não estado deste repo) e `docs/specs/d2-cadeia-especificar.md`.

## O que mora aqui
- `dominios/<dominio>/<repo>/` — cinco páginas por repositório (`index.md`, `oferece.md`, `depende.md`, `mapa.md`, `como-trabalhar.md`), geradas pela skill `dominio-descrever`. O domínio é a pasta onde o repo está; o `index.md` repete o slug no campo `dominio` (o servidor avisa se divergir da pasta).
- `dominios/<dominio>/dominio.md` — opcional, `type: dominio`: o que o domínio é.
- `locais.toml` — **não versionado**: `<repo> = "<pasta local>"` desta máquina (barras `/`). Páginas versionadas não guardam caminho local, só `remoto` (URL do `origin`).
- `specs/<slug>.md` e `specs/<slug>-veredito.md` — spec de domínio e veredito da cadeia, versionados no branch `dominio/<slug>` do central.
- `skills/` — fonte das skills; `python instalar.py` copia para `~/.claude/skills/`.
- `servidor.py` — HTML só leitura em `127.0.0.1`.
- `testes/` — `fixtures/dominios/ficticio/` é um catálogo de mentira usado pelos testes do servidor e do formato; `test_paginas.py` também confere o formato de tudo o que existir em `dominios/`.

## Formato das páginas
Frontmatter `chave: valor` sem aninhamento: `name` (`<repo>` no index, `<repo>/<arquivo>` nas outras), `description`, `type` (`repositorio | oferece | depende | mapa | como-trabalhar`). `index.md` acrescenta `dominio`, `remoto`, `codeowner` (donos da regra `*` do CODEOWNERS, ou `não encontrado`), `linguagens`, `commit`, `atualizado`.

Seções `##` obrigatórias (vazias escrevem "nenhum"):
- `index.md`: `O que faz`, `Páginas`
- `oferece.md`: `APIs`, `Eventos`, `Tabelas`, `Arquivos`
- `depende.md`: `Depende de`, `Usado por`
- `mapa.md`: `Onde fica o quê`
- `como-trabalhar.md`: `Comandos`, `Convenções`, `Instruções do repositório`

Itens: `- <coisa> — <para quê> — \`<caminho/no/alvo>\``. Outro repo é `[[<repo>]]`; dependência externa é texto. Não confirmado no código leva `(não confirmado)`.

## Como a skill `dominio-alterar` lê isto
`dominios/*/dominio.md` para achar o domínio; depois `index.md`, `oferece.md`, `depende.md` dos candidatos; `como-trabalhar.md` para os comandos de teste; `locais.toml` para achar a pasta local.

## Como a skill `dominio-perguntar` lê isto
Só leitura. Páginas de `dominios/` como fonte primária (restritas a um domínio, se dado), citadas como `[[<repo>/<pagina>]]`; o código do repo (pasta do `locais.toml`) só se as páginas não bastarem, dito na resposta; `commit` do `index.md` comparado com o HEAD da pasta para avisar defasagem.

## Dois caminhos de mudança
- **`dominio-alterar`** — caminho curto: mudança pequena, plano inline, confirmação, altera nos branches.
- **`dominio-especificar` → `dominio-orquestrar`** — demanda que pede spec, gate e veredito: a cadeia do echo-skills adaptada ao catálogo. A spec (domínio explícito; repos com pasta do `locais.toml` e `origin` conferido; ordem de entrega; compatibilidade; critérios por repo ou contrato; marginais) para no gate; o orquestrador despacha `dominio-codificar`, `dominio-verificar` e `dominio-homologar` em subagentes isolados. Páginas do catálogo são reescritas só na homologação; merge só com o sim do humano.

## Trabalhando neste repo
- Python 3, só stdlib. Testes: `python -m unittest discover -s testes`.
- **Desenvolvimento em branches:** cada spec, emenda ou mudança deste repo vai num branch próprio, criado de `main`; merge em `main` só depois da aprovação do humano. Nunca comitar direto em `main` (rollback seguro = descartar o branch).
- Mudança em `skills/` só chega ao Claude Code depois de `python instalar.py`.
- Não editar páginas de `dominios/` à mão sem atualizar `commit`/`atualizado` do `index.md`.
