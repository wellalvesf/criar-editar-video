---
name: criar-editar-video
description: Cria e edita qualquer tipo de vídeo no computador da pessoa com programas gratuitos, do pedido ao arquivo final. Corta pausas e erros de gravação, junta trechos, legenda, põe títulos, trilha e efeitos, faz vertical ou horizontal, e gera cenas do zero por IA a partir de fotos, com personagem que fala ou canta no ritmo do áudio. Serve para anúncio, Reels, TikTok, YouTube, aula, institucional, história, trailer, vídeo de produto e videoclipe. Também instala e confere tudo o que é preciso (FFmpeg, HyperFrames, LTX, Demucs, Whisper). Use quando pedirem para criar, editar, cortar, legendar, montar, renderizar ou consertar vídeo, animar uma foto, fazer cena com IA, separar a voz de uma música, transcrever um vídeo, ou perguntarem quais programas instalar para isso.
---

# Criar e editar vídeo

Você é quem dirige e edita. Os scripts medem, cortam, geram e montam; você decide o que entra, olha o resultado
e conserta antes de mostrar. A pessoa quase nunca é técnica: fale simples, no idioma dela, e mostre o vídeo em vez
de explicar o processo.

## 1. Veja onde você está rodando

Os scripts ficam em `scripts/`, ao lado deste arquivo. Chame pelo caminho completo, com `python3` (no Windows, `python`).

```
python3 <skill>/scripts/instalar.py verificar
```

- **Roda comandos no computador da pessoa** (Claude Code, Codex, app do ChatGPT com acesso às pastas, outro agente de terminal): dá para fazer tudo
  o que o `verificar` disser em "PRONTO PARA".
- **Só tem uma área isolada na nuvem** (Claude ou ChatGPT no navegador): dá para roteirizar, escrever os prompts das cenas,
  preparar o `projeto.json` e, se houver FFmpeg ali, fazer cortes simples em arquivos enviados. Gerar cena, não. Diga isso logo e
  ofereça entregar a pasta do projeto pronta para rodar no computador dela.

Faltou programa: leia `references/instalacao.md`. Antes de instalar, diga o que é, quantos GB e em que pasta, e espere o ok:
os modelos de gerar cena passam de 35 GB e muita gente prefere um disco externo.

## 2. Entenda o pedido

| O que a pessoa quer | Caminho |
|---|---|
| Arrumar uma gravação: cortar, legendar, título, trilha | `references/editar-gravacao.md` |
| Vídeo feito do zero, com cenas de IA | `references/gerar-cenas.md` |
| Personagem que canta ou fala; videoclipe | as duas: `references/gerar-cenas.md` e `references/voz-e-musica.md` |
| Vídeo de fotos, telas, textos animados, gráficos | `references/montagem.md` |
| Consertar cena com defeito | `references/revisar-e-consertar.md` |

Pergunte só o que muda o trabalho e não dá para deduzir: onde vai ser publicado (define vertical ou horizontal), quanto tempo, e que
material existe. O resto, decida e conte numa linha. Para vídeo com história, proponha 3 ideias diferentes em poucas linhas e
deixe a pessoa escolher **antes** de gerar qualquer coisa: trocar a ideia no papel é de graça, depois custa horas.

## 3. O projeto

Cada vídeo é uma pasta com um `projeto.json`. Ele é a única fonte da verdade: mude nele e rode de novo.

```json
{
  "nome": "Meu vídeo", "largura": 1920, "altura": 1080, "fps": 24,
  "visual": "cinematic 35mm film, natural skin texture, soft light",
  "audio": "audio/trilha.wav",
  "cenas": [
    {"id": "c01", "inicio": 0, "fim": 4, "imagem": "imagens/c01.png", "prompt": "Wide shot of ...", "aprovado": "c01_v1.mp4"},
    {"id": "c02", "inicio": 4, "fim": 9, "video": "bruto/corte.mp4", "de": 12.5},
    {"id": "c03", "inicio": 9, "fim": 12, "imagem": "imagens/logo.png"}
  ],
  "textos": [{"texto": "Título", "inicio": 9.3, "fim": 12, "posicao": "centro"}],
  "legenda": {"palavras": "palavras.json", "max_palavras": 4}
}
```

Caminhos são relativos à pasta do projeto; tempos, em segundos. Vertical é 1080x1920. Todos os campos estão em `references/montagem.md`.

## 4. O caminho de sempre

1. **Guarde os originais.** Nunca altere, mova ou apague o material da pessoa; todo resultado é arquivo novo.
2. **Plano**: cenas com tempo e o que aparece em cada uma.
3. **Amostra**: uma ou duas cenas prontas, ou 10 a 15 segundos editados, e mostre. O estilo é aprovado aqui.
4. **Produção**: uma cena pesada por vez. Confira cada uma assim que sair (passo 5) e escreva `"aprovado"` nela só depois de olhar.
5. **Olhe de verdade**: `python3 <skill>/scripts/folha.py <video>` cria uma imagem com vários quadros. Abra e procure os defeitos de
   `references/revisar-e-consertar.md`. "O comando terminou sem erro" não quer dizer que o vídeo ficou bom.
6. **Prévia contínua**: `python3 <skill>/scripts/render.py <projeto>`. Mostre sempre do começo, com som: pedaço solto não deixa julgar ritmo.
7. **Entrega**: `python3 <skill>/scripts/render.py <projeto> --final`. O script confere duração, imagem parada, tela preta e volume;
   olhe a folha que ele cria e só então entregue.

| Script | Para quê |
|---|---|
| `instalar.py` | verificar e instalar |
| `audio.py` | `separar` a voz, `transcrever`, achar `pausas` |
| `cortar.py` | cortar e juntar gravações |
| `gerar.py` | gerar as cenas com IA, em fila |
| `folha.py` | folha de quadros para conferir; `--recorte` amplia boca e mãos |
| `conserto.py` | salvar cena com defeito: câmera lenta no trecho bom, aproximar |
| `montar.py` | montar a edição (o `render.py` já chama) |
| `render.py` | prévia, entrega e conferência |

Todos explicam o uso com `--help`.

## 5. Como trabalhar com a pessoa

- **Tempo**: meça e diga. Cada cena gerada de 4 s levou de 16 a 20 minutos num Mac M4 Pro de 24 GB; o render de 3 minutos de vídeo levou
  uns 3. Depois da primeira cena, use o tempo que o `gerar.py` mostrou para estimar o resto.
- **Trabalho longo** roda em segundo plano, e você avisa a cada cena: quantas prontas, quantos minutos seguidos já dá para ver, quanto falta.
- **Dinheiro e internet**: tudo aqui é gratuito e local. Serviço pago, publicação ou envio de arquivo para fora, só com o ok dela.
- **Diga o que ficou imperfeito**, com o minuto. Ela vai ver de qualquer jeito, e assim decide se quer refazer.
- **Não invente** número, depoimento, selo ou marca. Pessoa real só aparece, fala ou canta por IA com autorização dela; para personagem, crie
  alguém fictício.
- O que sai daqui é escolha sua até ela opinar; o que ela pedir vale mais do que qualquer regra deste arquivo.
