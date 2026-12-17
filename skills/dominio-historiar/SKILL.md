---
name: dominio-historiar
description: Use quando existe uma spec de domínio (`<central>/specs/<slug>.md`, escrita por `dominio-especificar`) e o humano quer a história para o Jira em linguagem de negócio — "dominio-historiar", "escreve a história dessa spec", "traduz a spec para o Jira". Lê a spec (e o veredito, se houver) e escreve um rascunho menos técnico em `<central>/specs/<slug>-historia.md`: contexto, história, o que muda para as pessoas, critérios de aceite observáveis, sistemas impactados, riscos. PARA no rascunho: não cria issue no Jira e não toca nenhum repo alvo. NÃO use para escrever ou alterar a spec (isso é `dominio-especificar`), nem para criar a issue (decisão do humano, depois de ler o rascunho).
---

# dominio-historiar

Traduz a spec numa **história de Jira**: quem lê não é quem vai codar, é quem decide, prioriza e acompanha. Um arquivo, `<central>/specs/<slug>-historia.md`.

Você não escreve código, não altera a spec e **não cria issue**. Terminado o rascunho, **você para**: o humano lê, ajusta e decide se e quando vai para o Jira.

## Insumos

- **spec**: `<central>/specs/<slug>.md`. Faltou o slug? **Pergunte**, listando `<central>/specs/*.md` (sem `-veredito` e sem `-historia`).
- **projeto central**: o cwd, se tiver `dominios/` e `servidor.py`; senão o caminho dado; senão **pergunte**. Não procure pelo disco.
- **veredito** (opcional): `<central>/specs/<slug>-veredito.md`. Se existe, a história diz o que já foi comprovado e o que falta; se não, trata tudo como a fazer.

A spec é a **única fonte**. O que não está nela não entra na história: não invente motivo, prazo, dono nem impacto.

## Regras duras

1. Escreva **só** `<central>/specs/<slug>-historia.md`. Nenhum repo alvo muda; a spec não muda.
2. **Nada de Jira.** Nenhuma chamada de criação ou edição de issue, comentário ou transição, mesmo com o conector ligado. Ler o Jira só se o humano pedir.
3. **Sem jargão que o leitor não precisa:** nada de caminho de arquivo, comando, nome de classe, hash de commit, ID de critério (`C7`) em lugar nenhum da história. Termo técnico inevitável (nome de serviço, de alerta) vem uma vez, com meia frase de explicação.
4. **Nomes de sistema ficam como são** (nome do repo/serviço): o Jira precisa deles para achar os times e os componentes.
5. **Fiel à spec:** critério que não se traduz sem perder o sentido fica com o texto técnico, marcado `(técnico)`, em vez de ser reescrito errado.
6. **Sem seção de perguntas em aberto.** Pergunta em aberto da spec não entra na história; vai na resposta ao humano, que decide se vira outra história.
7. Frases curtas, bullets curtos. Uma ideia por linha.
8. Comite o arquivo no branch `dominio/<slug>` do central (o da spec), só ele (`git status --porcelain` deve ficar limpo). Nunca no principal nem no branch que por acaso estiver em uso: se `dominio/<slug>` não existe ou a árvore está suja, pare e pergunte. Sem push: o central pode não ter remoto.

## Procedimento

1. Leia a spec inteira e o veredito, se houver. Anote: intenção, repositórios, critérios, compatibilidade/risco, fora de escopo, perguntas em aberto (estas só para a resposta).
2. Para cada critério, responda: **o que alguém observaria** se estivesse verdadeiro? Essa é a frase do critério de aceite. Critérios de mesmo efeito para vários repos viram **um** critério de aceite que lista os sistemas.
3. Separe o que é **verificável já** do que só vale **depois do deploy** (marque como etapa de validação, com quem faz).
4. Escreva a história no formato abaixo. Confira "Antes de fechar", comite e **pare**.

## Formato

```markdown
# <título curto, em linguagem de negócio>

## Por quê
[2–3 linhas: o problema para o negócio ou para a segurança, sem jargão]

## História
Como <quem se beneficia>, quero <o que muda>, para <o benefício>.

## O que muda
- <efeito para as pessoas ou para a operação>

## O que não muda
- <o que o leitor poderia temer que mude: telas, contratos, dados>

## Critérios de aceite
- [ ] <frase observável>
- [ ] <frase observável> (técnico)

## Sistemas impactados
- `<repo>` — <o que acontece nele, em uma linha>

## Validação depois do deploy
- <o que conferir, em que ambiente, quem>

## Riscos e cuidados
- <risco em linguagem simples e como está contido>

## Fora do escopo
- <o que alguém esperaria e não vem>
```

A história **não cita a spec, o veredito nem o repositório do catálogo**: o time que lê não os conhece. Nada de seção de rastreio.

`Validação depois do deploy` e `Riscos e cuidados` saem se a spec não tem nada a dizer ali; as outras seções ficam (vazias escrevem "nenhum").

## Antes de fechar

- [ ] Nenhum arquivo, comando, classe, hash, ID de critério nem caminho de spec na história.
- [ ] Todo critério da spec está coberto por algum critério de aceite (confira por fora, numa lista sua; ela não vai para o arquivo).
- [ ] Nada na história que a spec não diga.
- [ ] Nenhuma pergunta em aberto dentro da história; todas listadas na resposta.
- [ ] Nenhuma ferramenta de escrita do Jira foi chamada.
- [ ] `git status --porcelain` do central limpo depois do commit.

## Entrega

Diga em poucas linhas: o caminho do rascunho, o commit, quantos critérios de aceite saíram de quantos da spec (só na resposta, não no arquivo), o que ficou `(técnico)` e as perguntas em aberto da spec (só na resposta). Termine perguntando se o humano quer ajustar o texto. **Não crie a issue.**
