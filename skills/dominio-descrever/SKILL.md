---
name: dominio-descrever
description: Use quando o humano pede para descrever um repositório para o catálogo de domínios — "descreve este repo", "gera as páginas de domínio", "dominio-descrever". Lê o repositório como uma pessoa leria e escreve cinco páginas markdown (index, oferece, depende, mapa, como-trabalhar) em `<central>/dominios/<dominio>/<repo>/`. O domínio é sempre explícito: se o pedido não diz, pergunta. Só lê o repositório alvo; nunca altera nem comita nele. NÃO use para alterar código (isso é `dominio-alterar`).
---

# dominio-descrever

Descreve **um** repositório (o alvo) em cinco páginas fixas, gravadas sob um domínio no projeto central.

## Insumos

O que a skill precisa saber antes de começar:

- **alvo**: o repositório a descrever — o caminho que o humano der; senão uma URL ou `dono/repo` do GitHub, clonada em `<pai do central>/<repo>`; senão o cwd.
- **projeto central**: a pasta do catálogo (tem `dominios/` e `servidor.py`). É o cwd se o cwd for um central; senão, o caminho que o humano der no pedido; senão, uma URL ou `dono/repo` do GitHub dada no pedido, clonada numa pasta nova; senão, **pergunte**. Não procure o central pelo disco nem o adivinhe. Numa máquina sem pastas locais, siga a seção “Máquina sem pastas locais” do `CLAUDE.md` do central.
- **domínio**: slug kebab-case (`imoveis`, `pagamentos`). Tem de vir **explícito** no pedido. Se não vier, **pergunte antes de ler o repositório**, listando os domínios que já existem (`<central>/dominios/*/`) e a opção de criar um novo. **Nunca** deduza o domínio do código, do nome do repo ou do caminho. Slug que não é kebab-case: pergunte de novo.

O destino é derivado, não é insumo: `<central>/dominios/<dominio>/<repo>/`, onde `<repo>` é o basename da pasta do alvo.

O que a skill lê para descrever (só no alvo, só leitura), nesta ordem — detalhada no passo 2 do procedimento:

