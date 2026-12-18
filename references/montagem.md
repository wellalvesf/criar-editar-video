# Montagem

`montar.py` transforma o `projeto.json` num projeto do **HyperFrames** (`<projeto>/edicao/index.html`), que desenha cada quadro a partir de HTML.

## Campos do projeto.json

| Campo | O que é |
|---|---|
| `nome`, `largura`, `altura`, `fps` | padrão 1920x1080, 24 fps. Vertical 1080x1920; quadrado 1080x1080. Gravação de celular: use os fps dela |
| `duracao` | opcional; sem isso, vai até o fim da última cena |
| `visual` | estilo em inglês, somado ao prompt de todas as cenas |
| `geracao` | `[largura, altura]` das cenas de IA, múltiplos de 64 |
| `audio`, `audio_volume` | som principal, do começo ao fim |
| `voz` | só a voz, para as cenas `"tipo": "fala"` |
| `acabamento` | grão e vinheta nas cenas de IA; padrão `{"grain": 0.06, "vignette": 0.08}`, `null` desliga |

**Cada item de `cenas`** tem `id` (letras, números e hífen), `inicio` e `fim`, e a imagem vem de um destes, nesta ordem:
`aprovado` (arquivo em `takes/`), `video` (gravação, com `de` = segundo onde começa) ou `imagem` (foto com zoom; `"zoom": 1` deixa parada).
Também: `prompt`, `tipo` (`video`, `fala` ou `livre`), `foco` (`"50% 30%"`, parte que aparece quando corta) e `som` (`false` cala a gravação).

**`textos`**: `texto` (`\n` quebra a linha), `inicio`, `fim`, `posicao` (`topo`, `centro`, `baixo`), `tamanho`, `cor`.
**`sons`**: `arquivo`, `inicio`, `volume`, `de`, `duracao`.
**`legenda`**: `palavras` (do `audio.py transcrever`), `max_palavras`, `tamanho`, `cor`.

Deixe as cenas encostadas: o script avisa de buraco preto e sobreposição.

## Ir além do básico

Conversa de celular, gráfico, mapa, contador, logo animado, transição: escreva em HTML. Marque o trecho como cena `"tipo": "livre"` e ponha o conteúdo no
`index.html` **fora das marcas `SKILL`**, porque o que está entre elas é reescrito. Regras do HyperFrames que mais derrubam:

- O elemento com tempo tem `class="clip"`, `id`, `data-start`, `data-duration` e `data-track-index`; a ordem na frente é o `z-index`.
- Anime com a linha do tempo `tl` que já existe no arquivo (GSAP). Nada de `setTimeout`, `Date.now()`, `Math.random()` ou repetição infinita: cada quadro
  é desenhado isolado.
- Não anime `display` nem `visibility` de um `.clip`; anime um filho dele.
- Arquivos em `edicao/assets/`, com caminho `assets/...`. Cada `<audio>` precisa de `id`.

Manual completo: `npx hyperframes@0.10.15 docs`, ou instale as skills oficiais com `npx skills add heygen-com/hyperframes --all`. Para a pessoa mexer com o mouse, numa
linha do tempo: `npx hyperframes@0.10.15 preview` dentro de `edicao`.

Outros recursos prontos: `remove-background` (recorta a pessoa do fundo), `tts` (narração), `beats` (batidas da música, para cortar no ritmo).

## Render

```
render.py <projeto>                       # prévia inteira, rápida
render.py <projeto> --de 20 --ate 35      # só um trecho
render.py <projeto> --final               # amplia as cenas de IA, aplica o acabamento e entrega
render.py --conferir arquivo.mp4
```

Se o volume final ficar longe de -14 LUFS, ajuste `audio_volume` em vez de mexer no arquivo pronto. O arquivo final é pesado, bom para YouTube. Para WhatsApp:
`ffmpeg -i final.mp4 -vf "scale=-2:720" -c:v libx264 -crf 26 -c:a aac -b:a 128k -movflags +faststart leve.mp4` (na vertical, `scale=720:-2`).
