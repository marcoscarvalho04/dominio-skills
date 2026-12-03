# d1-projeto-central

## Intenção
O humano descreve cada repositório com uma skill, cola a descrição sob um domínio no projeto central, pede mudanças a uma segunda skill que sabe onde mexer, e navega tudo num HTML servido localmente.

## Depende de
nenhuma

## Critérios
- [ ] **C1** `[integracao]` — Depois de `python instalar.py`, existem `~/.claude/skills/dominio-descrever/SKILL.md`, `~/.claude/skills/dominio-alterar/SKILL.md` e `~/.claude/skills/dominio-perguntar/SKILL.md` (emenda E5) com conteúdo byte a byte igual ao de `skills/<nome>/SKILL.md` do repo; rodar de novo após editar a fonte sobrescreve a cópia.
- [ ] **C2** `[dominio]` — Por execução: `dominio-descrever` rodada em `imoveis-back` com central `dominios` e domínio `imoveis` gera `dominios/imoveis/imoveis-back/` com exatamente os cinco arquivos do formato, cada um com frontmatter contendo `name`, `description` e `type`.
- [ ] **C3** `[dominio]` — Por execução: o `oferece.md` gerado para `imoveis-back` lista as oito rotas-base de `@RequestMapping` (`/api/v1/announcements`, `auth`, `backoffice`, `companies`, `enderecos`, `imagens`, `plans`, `users`).
- [ ] **C4** `[dominio]` — Por execução: o `depende.md` gerado para `imoveis-front` contém o link `[[imoveis-back]]` na seção `## Depende de`.
- [ ] **C5** `[dominio]` — Por execução: `git status --porcelain` dos dois repositórios piloto é idêntico antes e depois de `dominio-descrever` rodar neles (o destino é sempre o central; emenda E3).
- [ ] **C6** `[integracao]` — `servidor.py` importa só módulos da biblioteca padrão: todo `import` do arquivo está em `sys.stdlib_module_names`.
- [ ] **C7** `[experiencia]` — `GET /` responde 200 com um item por pasta em `dominios/`, e sob cada domínio um link por pasta de repositório que tenha `index.md`.
- [ ] **C8** `[experiencia]` — `GET /r/<dominio>/<repo>` renderiza os cinco arquivos do repositório como HTML: cada `## Título` do markdown vira um `<h2>` na resposta.
- [ ] **C9** `[experiencia]` — Na página renderizada, `[[<repo>]]` que existe em qualquer domínio vira `<a href="/r/<dominio>/<repo>">`.
- [ ] **C10** `[dominio]` — `GET /dependencias` lista a aresta `imoveis-front → imoveis-back` derivada do link em `depende.md`; sem o link no arquivo, a aresta não aparece.
- [ ] **C11** `[experiencia]` — Um `[[nome]]` que não resolve para repositório nem página do catálogo aparece marcado como não resolvido (texto, sem `<a>`), e a página responde 200.
- [ ] **C12** `[experiencia]` — `GET /busca?q=announcements` lista os repositórios cujas páginas contêm o termo (sem diferenciar maiúsculas), com link para cada um; termo sem ocorrência mostra "nada encontrado".
- [ ] **C13** `[dominio]` — Por execução: dado um requisito, `dominio-alterar` apresenta a lista de repositórios e arquivos que mudam e pede confirmação; até a resposta, `git status --porcelain` e `git branch --list` de todo repositório alvo seguem inalterados (nenhum branch criado).
- [ ] **C14** `[dominio]` — `skills/dominio-alterar/SKILL.md` manda ler o `CLAUDE.md` e o `AGENTS.md` do repositório alvo antes da primeira edição nele, e diz que essas instruções prevalecem sobre a skill.
- [ ] **C15** `[dominio]` — Por execução: depois de `dominio-alterar` terminar uma mudança que adiciona uma rota, a mudança está comitada no branch `dominio/<slug>` do alvo (o principal não ganhou commit), o `oferece.md` do repositório no branch `dominio/<slug>` do projeto central lista a rota nova, e o frontmatter `commit` do `index.md` é o HEAD desse branch do alvo (emenda E2).
- [ ] **C16** `[dominio]` — Por execução (emenda E1): o `index.md` gerado para cada repo piloto tem `remoto` igual a `git -C <alvo> remote get-url origin` e não tem `caminho`; `locais.toml` do central tem a linha `<repo> = "<pasta local>"` de cada um e está no `.gitignore` (`git check-ignore locais.toml` sai 0).
- [ ] **C17** `[experiencia]` — `GET /r/<dominio>/<repo>` mostra o `remoto` como `<a href="<remoto>">` (SSH `git@host:dono/repo.git` vira `https://host/dono/repo`) e indica "clonado em `<pasta>`" quando `locais.toml` tem o repo, ou "não clonado nesta máquina" quando não tem; `GET /` funciona sem `locais.toml`.
- [ ] **C18** `[dominio]` — `skills/dominio-alterar/SKILL.md` manda resolver a pasta local na ordem `locais.toml` → pastas vizinhas do central cujo `origin` = `remoto` → perguntar ao humano ou oferecer clonar do `remoto`; e manda conferir, antes da primeira edição, que o `origin` da pasta é igual ao `remoto`, parando se não for.
- [ ] **C19** `[dominio]` — (emenda E2) `skills/dominio-alterar/SKILL.md` manda: criar em cada repo afetado e no central o branch `dominio/<slug-do-requisito>` a partir do principal atualizado; comitar só nele, nunca no principal (convenção de branch/commit do `CLAUDE.md`/`AGENTS.md` do alvo prevalece); no fim `git push -u origin <branch>` em cada alvo com remoto, sem force-push e sem push no principal; abrir PR só se o humano pedir (um por repo, citando os outros); entregar resumo por repo (branch, commits, testes, link do branch remoto); perguntar antes de apagar branches na rejeição.
- [ ] **C20** `[dominio]` — (emenda E3) `skills/dominio-descrever/SKILL.md` exige o domínio (slug kebab-case) e o projeto central explícitos e manda perguntar, antes de ler o alvo, o que faltar — listando `<central>/dominios/*/` e a opção de domínio novo —, nunca deduzindo o domínio; grava em `<central>/dominios/<dominio>/<repo>/`, sem destino padrão no alvo. Todo `index.md` em `dominios/` tem `dominio` igual à pasta onde está; `GET /r/<dominio>/<repo>` mostra um aviso (`class="aviso"`) quando o campo diverge da pasta e nenhum quando bate ou falta.
- [ ] **C21** `[dominio]` — (emenda E4) `skills/dominio-alterar/SKILL.md` manda, na Fase 1, percorrer por repositório o checklist de alterações marginais (testes; contrato espelhado no consumidor; migrations e dados existentes; configuração e ambiente; segurança e autorização; documentação do repo; observabilidade; páginas do catálogo), cada item com o que muda e o arquivo ou `não se aplica — <motivo>`; o formato do plano traz `Ordem de entrega`, `Compatibilidade` e, por repo, `Principais` e `Marginais`; a Fase 2 executa as marginais confirmadas como as principais, na ordem de entrega; a Entrega separa principais e marginais. `skills/dominio-descrever/SKILL.md` manda registrar contrato espelhado em `## Depende de` e convenções de teste, config/ambiente e infra em `Convenções` de `como-trabalhar.md`.
- [ ] **C22** `[dominio]` — (emenda E5) `skills/dominio-perguntar/SKILL.md` existe com frontmatter `name: dominio-perguntar` e `description` com gatilhos e "NÃO use para" apontando `dominio-descrever` e `dominio-alterar`; manda: só leitura sem exceção (nada gravado no central nem nos repos, nenhum git que altere estado, nada de build/teste); central = cwd se for central, senão o caminho dado, senão pergunta, sem procurar no disco; domínio opcional que restringe; páginas do catálogo como fonte primária citadas `[[<repo>/<pagina>]]`; código (pasta do `locais.toml`, só leitura) só se as páginas não bastarem, dito na resposta, com sugestão de `dominio-descrever`; aviso de defasagem quando `rev-parse --short HEAD` difere do `commit` do `index.md`; `(não confirmado)` repassado; "não consta no catálogo" quando não há resposta; pergunta de mudança responde o impacto e aponta `dominio-alterar`; resposta em três partes: resposta direta, evidências, lacunas.

