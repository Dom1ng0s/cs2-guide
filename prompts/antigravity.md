Você está num repositório de um guia de Counter-Strike 2 em português: `Dom1ng0s/cs2-guide`. O CSS e a capa já estão prontos. Seu trabalho é escrever o HTML de dois mapas.

**Seus mapas: Anubis e Cache.** Crie `anubis.html` e `cache.html` na raiz do repositório.

## Arquivos que você pode escrever

Só esses dois. Nada mais.

Não toque em: `css/` (nenhum arquivo), `index.html`, `mirage.html`, `nuke.html`, `inferno.html`, `dust2.html`, `ancient.html`, `dados/`, `ferramentas/`. Outras pessoas estão escrevendo esses ao mesmo tempo. Não rode `git commit`, não troque de branch, não rode o gerador em `ferramentas/gerar.py`.

## O conteúdo

`dados/anubis.md` e `dados/cache.md`, no próprio repositório. Leia os dois inteiros.

Seu trabalho é converter, não escrever. Todo o texto sai de lá, palavra por palavra. Você não acrescenta um callout, um número, uma dica ou uma granada que não esteja no markdown, e não corta nada que esteja.

## O molde

`prompts/_molde.md`, no repositório. Leia inteiro antes de começar: traz o esqueleto HTML completo, como cada bloco do markdown vira HTML, e seis regras que não podem quebrar.

Se quiser um exemplo pronto, olhe `mirage.html`, que já está feito. Só ignore a seção de granadas dele, que é um caso especial.

## Duas coisas específicas dos seus mapas

**Cache.** É o mapa com fonte menos confiável: o markdown tem vários `⚠️` marcando onde as fontes discordam. Apague o emoji, mas mantenha o texto, dentro de `<p class="warn">` quando for uma linha de citação `> `, ou dentro da própria célula quando estiver numa tabela. As tabelas da Cache têm células longas: use `class="tbl tbl--wide"` em todas elas.

**Anubis.** Nada de especial; siga o molde.

## Como conferir antes de entregar

1. Abra as duas páginas no navegador e confira que carregam com estilo (se aparecer sem estilo, o caminho do CSS está errado: é `css/site.css`).
2. Todas as seções `##` viraram `<section>`, na mesma ordem, menos "Ideia central", que virou o `<p class="lead">` do herói.
3. Toda linha de toda tabela do markdown está na página. Conte.
4. Nenhum `—`, nenhum `–`, nenhum emoji sobrou.
5. Nenhum `style=`, nenhum `<style>`, nenhuma cor no HTML.
6. Os `href` do `<nav class="jump">` batem com os `id` das seções.
7. `<body class="map m-anubis">` e `<body class="map m-cache">`.
8. Radares: `dados/mapas/de_anubis_radar_psd.png` e `dados/mapas/de_cache_radar_psd.png`.

Quando terminar, diga quais arquivos criou e o que encontrou de divergente no markdown.
