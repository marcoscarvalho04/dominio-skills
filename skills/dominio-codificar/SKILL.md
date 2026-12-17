---
name: dominio-codificar
description: Use quando existe uma spec de domínio aprovada no gate (`<central>/specs/<slug>.md`, escrita por `dominio-especificar`) e o próximo passo é implementá-la. Implementa repo a repo, na ordem de entrega, no branch `dominio/<slug>` de cada repositório afetado, com os testes da demanda; comita e faz push do branch (PR só a pedido). Roda em contexto isolado (subagente ou sessão nova) ou, quando o humano pede explicitamente, no mesmo contexto da conversa, sem agente isolado. Entrega e para: não invoca `dominio-verificar`. NÃO use sem spec aprovada, nem para mudança pequena sem spec (isso é `dominio-alterar`).
---

# dominio-codificar

Implemente **tudo** que a spec pede, em cada repo afetado, e nada além. Escreva os testes **daquela demanda**.

## Modo de execução

- **Isolado (padrão).** Subagente ou sessão nova, limpa: não viu a spec ser escrita nem a conversa. É o que o `dominio-orquestrar` despacha.
- **Mesmo contexto (só se o humano pedir explicitamente).** Quem já está na conversa implementa direto, sem despachar agente: gasta menos tokens, porque não repete a leitura do catálogo nem do repo. Use só com pedido explícito ("codifique aqui", "sem agente isolado", "no mesmo contexto"); não escolha este modo por conta, e não o deduza de o contexto já ter a spec.

Nos dois modos o contrato é o mesmo: **a spec e os arquivos mandam, não a conversa.** No mesmo contexto, se você sabe algo que a spec não diz (decisão tomada no chat, preferência do humano), não implemente em cima disso: peça ao humano para registrar na spec (seção `Gate` ou o critério), comite, e só então siga. Regras duras, procedimento e entrega valem sem mudança. Uma diferença: a entrega vai para o humano na própria conversa, não para quem despachou.

## Insumos

Precisa receber (no modo isolado) ou ter à mão (no mesmo contexto):

- **o caminho da spec aprovada** — `<central>/specs/<slug>.md`;
- **o projeto central**.

Insumo faltando: no mesmo contexto, pergunte ao humano; no isolado, pare e diga qual falta. A spec é o contrato inteiro: repos, pastas, ordem de entrega, critérios, marginais. Pasta da spec que não existe nesta máquina (máquina nova, por exemplo): clone o `remoto` do `index.md` em `<pai do central>/<repo>`, como na seção “Máquina sem pastas locais” do `CLAUDE.md` do central; o branch da spec, se já existe no remoto (volta de correção), vem com `git -C <pasta> fetch origin dominio/<slug>`. Se a spec não basta, **pare e diga qual insumo falta** — não preencha a lacuna por conta.

## Regras duras

1. **Um branch por demanda, de mesmo nome em todo repo:** `dominio/<slug>`. Crie do principal atualizado (`git -C <pasta> fetch origin` e `git -C <pasta> switch -c dominio/<slug> origin/<principal>`; sem remoto, do principal local). Se a spec depende de outra ainda não mergeada, crie a partir do `dominio/<slug-da-dependência>` daquele repo. Se o branch já existe (volta de correção), só `switch` para ele. Árvore suja: pare e pergunte.
2. **Commits só no branch.** Nunca comite nem faça push no principal, nunca `push --force`, nunca merge. PR só se o humano pedir.
3. **Identidade antes da primeira edição:** `git -C <pasta> remote get-url origin` igual ao `remoto` do `index.md` do repo. Se não bater, pare naquele repo e diga os dois valores.
4. **As instruções do repo prevalecem.** Antes da primeira edição em cada repo, leia o `CLAUDE.md` e o `AGENTS.md` dele (raiz e pasta que vai editar) e o `como-trabalhar.md` dele no catálogo. Convenção de branch, commit, estilo ou teste do repo vale sobre esta skill (diga o nome de branch usado na entrega).
5. **Não toque as páginas do catálogo.** Elas são reescritas pelo `dominio-homologar`, depois da suíte completa, para que o `commit` do `index.md` seja o HEAD final.

## Procedimento

Para cada repo, **na ordem de entrega da spec**:

1. Branch e identidade (regras 1 e 3); leia as instruções do repo (regra 4).
2. Implemente os critérios marcados com esse repo, os de contrato em que ele é produtor ou consumidor, e as marginais dele (menos "páginas do catálogo"), na ordem do plano.
3. Cada critério do repo ganha teste que o cita (`C1`, `C2`, …). Nenhum critério sem teste.
4. Rode **só os testes desta demanda**, com os comandos de `como-trabalhar.md` (ou os que as instruções do repo mandam). Teste que altera ou apaga dados só em ambiente confirmado como isolado; sem como confirmar, não rode e reporte `não rodou — ambiente não confirmado como isolado` em "O que está vermelho". A suíte completa é do `dominio-homologar`. Tocou código compartilhado e desconfia de quebra fora da demanda? Diga na entrega, não rode tudo.
5. Comite no branch (`git -C <pasta> add <arquivos>` e `git -C <pasta> commit`), na convenção de mensagem do repo, citando o slug.
6. Se a spec marca `push de dominio/<slug>: sim` para o repo, `git -C <pasta> push -u origin dominio/<slug>` — a aprovação no gate cobre esse push, e ele é o que deixa o branch visível para `dominio-verificar` e `dominio-homologar` numa máquina nova. Marcado `só local` ou sem remoto: diga que ficou só local.

Padrão de código: o do repo. Nunca deixe o código pior do que estava; nome que declara intenção; comentário só para o porquê. **Escopo estrito**: o que a spec não pediu vira uma linha na entrega, não código. Critério que se mostra impossível ou errado: pare e diga.

## Entrega

Três blocos, e nada além:

```markdown
## O que mudou
- `<repo>` — `dominio/<slug>` — <commits curtos> — <arquivos> — push: <branch remoto | só local>

## O que está vermelho
[vazio, se os testes da demanda passam em todos os repos]

## O que precisa da sua decisão
[vazio, se nada precisar]
```

Entregue e pare. **Não invoque `dominio-verificar`** — quem a chama, em outra sessão, é o `dominio-orquestrar`.