## Contrato técnico

**Estrutura do repo central** (`<central>`):
```
dominios/
  CLAUDE.md                 # o que é o repo, como a skill 2 o lê
  README.md                 # uso em 4 passos
  .gitignore                # contém locais.toml
  locais.toml               # NÃO versionado: <repo> = "<pasta local>" desta máquina
  instalar.py               # copia skills/* para ~/.claude/skills/ (stdlib, copia, não symlink)
  servidor.py               # python servidor.py [--porta 8765] [--raiz dominios]
  skills/
    dominio-descrever/SKILL.md
    dominio-alterar/SKILL.md
  dominios/
    <dominio>/
      dominio.md            # opcional: o que o domínio é; type: dominio
      <repo>/               # pasta gerada pela skill 1, colada aqui
  testes/test_servidor.py   # unittest da stdlib, fixtures em testes/fixtures/
  docs/specs/
```
O domínio de um repositório é **a pasta onde ele está**; o `index.md` repete o slug no campo `dominio` (emenda E3), e a pasta prevalece se divergirem. Nome da pasta do repo = basename do repositório alvo.

**Pasta de repositório** — cinco arquivos, sempre os mesmos. Frontmatter YAML simples (`chave: valor`, sem aninhamento), compatível com ai-memory:
```
---
name: <repo>/<arquivo-sem-.md>     # index.md usa só <repo>
description: "<uma linha>"
type: repositorio | oferece | depende | mapa | como-trabalhar
---
```
`index.md` acrescenta: `dominio` (slug da pasta do domínio; emenda E3), `remoto` (URL do `origin` do alvo; vazio se não houver), `linguagens` (lista separada por vírgula), `commit` (HEAD curto do alvo), `atualizado` (AAAA-MM-DD).

