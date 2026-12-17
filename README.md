# dominio-skills

Ferramenta para manter um **catálogo de repositórios agrupados por domínio de negócio**: cada repositório é descrito em cinco páginas markdown (o que faz, o que oferece, do que depende, onde fica cada coisa, como trabalhar nele), lidas por pessoas num servidor HTML e pela IA nas skills do Claude Code.

Este repositório é um **projeto central sem dados**. As skills reconhecem o central por ter `dominios/` e `servidor.py`; `dominios/` começa vazia, e quem clona começa o próprio catálogo nela.

```
dominios/<dominio>/dominio.md          o que o domínio é (opcional)
dominios/<dominio>/<repo>/*.md         as cinco páginas de cada repositório
locais.toml                            <repo> = "<pasta local>" desta máquina (não versionado)
specs/<slug>.md                        spec de domínio e, ao lado, <slug>-veredito.md
skills/                                fonte das skills
instalar.py                            copia as skills para ~/.claude/skills/
servidor.py                            HTML só leitura em 127.0.0.1
```

Python 3, só biblioteca padrão. Testes: `python -m unittest discover -s testes`. Formato das páginas e regras de trabalho: `CLAUDE.md`. Especificação: `docs/specs/d1-projeto-central.md` e `docs/specs/d2-cadeia-especificar.md`.

## Instalar

```
python instalar.py
```

Copia `skills/*` para `~/.claude/skills/` (`--destino` para outra pasta). Rode de novo depois de mudar algo em `skills/`. Se já houver uma skill de mesmo nome que não foi instalada por este instalador, ele para e diz qual é, sem copiar nenhuma.

## Máquina nova (sessão em nuvem)

As skills não dependem de ter tudo clonado: sem `locais.toml`, o central pode vir de uma URL do GitHub e cada repo é clonado do `remoto` do seu `index.md` (a `dominio-perguntar` clona numa pasta temporária e não grava nada). Depois de clonar o central numa máquina nova, rode `python instalar.py` de novo. Regras completas em `CLAUDE.md`, seções “Máquina sem pastas locais” e “Travas comuns”.

## Navegar no catálogo

```
python servidor.py
```

Abra http://127.0.0.1:8765/. Opções: `--porta`, `--raiz` (pasta `dominios/`), `--locais` (arquivo `locais.toml`). Mostra os domínios e repositórios, as páginas de cada repo com os links `[[repo]]` resolvidos, as dependências entre repos e uma busca. Enquanto o catálogo estiver vazio, não há o que listar.

## Fluxo: descrever → perguntar → alterar

1. **Descrever** (`dominio-descrever`): peça para descrever um repositório dizendo qual é, o domínio (slug kebab-case, ex.: `pagamentos`) e, se o Claude Code não estiver aberto aqui, o caminho deste central. O que faltar ela pergunta antes de ler o repositório — o domínio nunca é deduzido. Grava `dominios/<dominio>/<repo>/` (domínio novo ganha a pasta e um `dominio.md` para você completar) e a linha do repo no `locais.toml`. O repositório descrito não é tocado, e nada é comitado: você revisa e comita as páginas.
2. **Perguntar** (`dominio-perguntar`): com o Claude Code aberto aqui, faça a pergunta — "quais repos usam PostgreSQL?", "quem consome `/api/v1/pedidos`?", "o que é afetado se eu mudar o enum `StatusPedido`?" —, opcionalmente restrita a um domínio. A resposta vem das páginas, citando `[[<repo>/<pagina>]]`; se elas não bastam, do código do repo (pasta do `locais.toml`), e ela diz que veio do código. Só leitura: não grava nada em lugar nenhum.
3. **Alterar** (`dominio-alterar`): com o Claude Code aberto aqui, descreva a mudança de negócio. Ela propõe o plano — repositórios e arquivos principais, alterações marginais (testes, contratos espelhados, migrations, config, segurança, docs, catálogo), ordem de entrega entre repos e compatibilidade — e **espera sua confirmação** antes de tocar qualquer repositório. Depois altera, testa, atualiza as páginas e comita em cada repo afetado e no central.

## Dois caminhos para mudar

- **Curto — `dominio-alterar`**: mudança pequena, plano inline, uma confirmação e pronto. É o passo 3 acima.
- **Com spec — `dominio-especificar` → `dominio-orquestrar`**: demanda que pede contrato antes de código (vários repos, contrato entre eles, dados, risco). É a cadeia do echo-skills adaptada ao catálogo:
  1. `dominio-especificar` lê o catálogo, pergunta o domínio se faltar e escreve `specs/<slug>.md` no branch `dominio/<slug>` do central: repos com pasta e `origin` conferido, ordem de entrega, compatibilidade, critérios falsificáveis por repo ou por contrato, marginais. **Para no gate**, sem tocar nenhum repo.
  2. Você aprova (ou emenda) a spec.
  3. `dominio-orquestrar` despacha, cada uma num subagente isolado: `dominio-codificar` (implementa repo a repo no branch `dominio/<slug>`, com push do branch), `dominio-verificar` (veredito independente por critério e por contrato produtor → consumidor, em `specs/<slug>-veredito.md`) e, no fim, `dominio-homologar` (suíte completa de cada repo, páginas do catálogo, perguntas de arquitetura).
  4. Você responde as perguntas e aprova os merges; ninguém faz merge sem esse sim.

## Branches

- A `dominio-alterar` e a cadeia `dominio-especificar` → `dominio-orquestrar` trabalham num branch `dominio/<slug>` de mesmo nome em cada repo afetado e no central, criado do principal atualizado; nunca comita no principal (se o repo tiver convenção própria de branch, ela vale). No fim faz push do branch onde há remoto, sem force-push, e só abre PR se você pedir.
- Mudanças neste repositório (skills, servidor, instalador, spec) também vão num branch próprio criado de `main`, com merge só depois de aprovadas.
