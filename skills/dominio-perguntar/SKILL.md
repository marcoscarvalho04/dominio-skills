---
name: dominio-perguntar
description: Use quando o humano faz uma pergunta sobre os domínios do catálogo central — "dominio-perguntar", "quais repos usam PostgreSQL?", "quem consome a rota X?", "que rotas do back o front não usa?", "o que é afetado se eu mudar o enum Y?", "que domínios existem?". Responde lendo as páginas do catálogo (e, se não bastarem, o código dos repos, só leitura), citando a evidência. Só leitura, sem exceção: não grava nada no central nem nos repos. NÃO use para descrever um repositório (isso é `dominio-descrever`) nem para fazer a mudança (isso é `dominio-alterar`).
---

# dominio-perguntar

Responde perguntas gerais sobre os repositórios e domínios do catálogo, com evidência.

## Insumos

- **pergunta**: o que o humano quer saber. Se for ambígua a ponto de mudar a resposta (qual rota, qual enum, qual repo), pergunte antes de ler.
- **projeto central**: a pasta do catálogo (tem `dominios/` e `servidor.py`). É o cwd se o cwd for um central; senão, o caminho que o humano der no pedido; senão, uma URL ou `dono/repo` do GitHub dada no pedido, clonada numa pasta temporária; senão, **pergunte**. Não procure o central pelo disco nem o adivinhe.
- **domínio** (opcional): se o pedido diz um domínio, a resposta se restringe a `<central>/dominios/<dominio>/`; se não diz, valem todos os domínios. Domínio dado que não existe: diga quais existem (`<central>/dominios/*/`) e pare.

O que a skill lê, nesta ordem:

1. As páginas do catálogo: `dominios/*/dominio.md`, `dominios/*/*/index.md`, `oferece.md`, `depende.md`, `mapa.md`, `como-trabalhar.md`. É a fonte primária.
2. Só se as páginas não bastam: o código do repositório, só leitura, na pasta dada pela linha `<repo> = "<pasta>"` do `<central>/locais.toml`. Repo sem linha no `locais.toml` ou pasta que não existe (máquina nova, por exemplo): não procure pelo disco — clone o `remoto` do `index.md` numa pasta temporária fora do central e leia ali, sem gravar nada no `locais.toml`. Clone que falha: diga que o código não está disponível e responda só pelo catálogo.

## Regras duras

1. **Só leitura, sem exceção.** Não crie, não altere, não apague nada no central (nem páginas, nem `locais.toml`) nem em nenhum repositório.
2. Comandos permitidos: leitura de arquivos, `git` de consulta (`rev-parse`, `remote get-url`, `log`, `ls-files`, `status`, `show`, `grep`) e `git clone` numa pasta temporária fora do central e dos repos, só quando o item 2 da leitura pede. Nenhum `git` que altere estado (`switch`, `checkout`, `fetch`, `pull`, `add`, `commit`, `stash`…). Nada de build, install ou teste.
3. **Não invente.** O que não está nas páginas nem no código lido é "não consta no catálogo". Item marcado `(não confirmado)` nas páginas é repassado como não confirmado.
4. Resposta que veio do código, e não das páginas, diz isso explicitamente e sugere rodar `dominio-descrever` no repo para registrar no catálogo.
5. Pergunta que vira pedido de mudança ("e se eu mudar…", "dá para trocar…"): responda o impacto (quem é afetado, o que muda em cada repo), não altere nada, e diga que a mudança em si é `dominio-alterar`.

## Procedimento

0. **Insumos.** Resolva o central e o domínio (seção Insumos), perguntando o que faltar.
1. **Escopo.** Liste os domínios (`<central>/dominios/*/`, com o `dominio.md` de cada um, se houver) e os repositórios do escopo (`<central>/dominios/<dominio>/*/index.md`). Pasta de repo sem `index.md` não conta como repositório descrito.
2. **Leia as páginas que a pergunta pede.** Guia rápido:
   - "que domínios / repos existem", "o que faz X" → `dominio.md`, `index.md`;
   - rotas, eventos, tabelas, arquivos, enums de contrato → `oferece.md`;
   - "quem usa / consome / depende", bancos e APIs externas, contratos espelhados → `depende.md` (nos dois sentidos: `Depende de` de um e `Usado por` do outro) e `oferece.md` do dono;
   - "onde fica" → `mapa.md`;
   - comandos, testes, convenções, instruções do repo → `como-trabalhar.md`;
   - impacto de uma mudança → `oferece.md` do dono, `depende.md` de todos os repos do escopo atrás de `[[<dono>]]` e de espelhos (`espelha …`), `como-trabalhar.md` dos afetados.
   Siga os `[[...]]` que aparecerem, inclusive para outro domínio, se a pergunta pedir.
3. **Defasagem.** Para cada repositório citado na resposta que tenha pasta no `locais.toml` (ou clone temporário, que mostra o branch principal do remoto), compare `git -C <pasta> rev-parse --short HEAD` com o `commit` do `index.md`. Se diferem, a resposta avisa que as páginas daquele repo podem estar desatualizadas (diga os dois commits). Sem pasta local: não dá para conferir; diga só se a resposta depender disso.
4. **Código, só se preciso.** Se as páginas não bastam para responder (ex.: o `depende.md` lista rotas-base mas a pergunta é por método; a página está defasada no ponto perguntado), leia o código na pasta do `locais.toml`, só leitura, o mínimo para responder. Marque na resposta o que veio do código, com o arquivo.
5. **Responda** no formato abaixo.

## Formato da resposta

Curto, nesta ordem:

```
<resposta direta, em uma a poucas linhas ou uma lista curta>

Evidências:
- [[<repo>/<pagina>]] — <o que a página diz que sustenta a resposta>
- (do código) `<repo>:<caminho/no/repo>` — <o que o arquivo mostra>

Lacunas:
- <o que não consta no catálogo, o que é (não confirmado), defasagem de commit, código indisponível>
- <se veio do código: "rode `dominio-descrever` em <repo> para registrar">
- <se era pedido de mudança: "para fazer a mudança, `dominio-alterar`">
```

- Cite páginas como `[[<repo>/<pagina>]]` e o `index.md` como `[[<repo>]]`; o domínio, pelo caminho `dominios/<dominio>/dominio.md`.
- Sem lacunas, escreva `Lacunas: nenhuma`.
- Sem resposta: a resposta direta é "não consta no catálogo", e as lacunas dizem o que foi procurado.