| arquivo | seções `##` obrigatórias (vazias escrevem "nenhum") |
|---|---|
| `index.md` | `O que faz`, `Páginas` (links `[[<repo>/oferece]]` etc.) |
| `oferece.md` | `APIs`, `Eventos`, `Tabelas`, `Arquivos` |
| `depende.md` | `Depende de`, `Usado por` |
| `mapa.md` | `Onde fica o quê` |
| `como-trabalhar.md` | `Comandos`, `Convenções`, `Instruções do repositório` |

Itens são listas: `- <coisa> — <para quê> — \`<caminho/no/alvo>\``. Dependência de outro repositório é `[[<repo>]]`; dependência externa (ViaCEP, banco, bucket) é texto, sem link. Links internos usam `[[<repo>/<arquivo>]]`.

**Skill 1 `dominio-descrever`**: insumos alvo, projeto central e domínio, os dois últimos explícitos — perguntados antes de ler o alvo se faltarem (emenda E3); destino derivado `<central>/dominios/<dominio>/<repo>/`. Lê o repositório como uma pessoa leria — README, CLAUDE.md/AGENTS.md, manifestos de build, pontos de entrada, rotas, esquemas, configuração — em qualquer linguagem, sem script de extração e sem depender de OpenAPI ou docker-compose. Escreve só dentro de `<central>/dominios/<dominio>/<repo>/`, a linha do repo no `locais.toml` do central e, para domínio novo, um `dominio.md` mínimo. Item que não conseguiu confirmar lendo o código leva o sufixo `(não confirmado)`.

