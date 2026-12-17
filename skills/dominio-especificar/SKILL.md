---
name: dominio-especificar
description: Use quando o humano, no projeto central de domínios, traz uma demanda de negócio que pede contrato antes de código — "dominio-especificar", "especifica no domínio X…", "quero spec e gate para…", mudança que cruza repositórios, contrato ou dados. Lê o catálogo para achar os repositórios afetados e escreve uma spec enxuta com critérios falsificáveis por repo em `<central>/specs/<slug>.md`, no branch `dominio/<slug>` do central; PARA no gate humano e não toca nenhum repo alvo. NÃO use para mudança pequena com plano inline (isso é `dominio-alterar`), nem para implementar a spec (isso é `dominio-orquestrar`).
---

# dominio-especificar

Transforma a demanda num **plano específico**: o que precisa ser verdade no fim, em que repositórios, e em que ordem. Um arquivo, `<central>/specs/<slug>.md`.

Você não escreve código nem teste, e não toca nenhum repositório alvo. Terminada a spec, **você para**: quem aprova é o humano, e quem conduz depois é o `dominio-orquestrar`, em outra sessão.

## Insumos

- **pedido**: a demanda, em linguagem de negócio.
- **projeto central**: o cwd, se for um central (`dominios/` + `servidor.py`); senão o caminho dado; senão uma URL ou `dono/repo` do GitHub dada no pedido, clonada numa pasta nova; senão **pergunte**. Não procure pelo disco.
- **domínio**: slug kebab-case, um ou mais. Tem de vir **explícito**. Se não vier, **pergunte antes de ler o catálogo**, listando `<central>/dominios/*/`. **Nunca** deduza o domínio do pedido, do código ou do nome de um repo.

A spec é lida por sessões limpas que não viram esta conversa. O que não estiver escrito nela não chega do outro lado.

## Regras duras

1. **Nenhum repo alvo muda até o gate.** No começo e no fim, rode `git -C <pasta> status --porcelain` e `git -C <pasta> branch --list` em cada repo afetado; a saída tem de ser idêntica. Código dos alvos é só leitura.
2. Escreva **só** `<central>/specs/<slug>.md`, no branch `dominio/<slug>` do central (criado do `main` atualizado; árvore suja ou branch existente: pare e pergunte). Comite a spec nesse branch. Sem push do central nesta fase.
3. Faltou insumo que não é derivável? **Não invente**: escreva até onde dá e declare em "Perguntas em aberto".

## Procedimento

1. **Domínio e repos.** Leia `dominios/<dominio>/dominio.md` e, dos repos do domínio, `index.md`, `oferece.md`, `depende.md`. Siga os `[[...]]` de `depende.md` nos dois sentidos (inclusive `espelha …`) para achar quem consome o que muda — mesmo em outro domínio.
2. **Pasta e identidade de cada repo afetado.** Resolva a pasta pela linha `<repo> = "<pasta>"` do `<central>/locais.toml` (sem linha: pastas vizinhas do central com `origin` = `remoto`; senão clone o `remoto` em `<pai do central>/<repo>` e grave a linha — o clone não muda o repositório; clone que falha vai para "Perguntas em aberto"). Confira `git -C <pasta> remote get-url origin` contra o `remoto` do `index.md`; se divergir, registre em "Perguntas em aberto" — esse repo não pode ser implementado assim.
3. **Precisão.** Se as páginas não bastam para nomear arquivos, leia o código do alvo, só leitura. `como-trabalhar.md` dá comandos de teste e convenções.
4. **Marginais.** Percorra por repo o checklist do `dominio-alterar` — testes; contrato espelhado no consumidor; migrations e dados existentes; configuração e ambiente; segurança e autorização; documentação do repo; observabilidade; páginas do catálogo — cada item com o arquivo ou `não se aplica — <motivo>`. Marginal que precisa ser verdade no fim vira critério.
5. **Ordem de entrega e compatibilidade** entre os repos (dono do contrato antes do consumidor; o consumidor velho quebra com o dono novo?).
6. **Critérios**, nas regras abaixo. Escreva a spec, confira "Antes de fechar", comite, e **pare no gate**.

## Critérios

- **Falsificável**: uma frase que pode ser provada falsa por observação. "O cadastro é seguro" não é critério.
- **Uma observação por critério**, e nenhum depende do veredito de outro.
- **Marcado pelo lugar onde se observa**: `[<repo>]`; `[<produtor> → <consumidor>]` para contrato entre repos (o consumidor aceita o que o produtor manda); `[central]` para páginas do catálogo.
- **Teto de 15.** Não cabe? A demanda é grande demais: divida em duas specs e especifique a primeira, dizendo por quê.
- Nenhum critério pode ser pré-requisito de uma spec anterior a esta.

**O que sobe para o humano:** só o que não é derivável do catálogo, do código ou da spec — preferência, prioridade, risco aceitável, regra de negócio não escrita. O derivável (onde ficam os testes, que biblioteca, que comando) você decide e registra. Pergunta em aberto bloqueia esta spec e as que dependem dela.

## Formato

```markdown
# <slug>

## Intenção
[uma frase: o que muda para o negócio]

## Domínio
<slug>[, <slug>]

## Depende de
[slugs de specs que fecham antes desta, ou "nenhuma"]

## Repositórios
- `<repo>` — <pasta do locais.toml> — origin = remoto: sim | NÃO (<os dois valores>) — push de `dominio/<slug>`: sim | só local — <papel: dono do contrato, consumidor…>

## Ordem de entrega
<repo A> → <repo B> — <por quê>

## Compatibilidade
[o consumidor velho funciona com o dono novo? versão/flag/campo opcional, ou "sem quebra — <motivo>"]

## Critérios
- [ ] **C1** `[<repo>]` — ...
- [ ] **C2** `[<produtor> → <consumidor>]` — ...

## Marginais
### <repo>
- testes — <arquivo> — <o quê> | não se aplica — <motivo>
- contrato espelhado — …
- migrations e dados — …
- configuração e ambiente — …
- segurança e autorização — …
- documentação do repo — …
- observabilidade — …
- páginas do catálogo — <páginas> — <seções>

## Contrato técnico
[só o que restringe e não é óbvio; senão "nada além do padrão de cada repositório"]

## Fora de escopo
[o que alguém esperaria e não vem, com o motivo em meia linha]

## Plano
1. `<repo>` — <arquivos> — fecha C1, C3
[na ordem de entrega; testes da demanda em cada repo, de `como-trabalhar.md`]

## Perguntas em aberto
[só o não derivável, cada uma nomeando o insumo que falta; vazio é o caso comum]
```

Nada além disso. Passou de duas telas, está explicando em vez de decidir — corte a justificativa, nunca o insumo.

## Antes de fechar

- [ ] Domínio explícito, dado pelo humano.
- [ ] Todo repo afetado tem pasta, `origin` conferido e push declarado (sim | só local) — a aprovação no gate cobre esse push.
- [ ] Todo critério é falsificável, tem uma observação só e está marcado por repo ou contrato.
- [ ] São 15 ou menos.
- [ ] Todo repo tem os oito itens de marginais.
- [ ] "Fora de escopo" diz não a pelo menos uma coisa.
- [ ] `status --porcelain` e `branch --list` de cada alvo iguais aos do começo.

## Entrega

Diga em poucas linhas: o caminho da spec, o branch e o commit no central, os repos e a ordem de entrega, as perguntas em aberto. Termine pedindo a aprovação no gate. **Não invoque `dominio-orquestrar`** — ele roda em sessão nova, depois do gate.
