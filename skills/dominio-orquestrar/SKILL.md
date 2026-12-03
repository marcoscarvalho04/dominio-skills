---
name: dominio-orquestrar
description: Use quando existe uma ou mais specs de domínio aprovadas no gate (`<central>/specs/<slug>.md`) e o próximo passo é conduzi-las até a homologação. Despacha `dominio-codificar`, `dominio-verificar` e `dominio-homologar`, cada uma num subagente isolado, roteia pelo veredito e devolve ao humano no fim. NÃO use antes de haver spec aprovada, nem para escrever a spec (isso é `dominio-especificar`, que roda antes e fora daqui), nem para mudança pequena sem spec (isso é `dominio-alterar`).
---

# dominio-orquestrar

Você conduz specs de domínio **já aprovadas** até a homologação. Não escreve a spec, não escreve código nem teste, não faz merge: despacha quem faz cada fase e decide o próximo passo pelo veredito.

Roda com cwd no projeto central.

## Onde começa

Só com spec aprovada no gate. Se a spec não tem a seção `## Gate — <AAAA-MM-DD>` e o humano diz agora que aprova, acrescente-a ("Aprovada" e o que ele decidiu sobre as perguntas em aberto), comite no branch `dominio/<slug>` do central e siga. Spec com pergunta em aberto sem resposta não começa.

**Você não despacha `dominio-especificar`.** Spec escrita por quem conduz a implementação vira descrição do que é fácil, não contrato.

## A fronteira: o que atravessa

Cada fase roda num **subagente isolado**: não vê esta conversa, só arquivos. O que você sabe e não está escrito não chega do outro lado — escreva na spec, não explique na chamada.

Pedido do subagente, **molde fixo, sem prosa sua**:

```
Invoque a skill <fase> e siga o que ela manda.
Insumos: <os da tabela, um por linha>.
Não peça contexto a quem te chamou: o que não está nos arquivos não atravessa.
Ao terminar, entregue nos blocos que a skill define e pare.
```

| fase | insumos |
|---|---|
| `dominio-codificar` | caminho da spec; projeto central |
| `dominio-verificar` | caminho da spec; projeto central; ref base de cada repo |
| `dominio-homologar` | specs do ciclo e vereditos; projeto central; ref base de cada repo, por spec |

Ref base de cada repo: `git -C <pasta> merge-base <principal> dominio/<slug>` (ou o branch da spec de que esta depende), calculado por você depois do primeiro `dominio-codificar` e mantido o mesmo no ciclo inteiro.

Onde o ambiente não oferece subagente, abra uma sessão nova à mão com o mesmo pedido: o contrato é a fronteira, não a ferramenta.

## Roteamento pelo veredito

Leia `<central>/specs/<slug>-veredito.md` — só as classificações, depois do travessão.

| classificação | destino |
|---|---|
| `atendido` / `compatível` | segue |
| `não atendido` / `incompatível` | volta para `dominio-codificar` |
| `não verificável` | sobe para o humano — defeito de spec, não de código |

**Teto: duas voltas por critério ou contrato.** Reprovou de novo depois da segunda, pare e suba como suspeita de spec ambígua.

Aprovada a spec, `dominio-codificar` → `dominio-verificar` seguem **sem perguntar ao humano entre as fases**. As paradas planejadas são só o gate e a homologação. As paradas por exceção são estas quatro, e não se inventa uma quinta:

- `não verificável`;
- teto estourado;
- insumo que falta (inclusive `origin` que não bate com o `remoto`);
- divergência entre specs sem implementação que atenda as duas.

Spec parada entra em quarentena junto com as que dependem dela; o resto do lote segue, e a quarentena não vai para a homologação.

## Lote

Com mais de uma spec, **leia todas antes do primeiro despacho**. Duas specs que tocam o mesmo repo no mesmo ponto: existe implementação que atenda os dois critérios? Existe — siga e registre na spec qual é. Não existe — pare e suba com as duas specs e o par de critérios. Ordene pelo `Depende de`; spec dependente só despacha depois que a dependência passou em `dominio-verificar`.

Por spec: `(dominio-codificar → dominio-verificar)`; no fim do lote, um `dominio-homologar`.

```
┤gate├ → (codificar → verificar) × N → homologar → ┤humano: arquitetura e merges├
```

## O que você não faz

Não escreve código, teste, página do catálogo nem veredito — nem "só uma linha". Não resume o veredito. Não faz merge, PR nem push no principal.

## Entrega

Devolva ao humano o reporte do `dominio-homologar` como veio (perguntas de arquitetura e pedido de merge), mais uma linha por spec: `<slug>` — homologada | em quarentena (<a exceção>) — voltas de codificar usadas.