**Skill 2 `dominio-alterar`**: roda com cwd no repo central. Lê `dominios/*/dominio.md` e `index.md`/`oferece.md`/`depende.md` dos candidatos; propõe plano (repositório → arquivos → o quê) e para para confirmação; para cada repo confirmado resolve a pasta local (`locais.toml` → vizinhas do central com `origin` = `remoto` → pergunta/oferece clonar), confere o `origin`, lê o `CLAUDE.md`/`AGENTS.md` dele, altera, roda os comandos de teste de `como-trabalhar.md`; no fim reescreve as seções afetadas das páginas daquele repo e `commit`/`atualizado` do `index.md`. Trabalha em branches (emenda E2): o slug do requisito vai no plano; após a confirmação, cada repo afetado e o central ganham `dominio/<slug>` criado do principal atualizado; mudança e páginas são comitadas nesse branch, nunca no principal (convenção do alvo prevalece); no fim faz `git push -u origin <branch>` em cada repo com remoto — nunca force-push, nunca push no principal; PR só a pedido do humano, um por repo citando os outros. Entrega um resumo por repo: branch, commits, testes rodados, link do branch remoto. Emenda E4: o plano lista, por repo, as alterações **principais** e as **marginais** (checklist fixo, item a item com arquivo ou "não se aplica — motivo"), mais a **ordem de entrega** entre repos e a **compatibilidade** na transição; as marginais confirmadas são executadas como as principais e a entrega as separa. Fonte do checklist: `como-trabalhar.md` (convenções de teste, config/ambiente, infra) e `depende.md` (inclusive contratos espelhados) do repo, que a skill 1 passa a registrar; código só se preciso.

**Servidor**: renderizador markdown mínimo próprio (títulos, listas, parágrafos, código em bloco e inline, tabelas, `[[...]]`); lê o disco a cada requisição (sem cache, sem índice). Rotas: `/`, `/r/<dominio>/<repo>` (com aviso quando o `dominio` do `index.md` diverge da pasta; emenda E3), `/dependencias`, `/busca?q=`. HTML escapa o conteúdo do markdown. Só escuta em `127.0.0.1`.

## Fora de escopo
- Análise estática / extrator: a skill lê como pessoa, decisão do humano.
- Grafo desenhado (SVG/JS): `/dependencias` é tabela; desenho vem depois, se fizer falta.
- Versionamento do formato: o formato é este; muda editando a spec.
- Dependência do ai-memory para funcionar: só compatibilidade de formato.
- Edição pelo HTML: o servidor é só leitura.
- Abrir PR sem pedido do humano, merge nos alvos, force-push (emenda E2).
- Tocar `domain-sle`, `sle-dominios` ou echo-skills.

## Plano
1. `CLAUDE.md`, `README.md` — o contrato acima, resumido para quem trabalha no repo.
2. `instalar.py` — C1.
3. `servidor.py` + `testes/test_servidor.py` com `testes/fixtures/` (domínio de mentira com dois repos, um link resolvido e um não) — C6–C12.
4. `skills/dominio-descrever/SKILL.md` — formato e procedimento da skill 1.
5. Piloto: instalar, rodar a skill 1 nos dois repos do `imoveis` com destino `<central>/dominios/imoveis/`, commitar as pastas — C2–C5; servir e conferir C7–C12 com dados reais.
6. `skills/dominio-alterar/SKILL.md` — C14; piloto com um requisito pequeno, aprovado pelo humano, no `imoveis` — C13, C15.

Fatias: **A** = passos 1–3 (C1, C6–C12), fecha sozinha com fixtures. **B** = passos 4–5 (C2–C5). **C** = passo 6 (C13–C15), depende de B ter pastas reais. Ordem A → B → C.