1. Documentação: `README*`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING*`, `docs/` de alto nível, e `CODEOWNERS` (`.github/`, raiz ou `docs/`).
2. Manifestos de build e dependências (`pom.xml`, `package.json`, `pyproject.toml`, …).
3. Pontos de entrada.
4. Rotas/APIs oferecidas (controladores, handlers, routers).
5. Eventos (filas, tópicos, webhooks).
6. Tabelas (entidades, migrations, esquemas).
7. Arquivos lidos/gravados (disco, bucket).
8. O que consome (clientes HTTP, URLs base em configuração, bancos, filas, APIs externas).
9. Configuração e infraestrutura (`Dockerfile`, compose, CI) — só como complemento.

Mais: `git` de consulta no alvo (commit, `origin`), as páginas já gravadas no central (`<central>/dominios/*/*/index.md`, `oferece.md`, `depende.md`) e, só leitura, pastas irmãs do alvo, para ligar dependências entre repositórios.

## Regras duras

1. **O alvo é só leitura, sem exceção.** Não crie, não altere, não apague, não comite nada nele — nem pasta de saída.
2. Comandos permitidos no alvo: leitura de arquivos e `git` de consulta (`rev-parse`, `remote get-url`, `log`, `ls-files`, `status`). Nada de build, install ou teste — rodar build pode gerar arquivos no alvo.
3. Escreva **só** em `<central>/dominios/<dominio>/<repo>/`, na linha do repo no `<central>/locais.toml` e, se o domínio for novo, em `<central>/dominios/<dominio>/dominio.md`. A única outra escrita permitida é o clone do alvo ou do central, quando vêm do GitHub.
4. Sem script de extração: leia como uma pessoa leria. Não dependa de OpenAPI nem de docker-compose existirem.
5. Item que você não conseguiu confirmar lendo o código leva o sufixo `(não confirmado)`. Não invente.
6. No começo e no fim, rode `git -C <alvo> status --porcelain` e confira que a saída é idêntica. Se mudou, pare e diga o que mudou.
7. **Segredos nunca entram nas páginas.** Ao ler `.env*`, `application*.yml|properties`, `config/`, CI ou qualquer configuração, registre só o **nome** da variável ou chave e onde ela é lida — nunca o valor. Senha, token, chave de API, segredo OAuth, chave privada, string de conexão com credencial, URL com usuário/senha ou token: escreva o host sem a credencial ou só o nome da variável. Na dúvida, trate como segredo. As páginas vão para o Git, e valor copiado fica no histórico.

## Procedimento

0. **Insumos.** Resolva o central e o domínio (seção Insumos), perguntando o que faltar, **antes** de ler o alvo. Se `<central>/dominios/<dominio>/` não existe, confirme com o humano que é um domínio novo e crie a pasta com um `dominio.md` mínimo:
   ```
   ---
   name: <dominio>
   description: "(preencher: o domínio em uma linha)"
   type: dominio
   ---
   ## O que é
   (preencher pelo humano)
   ```
   Não escreva nada além disso no `dominio.md`; se ele já existe, não o toque.
1. **Identidade.** `git -C <alvo> rev-parse --short HEAD` (commit), `git -C <alvo> remote get-url origin` (remoto; vazio se não houver), data de hoje `AAAA-MM-DD`, e o **codeowner**: leia `.github/CODEOWNERS` (senão `CODEOWNERS`, senão `docs/CODEOWNERS`) e tome os donos da regra `*`, sem repetir, separados por vírgula (ex.: `@neon/time-a, @neon/time-b`). Regras por caminho (`*iam.tf*`, `/apps/x/`) não entram. Sem arquivo ou sem regra `*`: `não encontrado`. Não invente dono.
2. **Leitura**, nesta ordem, parando de aprofundar quando já sabe o suficiente:
   - `README*`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING*`, `docs/` de alto nível.
   - Manifestos de build e dependências (`pom.xml`, `build.gradle*`, `package.json`, `pyproject.toml`, `requirements*.txt`, `go.mod`, `Cargo.toml`, `*.csproj`, …) → linguagens, frameworks, comandos.
   - Pontos de entrada (`main`, `Application`, `index`, `app`, rotas do framework).
   - **Rotas/APIs oferecidas**: controladores, handlers, routers (`@RequestMapping`/`@GetMapping`…, `app.get`, `router.`, `urlpatterns`, `@app.route`, …). Liste cada rota-base e, quando cabível, os métodos.
   - **Eventos**: produtores/consumidores de fila ou tópico (Kafka, Rabbit, SQS, webhooks).
   - **Tabelas**: entidades/ORM, migrations (`db/migration`, `migrations/`, `*.sql`), esquemas.
   - **Arquivos**: o que o repo lê/grava em disco ou bucket (uploads, S3, relatórios).
   - **O que consome**: clientes HTTP (`fetch`, `axios`, `HttpClient`, `RestTemplate`, `WebClient`, `Feign`, `requests`), URLs base em configuração (`.env*`, `environment*.ts`, `application*.yml|properties`, `config/`), bancos, filas, APIs externas.
   - Configuração e infraestrutura (`Dockerfile`, compose, CI) — como complemento, nunca como única fonte.
3. **Dependências entre repositórios.** Para cada coisa consumida que pareça ser outro repositório (uma API própria da organização, um serviço irmão):
   - Liste os repositórios já descritos: pastas `<central>/dominios/*/*/index.md`, e pastas irmãs do alvo com `.git`.
   - Se o consumo bate com algo que um repositório conhecido oferece (rotas do `oferece.md` dele, ou rotas lidas no código da pasta irmã, só leitura), escreva `[[<repo>]]` e diga o porquê da ligação (ex.: "front chama `/api/v1/announcements`, que o back expõe").
   - Se não dá para saber qual repositório é, escreva como texto com `(não confirmado)`.
   - Dependência externa (ViaCEP, banco, bucket, provedor de pagamento) é texto, sem `[[...]]`.
   - Em `## Usado por`, liste os repositórios conhecidos que consomem este: os cujas páginas `depende.md` já apontam `[[<repo>]]` para ele, e os que o código de uma pasta irmã (só leitura) mostra chamando o que este oferece. Diga a evidência. Se nenhum, "nenhum". Não edite as páginas dos outros repositórios — o `Usado por` deles se acerta quando forem descritos de novo.
   - **Contrato espelhado**: se este repo repete um contrato de outro (enum, tipo, DTO, schema Zod/TS, cliente gerado — ex.: enum do back copiado no front), registre em `## Depende de`, na aresta daquele repo, um item `- [[<repo>]] — espelha <o quê> — \`<caminho/no/alvo>\``. Sem repo identificável, como texto com `(não confirmado)`.
   - `## Depende de` é dependência de execução (chamada, fila, banco, bucket). Acoplamento de build ou deploy (um compose que constrói o outro repo, um Terraform que lê o estado do outro) vai em `como-trabalhar.md`, não vira aresta.
