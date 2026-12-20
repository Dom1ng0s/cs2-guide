# Contrato dos temas de mapa

Sete páginas de mapa dividem o mesmo esqueleto. Cada mapa recebe a sua atmosfera
num arquivo só, `css/mapas/<mapa>.css`, carregado depois de `css/site.css`.

A regra que vale acima de todas: **o esqueleto não muda**. Quem aprendeu a ler uma
página lê as sete. Muda a cor, a textura, o ornamento, a temperatura. Não muda onde
as coisas ficam, nem o tamanho delas, nem a ordem.

## Você escreve um arquivo só

`css/mapas/<seu-mapa>.css`. Nada mais. Não toque em:

- `css/site.css`, `css/base.css`, `css/tokens.css` (são de todos)
- `css/mapas/` de qualquer outro mapa
- qualquer `.html` (são gerados por `ferramentas/gerar.py`; sua edição sumiria)
- `dados/`, `ferramentas/`, `prompts/`
- git: não commite, não troque de branch

Tudo que você escrever fica dentro de `.m-<seu-mapa>`, que está no `<body>`
daquela página. Um seletor sem esse prefixo vaza para os outros mapas.

## O que já existe

Em `site.css`, dentro do seu `.m-<mapa>`:

| Token | Para que serve hoje |
|---|---|
| `--key` | a barra de 4px sob o menu, o fio grosso acima das seções, o topo dos cartões |
| `--key-deep` | links, foco, o que precisa de contraste de texto |
| `--sheet` | o fundo do herói |

Em `tokens.css`, para toda a obra: `--color-paper`, `--color-paper-2`, `--color-sheet`,
`--color-ink`, `--color-ink-2`, `--color-muted`, `--color-rule`, `--color-rule-2`,
`--space-2xs` a `--space-3xl`, `--text-sm` a `--text-display`, `--rule-hair`,
`--rule-bar`, `--dur-micro`, `--dur-short`, `--ease-out`.

Redefina `--key`, `--key-deep` e `--sheet` se o tema pedir.

**Onde declarar token novo.** O linter só aceita `oklch()` cru dentro de um bloco
`:root` ou `html:root`. Então abra o arquivo com um `html:root` só seu, com os
valores crus, todos prefixados com as três primeiras letras do mapa
(`--inf-tijolo`, `--nuk-aco`): ninguém mais lê esses nomes e o arquivo só carrega
na sua página. A **aplicação** desses tokens (`--key`, `--sheet`, `--color-rule`,
as lavagens, tudo) vai dentro de `.m-<mapa>`.

## Os ganchos que você pode vestir

```
.slab              barra preta do topo          .slab__mark  a marca
.jump              índice de seções             .jump a
.mhero             o herói, fundo --sheet       .mhero h1  .lead  .mhero__meta
.mhero__radar      o radar                      .radar  .radar__cap
.pin               alfinete de bombsite         .pin--a  .pin--b  .pin--meio
.andares           troca de andar (só Nuke)
.sec               seção comum                  .sec__head  .sec h2  .sec h3
.sec--area         os bombsites e o meio        .seg  .area  controle A / B / Meio e seus painéis
.dock              o player (vira .dock--mini fora da tela)
.sec--sheet        seção sobre a folha clara    .sec--well   seção sobre papel 2
.sec--dark         a seção do vídeo, fundo escuro
.teatro            player + índice              .frame  .frame__icon  .caps  .tabs
.verno             "ver no vídeo", dentro de um bombsite
.group             um bloco com h3 + conteúdo
.group--ct  --tr   os dois lados, com o rótulo colorido
.group-set         a grade de tabelas de callout
.rows  .rows li    listas de conselho
.sides             duas colunas (CT e TR)
.tbl  th  td       tabelas de callout
.filtros  .pills   os filtros das granadas      .busca  .conta
.nades  .nade      cartões de granada (todos os mapas)  .nade h4  .chip  .seek
.warn              aviso com fio na lateral
.colophon          rodapé
```

## As sete regras duras

1. **Legibilidade primeiro.** Texto sobre fundo: 4.5:1. Fio, barra e borda: 3:1.
   Se a textura comer o texto, a textura perde.
2. **Nada de layout.** Nenhum `display`, `grid-template`, `flex-direction`,
   `position`, `width`, `height`, `margin` ou `padding` que mude onde as coisas
   ficam. Ornamento vai em `::before` / `::after` com `pointer-events: none`.
3. **Nenhuma imagem de fora.** Sem URL da web, sem `@import` de fonte. Textura é
   gradiente CSS, `repeating-linear-gradient`, `radial-gradient`, `conic-gradient`,
   ou SVG inline em `data:` que você mesmo escreveu.
4. **Nenhuma fonte nova.** As três do projeto bastam. `font-weight` e
   `letter-spacing` você ajusta; família, não.
5. **Movimento quase nenhum.** No máximo uma transição curta que já exista.
   Nada que se mexa sozinho. Se usar qualquer animação, feche com
   `@media (prefers-reduced-motion: reduce)` desligando.
6. **Toda cor passa por um token.** O valor cru no `html:root` do topo, prefixado;
   o uso dentro de `.m-<mapa>`. Nenhum `#hex` nem `oklch()` solto numa regra.
7. **Sem emoji, sem JavaScript, sem `!important`.**

## Como conferir

```
node C:/Users/david/.claude/skills/hallmark/scripts/sloplint.mjs css/mapas/<mapa>.css
```

Zero FAIL. Depois abra `<mapa>.html` no navegador e leia uma tabela inteira: se
cansar a vista, você foi longe demais.

## O alvo

Alguém que abre as sete páginas em sete abas deve reconhecer o mapa pela cor antes
de ler o título, e ainda assim sentir que é o mesmo guia. Atmosfera, não fantasia.


## O que é novo desde a primeira rodada

O esqueleto cresceu: a página agora se divide por bombsite, tem a seção escura do
vídeo e os filtros de granada. Três avisos para quem vestir um mapa:

- **A seção do vídeo é escura de propósito** (`.sec--dark`, fundo `--color-ink`).
  Se o seu mapa é claro, ela é o respiro. Pode trocar o tom, mas tem que continuar
  escura o bastante para o player não brigar com o fundo.
- **`.frame__icon` usa `--key` como cor do botão de play.** Se o seu `--key` for
  claro demais, a seta branca some: escureça só esse uso.
- **O alfinete (`.pin`) fica por cima do radar** com um halo claro. Se o seu radar
  tiver fundo próprio, confira o contraste do halo.
