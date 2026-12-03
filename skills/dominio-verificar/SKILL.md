---
name: dominio-verificar
description: Use quando `dominio-codificar` terminou uma spec de domínio e o próximo passo é um veredito independente contra ela — por repo e por critério, rodando só os testes que a demanda toca e conferindo o contrato entre produtor e consumidor. Grava o veredito em `<central>/specs/<slug>-veredito.md`. Normalmente despachada pelo `dominio-orquestrar` em contexto isolado. NÃO roda a suíte completa, NÃO atualiza o catálogo e NÃO faz perguntas de arquitetura (isso é `dominio-homologar`); NÃO use para mudança feita por `dominio-alterar`, que não tem spec.
---

# dominio-verificar

Prove que a demanda faz o que a spec pediu, em cada repo. Só a demanda.

## Insumos

Você roda em sessão limpa: não escreveu o código, e é bom que seja assim. Precisa receber:

- **o caminho da spec** — `<central>/specs/<slug>.md`;
- **o projeto central**;
- **o ref base de cada repo** — contra o que medir: `git -C <pasta> merge-base <principal> dominio/<slug>` (ou o branch da spec de que esta depende).

Faltou um? **Pare e diga qual.** Não estime o base por data nem por histórico. As pastas dos repos vêm da seção `Repositórios` da spec.

## O que você NÃO faz

- Não roda a suíte completa nem atualiza páginas do catálogo — é do `dominio-homologar`.
- Não pergunta sobre escala, acoplamento ou dívida — é do `dominio-homologar`.
- Não corrige código. Não emite o parecer: ele vem da leitura limpa.

## Passo 1 — Rode o que a demanda toca

Em cada repo, no branch `dominio/<slug>`: os testes que citam os critérios da spec, mais os que compartilham código com eles (comandos de `como-trabalhar.md`). **Antes de abrir o código.** Reporte a saída real — passou, falhou, não rodou. Comando que altera ou apaga dado só depois de confirmar que o ambiente é isolado.

## Passo 2 — Leitura limpa

1. Grave o diff de cada repo num arquivo, numa pasta temporária fora dos repos e do central: `git -C <pasta> diff <base>..dominio/<slug> > <tmp>/<repo>.diff` (só o diff, sem mensagens de commit). Diff colado no pedido chega cortado; em arquivo, não.
2. Abra um subagente de contexto limpo com este pedido — **molde fixo, sem uma linha de prosa sua**:

```
Leia <central>/specs/<slug>.md e os diffs <tmp>/<repo>.diff (um por repo da spec), com Read.
Para cada critério, uma linha "- **<ID>** — atendido|não atendido|não verificável", e o porquê depois.
Para cada par produtor → consumidor da spec (critérios [<produtor> → <consumidor>] e marginais "contrato espelhado"), uma linha "- **<produtor> → <consumidor>** — compatível|incompatível|não verificável", e o porquê depois.
Não sugira correção. Não leia mais nada.
Saída em <central>/specs/<slug>-veredito.md.
```

Regras:

1. **O veredito vai para arquivo, e você não o resume.** Diga "veredito em `specs/<slug>-veredito.md`" e mais nada sobre o conteúdo.
2. **O pedido é o molde, literal.** "Confira se a correção está certa" já afirma que existe correção.
3. **Comite o veredito** no branch `dominio/<slug>` do central. Veredito novo substitui o anterior: o que julgou código que não existe mais não atesta nada.

## Passo 3 — Reporte

```markdown
## O que mudou
- `<repo>` — <uma linha>

## O que está vermelho
| repo | critério | saída real |
|---|---|---|

## O que precisa da sua decisão
[vazio, se nada precisar]
```

Mais a linha do veredito. **O estado da demanda você pode declarar** — atendida ou não; o conteúdo do parecer, não.

A rota não é sua: quem lê o veredito e decide o próximo passo é o `dominio-orquestrar`.
