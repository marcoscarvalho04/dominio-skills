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

**Segredos nunca entram nas páginas.** De `.env*`, `application*.yml|properties`, `config/`, CI ou qualquer outro arquivo, registre só o **nome** da variável ou chave e onde ela é lida (ex.: `` - `PAGAMENTO_API_KEY` — chave do provedor — `src/config/pagamento.ts` ``), nunca o valor. Vale para senha, token, chave de API, segredo de cliente OAuth, chave privada, string de conexão com credencial e URL com usuário/senha ou token na query: dessas, escreva o host sem a credencial ou só o nome da variável. Na dúvida se um valor é segredo, trate como segredo. As páginas são versionadas: valor copiado vai para o histórico do Git.

## Máquina sem pastas locais
As skills funcionam também numa máquina nova (por exemplo, uma sessão em nuvem), sem o central nem os repos clonados e sem `locais.toml`:
- **Central:** o cwd, se for um central; senão o caminho dado; senão uma URL ou `dono/repo` do GitHub dada no pedido — clone numa pasta nova e use-a; senão **pergunte**. Não procure pelo disco.
- **Pasta de um repo do catálogo**, nesta ordem: a linha do `locais.toml`; uma pasta vizinha do central cujo `origin` seja igual ao `remoto` do `index.md`; um clone do `remoto` em `<pai do central>/<repo>` (o clone só cria a pasta, não muda nada no remoto). Ao clonar, grave a linha no `locais.toml` — exceto em skill só leitura (`dominio-perguntar`), que clona numa pasta temporária fora do central e não grava nada.
- Clone que falha (sem acesso, sem rede): pare naquele repo e diga o erro; não invente a pasta.
- Skills instaladas em `~/.claude/skills/` não sobrevivem a uma máquina nova: rode `python instalar.py` depois de clonar o central, ou leia `skills/<nome>/SKILL.md` direto do central.

## Travas comuns
Toda skill que comita, faz push ou roda testes segue as mesmas travas:
- **Commit** só no branch `dominio/<slug>` (do repo alvo ou do central) — nunca no principal, nunca no branch que por acaso estiver em uso. Árvore suja ou branch inesperado: pare e pergunte.
- **Push** só de `dominio/<slug>`, sem `--force`, e só nos repos que o plano confirmado (`dominio-alterar`) ou a spec aprovada no gate listam como recebendo push. Nunca push no principal, nunca merge.
- **Teste ou comando que altera ou apaga dados** (migration, seed, teste de integração contra banco, fila ou serviço) só roda depois de confirmar que o ambiente é isolado (local, container, banco de teste). Sem como confirmar: não rode e reporte `não rodou — ambiente não confirmado como isolado`.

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
