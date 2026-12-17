---
name: dominio-homologar
description: Use no FIM de um ciclo de specs de domínio — quando as specs já passaram por `dominio-verificar` e chegou a hora de fechar. Roda a suíte completa de cada repositório afetado, reescreve ou confere as páginas do catálogo no branch `dominio/<slug>` do central, prepara as perguntas de arquitetura e pede a aprovação dos merges, sem fazer merge. Roda em contexto isolado (subagente ou sessão nova) ou, quando o humano pede explicitamente, no mesmo contexto da conversa, sem agente isolado. NÃO use por spec no meio do ciclo (isso é `dominio-verificar`), nem para mudança feita por `dominio-alterar`.
---

# dominio-homologar

Fim do ciclo. Três coisas: a suíte inteira de cada repo, o catálogo em dia, e as perguntas que só o humano responde.

## Modo de execução

- **Isolado (padrão).** Subagente ou sessão nova, limpa. É o que o `dominio-orquestrar` despacha.
- **Mesmo contexto (só se o humano pedir explicitamente).** Quem já está na conversa homologa direto, sem despachar agente, para economizar tokens. Use só com pedido explícito ("homologue aqui", "sem agente isolado", "no mesmo contexto"); não escolha este modo por conta.

Nos dois modos nada muda no que se faz: suíte completa antes de abrir o código (Passo 1), catálogo (Passo 2), perguntas de arquitetura que você **não** responde (Passo 3) e o pedido de merge sem fazer merge (Passo 4). No mesmo contexto, as perguntas de arquitetura têm de sair da leitura do código e da spec, não da memória da conversa. A independência do veredito continua sendo do `dominio-verificar`, que não muda.

## Insumos

Precisa receber (no modo isolado) ou ter à mão (no mesmo contexto):

- **as specs do ciclo e seus vereditos** — `<central>/specs/<slug>.md` e `<slug>-veredito.md`;
- **o projeto central**;
- **o ref base de cada repo, por spec** — o do ciclo, não o da última volta de correção.

Faltou um? **Pare e diga qual** (no mesmo contexto, pergunte ao humano). Spec em quarentena (não fechou) não entra. Pasta da spec que não existe nesta máquina (máquina nova, por exemplo): clone o `remoto` do `index.md` em `<pai do central>/<repo>`, como na seção “Máquina sem pastas locais” do `CLAUDE.md` do central, e traga o branch com `git -C <pasta> fetch origin dominio/<slug>`; se o branch não existe no remoto, pare e diga.

## Passo 1 — A suíte completa de cada repo

Em cada repo afetado, no branch `dominio/<slug>`, rode **tudo** o que `como-trabalhar.md` (ou as instruções do repo) lista: unitário, integração, lint, build. Uma vez, aqui, **antes de abrir o código**. O que só ela pega é quebra fora da demanda — teste antigo reprovando o comportamento novo, migration que colide, config compartilhada.

Suíte ou comando que altera ou apaga dados (integração contra banco, fila ou serviço, migration, seed) só roda depois de confirmar que o ambiente é isolado (local, container, banco de teste). Sem como confirmar, não rode aquela suíte e reporte `não rodou — ambiente não confirmado como isolado`.

Reporte número real por repo e suíte: executa, passa, falha.

## Passo 2 — O catálogo

Com a suíte verde num repo, no branch `dominio/<slug>` do central:

1. Reescreva só as seções afetadas das páginas daquele repo (`oferece.md` para rota/evento/tabela nova, `depende.md` nos dois repos da aresta — inclusive contrato espelhado —, `mapa.md`, `como-trabalhar.md`), no formato da seção “Formato das páginas” do `CLAUDE.md` do central — inclusive a regra de segredos: só nomes de variável, nunca valores. Se o critério `[central]` já está satisfeito, só confira.
2. No `index.md`, `commit` = `git -C <pasta> rev-parse --short dominio/<slug>` e `atualizado` = hoje.
3. Nunca escreva caminho local nas páginas versionadas.
4. Comite as páginas no branch do central.

Repo com suíte vermelha: não atualize as páginas dele; o problema vai para o reporte.

## Passo 3 — Perguntas de arquitetura

Agora pode ler o código. Prepare as perguntas com **uma observação concreta cada** — um ponto do código, uma frase. **Você não responde nenhuma.**

```markdown
- Isto segura se o volume triplicar?
  [observação concreta]
- Algum acoplamento novo entre repos preocupa? (contrato espelhado, chamada síncrona nova, banco compartilhado)
  [observação concreta]
- A ordem de entrega e a compatibilidade da spec valem no deploy real?
  [observação concreta, ou "sem divergência aparente"]
- A implementação diverge da spec em algum ponto não sinalizado?
  [aponte, ou "sem divergência aparente"]
- Há dívida criada conscientemente? Foi registrada?
  [observação concreta]
- Você assinaria embaixo disto como se tivesse escrito à mão?
  (só o humano responde)
```

Observação concreta é "`AnuncioController` busca as 5571 cidades a cada requisição, sem cache", não "a performance pode ser um problema".

## Passo 4 — Reporte e pedido de merge

```markdown
## O que mudou
- `<repo>` — `dominio/<slug>` — <uma linha>
- central — páginas reescritas: <repo/página, …>

## O que está vermelho
| repo | suíte | executa | passa | falha |
|---|---|---|---|---|

## O que precisa da sua decisão
[as perguntas de arquitetura, mais o que a suíte expôs]

## Merges pedidos
Na ordem de entrega: `<repo>`: `dominio/<slug>` → `<principal>`; …; central: `dominio/<slug>` → `main`.
Aprova?
```

**Não faça merge, nem push no principal, nem PR.** O merge acontece depois, só com o sim explícito do humano, na ordem de entrega e sem force-push — ou como PR, se ele pedir (um por repo, citando os outros). Falha fora das demandas é o achado mais valioso desta fase: leve com a saída real e as três saídas — corrigir, emendar a spec, declarar fora de escopo.
