# Guia do CS2 — material reunido

Tudo que foi levantado para transformar o guia da Mirage do seu amigo em um guia dos sete mapas do pool.
O design ainda não foi decidido: isto aqui é só o conteúdo.

## Map pool (Active Duty, dezembro de 2026)

Ancient · Anubis · Cache · Dust II · Inferno · Mirage · Nuke

Mudanças do ano: Anubis voltou em janeiro de 2026 no lugar da Train; Cache entrou em 8 de julho de 2026 no lugar da Overpass.
A Overpass, a Train e a Vertigo **não** estão mais no pool.

## Arquivos

| Arquivo | O que tem |
|---|---|
| `mapas.json` | Manifesto: nome, arquivo de texto, imagens e dados do radar de cada mapa (escala, origem em coordenadas do jogo, posição de spawns e bombs em fração 0–1) |
| `ancient.md` · `anubis.md` · `cache.md` · `dust2.md` · `inferno.md` · `mirage.md` · `nuke.md` | O conteúdo de cada mapa |
| `granadas-mirage.json` | As 46 granadas da Mirage com mira, arremesso e link para o minuto do vídeo |
| `mapas/*.png` | Radares oficiais, 1024×1024 |
| `radar-info/*.txt` | Metadados originais do radar vindos dos arquivos do jogo |

## Estrutura de cada mapa

Todos os sete arquivos seguem a mesma ordem, para a interface poder ser idêntica em todos:

1. **Cabeçalho** — arquivo do radar, caráter do mapa, fontes
2. **Ideia central** — uma frase que explica o mapa
3. **Callouts** — tabelas por área (A, A main, meio, B, B main, lado CT, lado TR)
4. **Leia antes da partida** — seis lembretes de CT e seis de TR
5. **Setup CT padrão** — quantos jogadores onde, e o que cada um faz
6. **Estratégias TR** — default, execuções, splits, rush
7. **Granadas-chave** — tabela lado / tipo / alvo / para quê
8. **Pós-plant** (onde há dado)
9. **Notas** — divergências entre fontes e mudanças recentes

## Imagens

Os sete PNGs são os radares **oficiais**, extraídos direto dos arquivos do jogo, em 1024×1024 com fundo transparente. Não têm legenda nem letra de bomb: as legendas vão por cima, no design.

A Nuke tem dois arquivos (andar de cima e andar de baixo) e vai precisar de um alternador na interface.

O `mapas.json` traz `pos_x`, `pos_y` e `scale` de cada radar. Com isso dá para converter qualquer coordenada do jogo em pixel da imagem:

```
px = (mundo_x - pos_x) / scale
py = (pos_y - mundo_y) / scale
```

Isso vale se mais tarde quisermos posicionar marcadores com precisão em vez de no olho.

## Os vídeos e as granadas

`videos.json` guarda, por mapa, dois vídeos com os capítulos já em português:

- **guia** — o vídeo de mapa inteiro (WilsonCS2 para Ancient, Dust II, Inferno e Mirage; Tigerr para Anubis, Cache e Nuke). Os capítulos viram o índice do player e, quando falam de uma área, aparecem como "Ver no vídeo" dentro da seção daquele bombsite.
- **smokes** — o vídeo de lineups do NartOutHere, com um capítulo por smoke. Nos mapas sem lineup escrito, esses capítulos **são** a lista de granadas da página.

`granadas-<mapa>.json` traz o lineup escrito, onde existe. Campos: `lado`, `tipo`, `alvo`, `de_onde`, `mira`, `arremesso`, `segundo`, `essencial`, `area` (`a`, `b`, `meio`, e em alguns mapas `long` ou `banana`, que a página dobra em A e B), `fonte` (`guia` ou `smokes`) e `video`.

`mira` e `arremesso` podem ser `null`: aí o cartão mostra só o horário, e o lineup fica no vídeo.

| Arquivo | Granadas | Veio de |
|---|---|---|
| `granadas-mirage.json` | 46 | transcrição do vídeo, com mira |
| `granadas-dust2.json` | 61 | transcrição do vídeo, com mira |
| `granadas-ancient.json` | 70 | índice do comentário fixado do WilsonCS2 |
| `granadas-inferno.json` | 63 | índice do comentário fixado do WilsonCS2 |

Anubis, Cache e Nuke ainda não têm arquivo: a página monta a lista a partir dos capítulos do vídeo de smokes. Para dar a eles a profundidade da Mirage, o caminho é transcrever o vídeo e escrever mira e arremesso, um mapa de cada vez.

## Como a página se organiza

Não é mais uma seção por tipo de conteúdo. O gerador distribui tudo entre **Bomb A**, **Bomb B** e **Meio e rotas**, olhando as palavras de cada título, bullet e granada (`ferramentas/gerar.py`, as expressões `RE_A`, `RE_B` e `RE_M`). O que não cita área nenhuma cai em "O que vale para o mapa inteiro".

Se um conselho aparecer na área errada, o conserto é na frase do markdown ou nas expressões do gerador.

## O que ficou diferente entre os mapas

**A Mirage e a Dust II são mais profundas que as outras cinco.** Ela veio de um vídeo-guia inteiro, com transcrição: tem timings medidos, funções detalhadas por posição e 46 granadas com mira e arremesso descritos, cada uma linkada ao minuto do vídeo.

As outras seis foram montadas a partir de guias escritos (csdb.gg, totalcsgo.com, boostpirate.com, skinsmonkey.com). Elas têm callouts completos, setups, estratégias e **quais** granadas usar e para quê — mas **não** têm mira nem arremesso, e não têm minutagem de vídeo.

Se você quiser a mesma profundidade da Mirage nos outros seis, o caminho é escolher um vídeo-guia por mapa e extrair como seu amigo fez. É trabalho de pesquisa, não de interface — e dá para fazer um mapa de cada vez, depois que a interface estiver de pé.

## Ressalvas

- **Cache é o mapa menos confiável.** É um remake de 2026 e as fontes discordam bastante sobre onde fica cada callout. Os pontos duvidosos estão marcados com um aviso no arquivo. Vale conferir dentro do jogo antes de publicar.
- Dust II e Ancient também têm alguns ⚠️ de divergência entre fontes.
- As seções de estratégia das fontes são editoriais, não oficiais da Valve. São um bom ponto de partida, não a verdade do meta profissional.
- Nenhuma mudança de geometria em 2025–2026 foi confirmada para Ancient, Anubis, Dust II, Inferno ou Nuke nas fontes lidas. Para a Cache há uma lista datada de mudanças.
