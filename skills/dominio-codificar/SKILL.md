---
name: dominio-codificar
description: Use quando existe uma spec de domínio aprovada no gate (`<central>/specs/<slug>.md`, escrita por `dominio-especificar`) e o próximo passo é implementá-la. Implementa repo a repo, na ordem de entrega, no branch `dominio/<slug>` de cada repositório afetado, com os testes da demanda; comita e faz push do branch (PR só a pedido). Normalmente despachada pelo `dominio-orquestrar` em contexto isolado. Entrega e para: não invoca `dominio-verificar`. NÃO use sem spec aprovada, nem para mudança pequena sem spec (isso é `dominio-alterar`).
---

# dominio-codificar

Implemente **tudo** que a spec pede, em cada repo afetado, e nada além. Escreva os testes **daquela demanda**.

## Insumos

Você roda em sessão limpa: não viu a spec ser escrita nem a conversa. Precisa receber:

- **o caminho da spec aprovada** — `<central>/specs/<slug>.md`;
- **o projeto central**.

A spec é o contrato inteiro: repos, pastas, ordem de entrega, critérios, marginais. Se ela não basta, **pare e diga qual insumo falta** — não preencha a lacuna por conta.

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
4. Rode **só os testes desta demanda**, com os comandos de `como-trabalhar.md` (ou os que as instruções do repo mandam). A suíte completa é do `dominio-homologar`. Tocou código compartilhado e desconfia de quebra fora da demanda? Diga na entrega, não rode tudo.
5. Comite no branch (`git -C <pasta> add <arquivos>` e `git -C <pasta> commit`), na convenção de mensagem do repo, citando o slug.
6. Com `origin`, `git -C <pasta> push -u origin dominio/<slug>`; sem remoto, diga que ficou só local.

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