4. **Escreva as cinco páginas** em `<central>/dominios/<dominio>/<repo>/` no formato abaixo. Se o repo já está descrito sob **outro** domínio, pare e pergunte (mover ou manter) antes de gravar.
5. **`locais.toml`**: no `locais.toml` da raiz do central, crie ou atualize a linha `<repo> = "<pasta do alvo com barras />"`; mantenha as outras linhas como estão. Esse arquivo não é versionado.
6. **Confira**: os cinco arquivos existem; nenhuma página tem valor de segredo (regra 7); cada um tem `name`, `description`, `type`; o `dominio` do `index.md` é o nome da pasta do domínio; o `index.md` tem `codeowner` (valor ou `não encontrado`); todas as seções obrigatórias existem; `git -C <alvo> status --porcelain` igual ao do começo.
7. **Entregue** em poucas linhas: onde gravou, as rotas-base achadas, as dependências `[[...]]` achadas e por quê, e o que ficou `(não confirmado)`. Não comite nada — nem no alvo, nem no central (o humano decide).

## Formato

Frontmatter YAML simples (`chave: valor`, sem aninhamento, sem listas YAML):

```
---
name: <repo>/<arquivo-sem-.md>     # index.md usa só <repo>
description: "<uma linha>"
type: repositorio | oferece | depende | mapa | como-trabalhar
---
```

`index.md` acrescenta, nesta ordem: `dominio: <slug>` (o domínio dado, igual à pasta onde a página fica), `remoto: <URL do origin>`, `codeowner: <donos da regra * do CODEOWNERS, ou não encontrado>`, `linguagens: <lista separada por vírgula>`, `commit: <HEAD curto>`, `atualizado: <AAAA-MM-DD>`. **Nunca** escreva caminho local da máquina nas páginas (nem `caminho:` no frontmatter, nem `C:\...` no texto): caminho local só vai no `locais.toml`. Caminhos **dentro** do alvo (`src/...`) são bem-vindos.

| arquivo | `type` | seções `##` obrigatórias, nesta ordem |
|---|---|---|
| `index.md` | `repositorio` | `O que faz`, `Páginas` |
| `oferece.md` | `oferece` | `APIs`, `Eventos`, `Tabelas`, `Arquivos` |
| `depende.md` | `depende` | `Depende de`, `Usado por` |
| `mapa.md` | `mapa` | `Onde fica o quê` |
| `como-trabalhar.md` | `como-trabalhar` | `Comandos`, `Convenções`, `Instruções do repositório` |

- Seção sem conteúdo escreve `nenhum`.
- Itens são listas: `- <coisa> — <para quê> — \`<caminho/no/alvo>\``.
- `## Páginas` do index tem exatamente: `- [[<repo>/oferece]]`, `- [[<repo>/depende]]`, `- [[<repo>/mapa]]`, `- [[<repo>/como-trabalhar]]`.
- Em `APIs`, a coisa é a rota-base com os métodos, ex.: `` - `/api/v1/users` (GET, POST, PUT /{id}) — cadastro de usuários — `src/.../UserController.java` ``.
- `Comandos` lista build, teste e execução como estão no repo (README, manifestos, scripts), sem rodá-los.
- `Convenções` registra, quando o repo tiver: convenções de teste (framework, onde ficam, padrão de nome); onde ficam configuração e ambiente (properties/`.env`/variáveis, segredos — só os nomes, nunca os valores —, CORS, permissões) e infraestrutura (Terraform/Helm/compose, CI). Isso alimenta o checklist de alterações marginais do `dominio-alterar`.
- `Instruções do repositório` resume o que `CLAUDE.md`/`AGENTS.md`/`CONTRIBUTING` mandam; se não existem, `nenhum`.
- Sem `##` extras e sem `#` de título no corpo: o servidor já mostra o nome do repo.
