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

## O que ficou diferente entre os mapas

**A Mirage é mais profunda que as outras seis.** Ela veio de um vídeo-guia inteiro, com transcrição: tem timings medidos, funções detalhadas por posição e 46 granadas com mira e arremesso descritos, cada uma linkada ao minuto do vídeo.

As outras seis foram montadas a partir de guias escritos (csdb.gg, totalcsgo.com, boostpirate.com, skinsmonkey.com). Elas têm callouts completos, setups, estratégias e **quais** granadas usar e para quê — mas **não** têm mira nem arremesso, e não têm minutagem de vídeo.

Se você quiser a mesma profundidade da Mirage nos outros seis, o caminho é escolher um vídeo-guia por mapa e extrair como seu amigo fez. É trabalho de pesquisa, não de interface — e dá para fazer um mapa de cada vez, depois que a interface estiver de pé.

## Ressalvas

- **Cache é o mapa menos confiável.** É um remake de 2026 e as fontes discordam bastante sobre onde fica cada callout. Os pontos duvidosos estão marcados com um aviso no arquivo. Vale conferir dentro do jogo antes de publicar.
- Dust II e Ancient também têm alguns ⚠️ de divergência entre fontes.
- As seções de estratégia das fontes são editoriais, não oficiais da Valve. São um bom ponto de partida, não a verdade do meta profissional.
- Nenhuma mudança de geometria em 2025–2026 foi confirmada para Ancient, Anubis, Dust II, Inferno ou Nuke nas fontes lidas. Para a Cache há uma lista datada de mudanças.
