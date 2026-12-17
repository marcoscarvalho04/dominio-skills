---
name: dominio-alterar
description: Use quando o humano, no projeto central de domínios, pede uma mudança de negócio que pode tocar um ou mais repositórios — "dominio-alterar", "quero que o sistema X passe a…", "adiciona uma rota de … no domínio Y". Descobre pelas páginas do catálogo quais repositórios e arquivos mudam, propõe o plano e PARA para confirmação; só depois, num branch `dominio/<slug>` em cada repo, altera, testa, comita, atualiza as páginas e faz push do branch (PR só a pedido). É o caminho curto, para mudança pequena com o plano inline. NÃO use para descrever um repositório (isso é `dominio-descrever`), nem para demanda que pede spec, gate e veredito independente (isso é `dominio-especificar` → `dominio-orquestrar`).
---

# dominio-alterar

Roda com cwd no projeto central (a pasta com `dominios/`, `servidor.py` e `CLAUDE.md`). Leia o `CLAUDE.md` do central antes de começar: as seções “Máquina sem pastas locais” e “Travas comuns” valem aqui.

## Insumo

- **requisito**: o que o humano quer, em linguagem de negócio. Se for ambíguo a ponto de mudar quais repositórios são tocados, pergunte antes de planejar.

## Fase 1 — Planejar (nada é alterado)

1. Leia `dominios/*/dominio.md` para escolher o(s) domínio(s) do requisito.
2. Nos domínios escolhidos, leia `index.md`, `oferece.md` e `depende.md` de cada repositório candidato. Siga os `[[...]]` de `depende.md` (nos dois sentidos) para achar quem consome o que vai mudar.
3. Se precisar de mais precisão para listar arquivos, leia (só leitura) o código do repositório na pasta local resolvida como na Fase 2, passo 1.
4. **Alterações marginais.** Achados os repositórios e arquivos principais, percorra por repositório o checklist abaixo. Fonte primária: `como-trabalhar.md` e `depende.md` do repo (inclusive dependências e espelhos registrados como texto); se não bastar, o código (só leitura). Para cada item, diga o que muda, com arquivo, ou `não se aplica — <motivo curto>`:
   - **testes** — novos e ajustados;
   - **contrato espelhado no consumidor** — tipos, DTOs, schemas Zod/TS, enums duplicados, clientes gerados;
   - **migrations e dados existentes** — backfill, compatibilidade com linhas antigas;
   - **configuração e ambiente** — properties/`.env`/variáveis, Terraform/Helm/compose, segredos, CORS, permissões/rotas protegidas;
   - **segurança e autorização**;
   - **documentação do repo** — README, `CLAUDE.md`/`AGENTS.md`, OpenAPI se houver;
   - **observabilidade** — logs/métricas, quando cabível;
   - **páginas do catálogo** — `oferece.md`/`depende.md`/`mapa.md`/`como-trabalhar.md`.
5. Defina a **ordem de entrega** entre os repositórios (ex.: back antes do front, dono do contrato antes do consumidor) e a **compatibilidade** durante a transição: o consumidor velho quebra com o dono novo? Precisa de versão, flag ou campo opcional?
6. Apresente o plano:
   ```
   Ordem de entrega: <repo A> → <repo B> — <por quê>
   Compatibilidade: <o consumidor velho segue funcionando com o dono novo? versão/flag/campo opcional, ou "sem quebra — <motivo>">

   <repo> — <pasta local ou "a clonar do remoto em <pai do central>/<repo>">
     Principais:
       - <arquivo no alvo> — <o que muda>
     Marginais:
       - testes — <arquivo> — <o que muda> | não se aplica — <motivo>
       - contrato espelhado — …
       - migrations e dados — …
       - configuração e ambiente — …
       - segurança e autorização — …
       - documentação do repo — …
       - observabilidade — …
       - páginas do catálogo — <páginas> — <seções>
   ```
   seguido de uma linha `Push: dominio/<slug> em <repos com origin> e no central | só local`, dos testes que vai rodar (de `como-trabalhar.md`, marcando os que precisam de ambiente isolado) e do branch que vai usar: `dominio/<slug-do-requisito>` (slug curto, minúsculo, ASCII, com hífens — ex.: `dominio/rota-anuncios-destaque`), o mesmo em todos os repos e no central.
7. **Pare e peça confirmação.** Até a resposta, nenhum arquivo nem branch de nenhum repositório alvo é criado, alterado ou apagado — confira com `git -C <pasta> status --porcelain` e `git -C <pasta> branch --list` antes e depois de planejar. O humano pode cortar repositórios, arquivos ou alterações marginais do plano; vale o que ele confirmar.

## Branches — regra para as fases seguintes

