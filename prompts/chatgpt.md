Você vai montar três páginas HTML de um guia de Counter-Strike 2 em português. O projeto já existe e já tem CSS pronto; seu trabalho é só escrever o HTML de três mapas, seguindo um molde exato.

**Seus mapas: Inferno, Dust II e Ancient.** Entregue três arquivos: `inferno.html`, `dust2.html`, `ancient.html`. Não escreva mais nada. Não mexa em CSS. Não mexa nos mapas dos outros (Mirage, Nuke, Anubis, Cache).

## O conteúdo

Está pronto, em markdown, no repositório público `Dom1ng0s/cs2-guide`. Leia estes três:

- https://raw.githubusercontent.com/Dom1ng0s/cs2-guide/main/dados/inferno.md
- https://raw.githubusercontent.com/Dom1ng0s/cs2-guide/main/dados/dust2.md
- https://raw.githubusercontent.com/Dom1ng0s/cs2-guide/main/dados/ancient.md

Se não conseguir abrir as URLs, peça os três arquivos a quem te mandou este prompt.

Seu trabalho é converter, não escrever. Todo o texto sai de lá, palavra por palavra. Você não acrescenta um callout, um número, uma dica ou uma granada que não esteja no markdown, e não corta nada que esteja.

## O molde

Está em https://raw.githubusercontent.com/Dom1ng0s/cs2-guide/main/prompts/_molde.md — leia inteiro antes de começar. Ele traz o esqueleto HTML completo, como cada tipo de bloco do markdown vira HTML, e seis regras que não podem quebrar.

Se também não conseguir abrir essa, peça o arquivo `prompts/_molde.md`.

## Como conferir antes de entregar

Para cada página, confirme:

1. Todas as seções `##` do markdown viraram `<section>`, na mesma ordem, menos "Ideia central", que virou o `<p class="lead">` do herói.
2. Toda linha de toda tabela do markdown está na página. Conte as linhas.
3. Nenhum `—`, nenhum `–`, nenhum emoji sobrou.
4. Nenhum `style=`, nenhum `<style>`, nenhuma cor escrita no HTML.
5. Os `href` do `<nav class="jump">` batem com os `id` das seções.
6. `<body class="map m-inferno">`, `m-dust2`, `m-ancient`, cada uma com a sua.
7. O radar aponta para `dados/mapas/de_inferno_radar_psd.png`, `de_dust2_radar_psd.png`, `de_ancient_radar_psd.png`.

Entregue os três arquivos completos, um de cada vez, em blocos de código.
