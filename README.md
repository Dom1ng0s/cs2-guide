# cs2-guide

Guia de estudo dos sete mapas da Active Duty do CS2, em português.

Ponto de partida: o guia da Mirage feito por um amigo, a partir do vídeo [How To Play Mirage Like a Level 10](https://www.youtube.com/watch?v=QJwsgHg0dKE) de WilsonCS2. Hoje os sete mapas seguem o mesmo formato, cada um com vídeo próprio.

## Como a página de um mapa é montada

Cada página se divide pelas áreas do mapa, e não por tipo de conteúdo:

1. **Herói** — radar oficial com alfinetes clicáveis para bomb A, bomb B e meio. A Nuke troca de andar.
2. **O vídeo** — um player só, com dois vídeos: o guia do mapa e o das smokes. Todo horário da página (capítulo, tática ou granada) abre nesse player, no segundo certo, sem sair do site.
3. **Bomb A**, **Bomb B**, **Meio e rotas** — uma seção só, com um controle segmentado. Para cada área: os capítulos do vídeo que falam dela, os callouts, o que fazer de CT e o que fazer de TR.
4. **Todas as granadas** — lista única, filtrável por área, lado, tipo e busca. Acompanha a área escolhida acima.
5. **O que vale para o mapa inteiro** — timings, setup de CT, o que não é de um site só.

Com o vídeo aberto e fora da tela, o player vira um miniplayer no canto.

## Os vídeos

`dados/videos.json` guarda, por mapa, dois vídeos com os capítulos em português.

| Mapa | Guia do mapa | Vídeo de smokes |
|---|---|---|
| Ancient, Dust II, Inferno, Mirage | WilsonCS2, *How To Play … Like a Level 10* | NartOutHere, *… Smokes You NEED to Know in 2026* |
| Anubis, Cache, Nuke | Tigerr, *Guia do mapa* | NartOutHere, *… Smokes / Nades Guide 2026* |

Os vídeos são embutidos do YouTube (domínio sem cookie) e só carregam quando a pessoa clica. O crédito fica na própria seção do vídeo.

## As granadas

| Mapa | Granadas | Mira e arremesso |
|---|---|---|
| Mirage | 46 | descritos |
| Dust II | 61 | descritos |
| Ancient | 70 | no vídeo, no segundo exato |
| Inferno | 63 | no vídeo, no segundo exato |
| Anubis, Cache, Nuke | 24–27 | no vídeo, no segundo exato |

Mirage e Dust II saíram da transcrição do vídeo-guia, com a mira escrita. Ancient e Inferno saíram do índice de granadas que o WilsonCS2 publica no comentário fixado, que dá o segundo de cada uma. Os três últimos saem dos capítulos do vídeo de smokes.

## Map pool

Ancient · Anubis · Cache · Dust II · Inferno · Mirage · Nuke

Active Duty de dezembro de 2026. A Anubis voltou em janeiro de 2026 no lugar da Train; a Cache entrou em 8 de julho de 2026 no lugar da Overpass.

## Rodar

```
python -m http.server 8777
python -I ferramentas/gerar.py          # regera os sete HTML
python -I ferramentas/gerar.py mirage   # só um
```

O HTML é gerado: não edite `*.html` na mão. O conteúdo está em [`dados/`](dados/) — comece por [`dados/LEIAME.md`](dados/LEIAME.md).

## Ressalvas

A Cache é o material menos confiável — é um remake de 2026 e as fontes discordam sobre vários callouts. Os pontos duvidosos estão marcados com ⚠️ no arquivo dela.

O jogo muda. Teste cada granada e cada posição antes de levar para a partida.
