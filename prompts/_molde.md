# Molde das páginas de mapa

Estrutura exata de `<id>.html`, na raiz do repositório. Só muda o conteúdo e `m-<id>` no body.

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NOME: guia de CS2</title>
<meta name="description" content="A ideia central do mapa, até 155 caracteres.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@500;600&amp;family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/site.css">
</head>
<body class="map m-ID">

<a class="skip" href="#main">Ir para o conteúdo</a>

<header class="slab">
  <div class="container">
    <a class="slab__mark" href="index.html">Guia de CS2</a>
    <nav aria-label="Mapas">
      <ul class="slab__maps">
        <li><a href="ancient.html">Ancient</a></li>
        <li><a href="anubis.html">Anubis</a></li>
        <li><a href="cache.html">Cache</a></li>
        <li><a href="dust2.html">Dust II</a></li>
        <li><a href="inferno.html">Inferno</a></li>
        <li><a href="mirage.html">Mirage</a></li>
        <li><a href="nuke.html">Nuke</a></li>
      </ul>
    </nav>
  </div>
</header>

<main id="main">

<section class="mhero">
  <div class="container">
    <div>
      <h1>NOME</h1>
      <p class="lead">A ideia central, uma ou duas frases.</p>
      <p class="mhero__meta">O caráter do mapa, uma frase.</p>
    </div>
    <figure>
      <span><img src="dados/mapas/de_ID_radar_psd.png" width="1024" height="1024" alt="" fetchpriority="high"></span>
    </figure>
  </div>
</section>

<nav class="jump" aria-label="Seções desta página">
  <div class="container">
    <ul>
      <li><a href="#callouts">Callouts</a></li>
      <li><a href="#leia-antes-da-partida">Leia antes da partida</a></li>
      <li><a href="#setup-ct-padrao">Setup CT padrão</a></li>
      <li><a href="#estrategias-tr">Estratégias TR</a></li>
      <li><a href="#granadas-chave">Granadas</a></li>
      <li><a href="#pos-plant">Pós-plant</a></li>
      <li><a href="#notas">Notas</a></li>
    </ul>
  </div>
</nav>

<!-- as seções, na ordem do markdown -->

</main>

<footer class="colophon">
  <div class="container">
    <p>Radar oficial do jogo, extraído dos arquivos. FONTES</p>
    <p>O jogo muda: teste cada granada e cada posição antes de levar para a partida.</p>
  </div>
</footer>

</body>
</html>
```

## As seções

Na mesma ordem do markdown, pulando "Ideia central" (ela virou o lead do herói).
Superfícies em ciclo, pela posição: 1 nada, 2 `sec--sheet`, 3 nada, 4 `sec--well`, 5 nada, 6 `sec--sheet`, 7 nada.

```html
<section id="SLUG" class="sec sec--sheet">
  <div class="container">
    <div class="sec__head"><h2>Título da seção</h2></div>
    ...conteúdo...
  </div>
</section>
```

`SLUG`: o título em minúsculas, sem acento, espaços viram hífen. "Setup CT padrão (2–1–2)" vira `setup-ct-padrao-2-1-2`. O mesmo slug vai no `href` do `.jump`.

## Os blocos, por tipo de conteúdo do markdown

| No markdown | No HTML |
|---|---|
| parágrafo | `<p>…</p>` |
| lista `- ` | `<ul class="rows"><li>…</li></ul>` |
| tabela | `<table class="tbl">` com `<thead><tr><th scope="col">` e `<tbody>` |
| citação `> ` | `<p class="warn">…</p>` |
| `**negrito**` | `<b>` |
| `[texto](url)` | `<a href>` |

Uma seção com `###` dentro:

- **todos os `###` são tabelas** (é o caso de Callouts) → embrulhe tudo em `<div class="grid-tables">`, cada `###` vira `<div class="group"><h3 id="SLUG">Título</h3><table class="tbl tbl--wide">…</table></div>`
- **exatamente dois `###`, ambos listas** (é o caso de "Leia antes da partida", De CT e De TR) → `<div class="sides">` com dois `<div class="group">`
- **qualquer outro caso** → os `<div class="group">` um atrás do outro, sem embrulho

## Regras que não podem quebrar

1. **Nenhuma cor e nenhuma fonte no HTML.** Nada de `style=`, nada de `<style>`. Só as classes acima. Não encoste em `css/`.
2. **Travessão é proibido.** No markdown há `—` e `–`. Troque: `" — "` vira `": "` quando separa título de explicação, e `", "` no meio da frase. `–` vira `-` (2–1–2 vira 2-1-2, 2025–2026 vira 2025-2026).
3. **Emoji é proibido.** Apague os `⚠️`; o texto que vem depois fica, dentro de `<p class="warn">`.
4. **Toda imagem leva `width="1024" height="1024"` e `alt=""`** (o nome do mapa já está ao lado).
5. **Nada inventado.** Só o que está no markdown. Nenhum número, nenhuma dica, nenhum callout a mais.
6. Um `<h1>` por página. Depois dele só `<h2>` de seção e `<h3>` de subseção, sem pular nível.
