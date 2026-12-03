# d2-cadeia-especificar

## Intenção
Demanda de domínio que pede contrato antes de código passa por spec, gate humano, implementação em branches nos repos afetados, veredito independente e homologação — a cadeia do echo-skills adaptada ao catálogo multi-repo, sem tocar o echo-skills e sem mudar o `dominio-alterar`.

## Depende de
d1-projeto-central

## Critérios
- [ ] **C1** `[integracao]` — `instalar.instalar(instalar.ORIGEM, <pasta vazia>)` devolve exatamente `dominio-alterar`, `dominio-codificar`, `dominio-descrever`, `dominio-especificar`, `dominio-homologar`, `dominio-orquestrar`, `dominio-perguntar`, `dominio-verificar`, e cada `SKILL.md` instalado é byte a byte igual à fonte.
- [ ] **C2** `[dominio]` — Cada uma das cinco skills novas tem frontmatter `name` igual ao nome da pasta e `description` contendo "NÃO use".
- [ ] **C3** `[dominio]` — `skills/dominio-especificar/SKILL.md` manda gravar a spec em `<central>/specs/<slug>.md` no branch `dominio/<slug>` do central e parar no gate, sem invocar `dominio-orquestrar`.
- [ ] **C4** `[dominio]` — `skills/dominio-especificar/SKILL.md` manda, até o gate, deixar `git status --porcelain` e `git branch --list` de todo repo alvo iguais aos do começo.
- [ ] **C5** `[dominio]` — `skills/dominio-especificar/SKILL.md` exige o domínio explícito e manda perguntá-lo, listando `<central>/dominios/*/`, quando faltar; nunca o deduz.
- [ ] **C6** `[dominio]` — O formato de spec em `skills/dominio-especificar/SKILL.md` tem as seções `Domínio`, `Repositórios` (com pasta do `locais.toml` e `origin` conferido contra o `remoto`), `Ordem de entrega`, `Compatibilidade`, `Critérios` (cada um marcado `[<repo>]` ou `[<produtor> → <consumidor>]`), `Marginais` (os oito itens do checklist do `dominio-alterar`), `Fora de escopo`, `Plano` e `Perguntas em aberto`.
- [ ] **C7** `[dominio]` — `skills/dominio-codificar/SKILL.md` manda trabalhar repo a repo na ordem de entrega, no branch `dominio/<slug>` de cada repo, lendo antes o `CLAUDE.md`/`AGENTS.md` e o `como-trabalhar.md` dele.
- [ ] **C8** `[dominio]` — `skills/dominio-codificar/SKILL.md` manda comitar só no branch e fazer `git push -u origin dominio/<slug>`; proíbe force-push e commit/push no principal; PR só a pedido.
- [ ] **C9** `[dominio]` — `skills/dominio-verificar/SKILL.md` fixa o molde da leitura limpa com uma linha `- **<ID>** — atendido|não atendido|não verificável` por critério e uma linha `- **<produtor> → <consumidor>** — compatível|incompatível|não verificável` por contrato, gravado em `<central>/specs/<slug>-veredito.md`.
- [ ] **C10** `[dominio]` — `skills/dominio-verificar/SKILL.md` proíbe rodar a suíte completa e manda rodar só os testes que a demanda toca, por repo.
- [ ] **C11** `[dominio]` — `skills/dominio-homologar/SKILL.md` manda rodar a suíte completa de cada repo afetado, atualizar as páginas do catálogo no branch `dominio/<slug>` do central e pedir aprovação de merge sem fazer merge.
- [ ] **C12** `[dominio]` — `skills/dominio-orquestrar/SKILL.md` roteia `não atendido` e `incompatível` para `dominio-codificar` (teto de duas voltas) e `não verificável` para o humano.
- [ ] **C13** `[dominio]` — A `description` de `dominio-alterar` aponta `dominio-especificar` para demanda que pede spec, e a de `dominio-especificar` aponta `dominio-alterar` para mudança pequena.
- [ ] **C14** `[experiencia]` — `README.md` e `CLAUDE.md` descrevem os dois caminhos de mudança: `dominio-alterar` (curto, plano inline) e `dominio-especificar` → `dominio-orquestrar` (spec, gate, veredito).

## Contrato técnico
- Fonte: `echo-skills` (especificar, codificar, verificar, homologar, orquestrar), lido e adaptado; o `echo-skills` não é alterado.
- Nomes `dominio-*`, para não colidir com as skills do echo já instaladas.
- Tudo roda com o central como cwd (como o `dominio-alterar`). Um slug por spec; o mesmo branch `dominio/<slug>` no central e em cada repo afetado.
- Spec e veredito moram no central: `specs/<slug>.md` e `specs/<slug>-veredito.md`.
- Critério marcado pelo repo onde se observa (`[<repo>]`), pelo par de um contrato (`[<produtor> → <consumidor>]`) ou `[central]` para páginas do catálogo. Sem o vocabulário de domínios do SLE (`segurança`, `dados`…): aqui "domínio" é o domínio de negócio do catálogo.
- Base do diff por repo: `git merge-base <principal> dominio/<slug>` (ou o branch da spec de que esta depende).
- Páginas do catálogo: quem reescreve é `dominio-homologar`, depois da suíte verde — o `commit` do `index.md` precisa ser o HEAD final.
- Isolamento sem agentes próprios: `dominio-orquestrar` abre um subagente genérico por fase com um pedido de molde fixo que só invoca a skill e entrega os insumos. `instalar.py` não muda.

## Fora de escopo
- `prototipar-frontend`: protótipo de tela é de um repo só, antes da spec; a demanda de domínio parte de requisito de negócio e não precisa dele.
- Agentes `dominio-*` instalados: o pedido de molde no orquestrador cumpre a fronteira; instalar agentes exigiria uma segunda pasta e outra marca no instalador.
- Roteador, loop, CLI, plugin cursor, `pedidos.md`, pressão de catálogo, manifesto `.sle/` e catálogo de domínios do SLE: são do repo echo-skills.
- Merge automático, force-push, PR sem pedido.
- Mudar o comportamento do `dominio-alterar` (só a referência cruzada na `description`).

## Plano
1. `skills/dominio-especificar/SKILL.md` — C2–C6, C13 (lado da especificar).
2. `skills/dominio-codificar/SKILL.md`, `skills/dominio-verificar/SKILL.md` — C7–C10.
3. `skills/dominio-homologar/SKILL.md`, `skills/dominio-orquestrar/SKILL.md` — C11, C12.
4. `skills/dominio-alterar/SKILL.md` (só a `description`), `README.md`, `CLAUDE.md` — C13, C14.
5. `testes/test_instalar.py` — C1, C2, C13 e as frases fixas de C9 e C12.

## Perguntas em aberto
nenhuma