## Perguntas em aberto
1. **Destino padrão da skill 1.** Gravar em `<alvo>/.dominio/` cria arquivos não rastreados no alvo (o humano depois recorta e cola); a alternativa é exigir o argumento `destino` sempre. Insumo: preferência do humano. Recomendação: padrão `<alvo>/.dominio/`, e no piloto passar o destino no central (C5 já assume isso).
2. **Requisito do piloto da skill 2** (C13, C15 — fatia C). Ela altera código real em `imoveis-back`/`front`. Insumo: qual mudança pequena o humano aceita ver aplicada (ex.: uma rota nova de leitura). Bloqueia só a fatia C.

## Gate — 2026-11-18
Aprovada com as recomendações: destino padrão `<alvo>/.dominio/`; cinco arquivos fixos; `/dependencias` em tabela; skill 2 não comita nos alvos sem pedido; piloto da fatia C = rota nova só de leitura no back consumida pelo front.

**Emenda E1 — caminho local fora das páginas versionadas** (C16–C18):
1. `index.md` ganha `remoto` (URL do `origin`, preenchido pela skill 1); `caminho` sai das páginas versionadas — o path de uma máquina não vale na outra.
2. `locais.toml` no central, fora do git, mapeia `<repo> = "<pasta local>"`; a skill 1 grava/atualiza a linha do repo descrito.
3. A skill 2 resolve a pasta local na ordem `locais.toml` → vizinhas do central com `origin` = `remoto` → pergunta ou oferece clonar; antes de alterar, confere que o `origin` bate com o `remoto` e para se não bater.
4. O servidor mostra o `remoto` como link e se o repo está clonado nesta máquina (via `locais.toml`).

Fatias com a emenda: **A** ganha C17; **B** ganha C16; **C** ganha C18.

**Emenda E2 — 2026-11-18 — dominio-alterar em branches; projeto em branches** (C13, C15, C19):
1. Para cada requisito a skill 2 usa um branch de mesmo nome, `dominio/<slug-do-requisito>`, em todos os repositórios afetados e no projeto central, criado a partir do branch principal atualizado de cada repo. As alterações são comitadas nesse branch, nunca no principal; a convenção de branch/commit do `CLAUDE.md`/`AGENTS.md` do alvo prevalece quando existir. A atualização das páginas do catálogo vai no branch de mesmo nome do central.
2. No fim a skill faz `git push -u origin <branch>` em cada repo alvo que tenha remoto; abre PR **só** se o humano pedir (um PR por repo, citando os outros). Nunca force-push, nunca push no principal. Entrega um resumo por repo: branch, commits, testes rodados, link do branch remoto.
3. Rejeição: pergunta antes de apagar branches locais ou remotos.
4. Substitui a regra do gate "skill 2 não comita nos alvos sem pedido".
5. O desenvolvimento do próprio `dominios` passa a ser em branches: cada spec/emenda/mudança num branch próprio, merge em `main` só depois da aprovação do humano (registrado no `CLAUDE.md`).

Fatias com a emenda: **C** ganha C19 e C13/C15 passam a conferir branches.

**Emenda E3 — 2026-11-18 — domínio explícito na dominio-descrever, perguntado se faltar** (C2, C5, C20):
1. Decisão do humano: o domínio "tem de estar explícito. Se não tiver, tem de ser perguntado." A skill 1 ganha o insumo obrigatório **domínio** (slug kebab-case). Se o pedido não o diz, ela pergunta **antes de ler o repositório**, listando `<central>/dominios/*/` e a opção de criar um novo. Nunca deduz o domínio do código, do nome do repo nem do caminho.
2. **Projeto central** também explícito: o cwd, se for um central (`dominios/` + `servidor.py`); senão o caminho dado no pedido; senão pergunta. Escolhido o mais simples: a skill instalada é uma cópia e não sabe de forma inequívoca onde o central está, então não procura nem adivinha.
3. O destino deixa de ser insumo e passa a ser derivado: `<central>/dominios/<dominio>/<repo>/`. Domínio novo (confirmado com o humano) ganha a pasta e um `dominio.md` mínimo (`name`, `type: dominio`; descrição e "O que é" marcadas para o humano preencher). Sai o padrão `<alvo>/.dominio/` (resolve a pergunta em aberto 1): o alvo fica só leitura sem exceção (regra dura 1).
4. `index.md` ganha `dominio: <slug>` no frontmatter. A pasta continua sendo a verdade; o servidor mostra um aviso na página do repo quando o campo não bate com a pasta (pasta movida sem reescrever o campo). Repo sem o campo: sem aviso.
5. A seção "Insumos" da skill passa a dizer também o que ela lê para descrever (as fontes, na ordem do procedimento).
6. As duas páginas `index.md` do piloto ganham `dominio: imoveis`.