- **Um branch por requisito, de mesmo nome em todo lugar:** `dominio/<slug>` em cada repositório confirmado e no projeto central. Se o `CLAUDE.md`/`AGENTS.md` do alvo tiver convenção própria de nome de branch ou de mensagem de commit, ela prevalece naquele repo (diga o nome usado na entrega).
- **Criado do principal atualizado:** descubra o principal (`git -C <pasta> symbolic-ref --short refs/remotes/origin/HEAD`, senão `main`/`master`); com remoto, `git -C <pasta> fetch origin` e `git -C <pasta> switch -c dominio/<slug> origin/<principal>`; sem remoto, a partir do `<principal>` local. Se a árvore de trabalho estiver suja ou o branch já existir, pare e pergunte.
- **Commits só no branch, nunca no principal.** Nunca `push --force`, nunca push no principal, nunca merge.

## Fase 2 — Alterar (para cada repositório confirmado, na ordem de entrega do plano)

1. **Resolva a pasta local**, nesta ordem, parando na primeira que achar:
   1. a linha `<repo> = "<pasta>"` do `locais.toml` do central (arquivo não versionado; pode não existir);
   2. as pastas vizinhas do projeto central (`../*`) cujo `git -C <pasta> remote get-url origin` seja igual ao `remoto` do `index.md` do repo;
   3. clone o `remoto` do `index.md` em `<pai do central>/<repo>` — o plano confirmado já disse “a clonar”. Clone que falha: pare naquele repo e diga o erro.
   Se precisar ler o código ainda na Fase 1, pode clonar já: o clone só cria a pasta, não muda o repositório.
   Ao achar por 2 ou 3, grave/atualize a linha do repo no `locais.toml`.
2. **Confira a identidade antes da primeira edição:** `git -C <pasta> remote get-url origin` tem que ser igual ao `remoto` do `index.md`. Se não for (ou não houver `origin`), **pare** e mostre os dois valores — não edite nada nesse repositório.
3. **Leia o `CLAUDE.md` e o `AGENTS.md` do repositório alvo** (os que existirem, na raiz e na pasta que vai editar) **antes da primeira edição nele.** As instruções deles prevalecem sobre esta skill sempre que conflitarem (estilo, testes, branch, commit, o que for).
4. **Crie o branch** `dominio/<slug>` como em "Branches".
5. Faça as alterações do plano confirmado — principais e marginais confirmadas, executadas do mesmo jeito —, e nada além delas.
6. Rode os comandos de teste de `como-trabalhar.md` (ou os que as instruções do repositório mandarem). Teste que altera ou apaga dados só roda em ambiente confirmado como isolado; sem como confirmar, não rode e reporte `não rodou — ambiente não confirmado como isolado`. Se falharem por causa da mudança, corrija; se falharem por motivo alheio, diga e siga.
7. **Comite no branch** `dominio/<slug>` (`git -C <pasta> add <arquivos>` e `git -C <pasta> commit`), com a convenção de mensagem do repo se houver.

## Fase 3 — Atualizar o catálogo

No projeto central, crie o branch `dominio/<slug>` (mesma regra de "Branches") e, para cada repositório alterado:

1. Reescreva só as seções afetadas das páginas (`oferece.md` para rota/evento/tabela nova, `depende.md` para dependência nova — nos dois repos da aresta, `mapa.md` para pasta nova, `como-trabalhar.md` para comando novo), no formato da skill `dominio-descrever` e do `CLAUDE.md` do central — só nomes de variável, nunca valores de segredo.
2. No `index.md`, atualize `commit` para `git -C <pasta> rev-parse --short HEAD` (o HEAD do branch `dominio/<slug>` do alvo) e `atualizado` para a data de hoje.
3. Não escreva caminho local nas páginas versionadas; só no `locais.toml`.
4. Comite as páginas no branch `dominio/<slug>` do central.

## Fase 4 — Publicar

1. **Push:** só nos repositórios (e no central) que a linha `Push` do plano confirmado lista, `git -C <pasta> push -u origin dominio/<slug>`. Sem remoto, ou fora da lista, diga que o branch ficou só local.
2. **PR só se o humano pedir.** Se pedir: um PR por repo, cada um citando os branches/PRs dos outros repos do mesmo requisito.
3. **Rejeição:** se o humano rejeitar a mudança, pergunte antes de apagar qualquer branch local ou remoto; só apague o que ele confirmar.

## Entrega

Resumo por repositório (alvos e central), na ordem de entrega: branch, commits (hash curto e mensagem), arquivos alterados separados em **principais** e **marginais**, testes rodados e resultado, link do branch remoto (ou "só local"), e quais páginas do catálogo foram reescritas.