Fatias com a emenda: **A** ganha a parte de servidor de C20 (fixture); **B** ganha a parte de skill e páginas de C20 e C2/C5 passam a usar o central e o domínio como insumos.

**Emenda E4 — 2026-11-18 — dominio-alterar levanta alterações marginais, ordem de entrega e compatibilidade** (C21):
1. Pedido do humano: a skill 2 levanta também o que muda além do arquivo óbvio, e isso aparece no plano, porque é útil para os prompts. Na Fase 1, depois de achar repositórios e arquivos principais, ela percorre por repositório um checklist fixo — testes; contrato espelhado no consumidor (tipos, DTOs, schemas Zod/TS, enums duplicados, clientes gerados); migrations e dados existentes; configuração e ambiente (properties/`.env`, Terraform/Helm/compose, segredos, CORS, permissões/rotas protegidas); segurança e autorização; documentação do repo (README, `CLAUDE.md`/`AGENTS.md`, OpenAPI); observabilidade quando cabível; páginas do catálogo — e para cada item diz o que muda, com arquivo, ou "não se aplica — <motivo curto>". Fonte primária: `como-trabalhar.md` e `depende.md` do repo; código (só leitura) se preciso.
2. O plano ganha a **ordem de entrega** entre repositórios (ex.: back antes do front) e a **compatibilidade** na transição (o consumidor velho quebra com o dono novo? versão/flag/campo opcional?).
3. Fase 2: as marginais confirmadas são executadas como as principais, repo a repo na ordem de entrega. Entrega: o resumo separa "principais" e "marginais".
4. Skill 1: `depende.md` registra contrato espelhado como item da aresta (`- [[<repo>]] — espelha <o quê> — <caminho>`); `Convenções` de `como-trabalhar.md` registra convenções de teste, onde ficam config/ambiente e infra. Sem seção nova: o formato das cinco páginas não muda.

Fatias com a emenda: **C** ganha C21 (conferido lendo os dois SKILL.md).

**Emenda E5 — 2026-11-19 — terceira skill, `dominio-perguntar`, só leitura** (C1, C22):
1. Pedido do humano: uma skill para perguntas gerais sobre os domínios do catálogo (quem usa o quê, quem consome uma rota, que rotas não são usadas, impacto de mudar um enum, que domínios existem).
2. Só leitura, sem exceção: não grava no central nem nos repos; só `git` de consulta; nada de build/teste.
3. Insumos: central como na skill 1 (cwd, caminho dado ou pergunta); domínio opcional, que restringe a resposta.
4. Fonte primária são as páginas; o código (pasta do `locais.toml`) só se elas não bastarem, e a resposta diz que veio do código e sugere `dominio-descrever`. Avisa defasagem comparando o HEAD da pasta com o `commit` do `index.md`. `(não confirmado)` é repassado; sem resposta, "não consta no catálogo".
5. Pergunta que vira pedido de mudança: responde o impacto e aponta `dominio-alterar`.
6. `instalar.py` já copia toda pasta de `skills/` com `SKILL.md`; um teste confere que as três skills do repo são instaladas.

Fatias com a emenda: **C** ganha C22 (conferido lendo o SKILL.md e por um ensaio de pergunta contra o `imoveis`).
