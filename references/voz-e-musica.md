# Voz e música

## Preparar

```
audio.py separar musica.mp3 --saida audio/voz              # vocals.wav (voz) e no_vocals.wav (instrumental)
audio.py transcrever audio/voz/vocals.wav --saida palavras.json
```

Transcreva a **voz isolada**: com instrumentos o Whisper perde versos e inventa palavras. Mesmo assim ele erra letra cantada; se a pessoa tem
a letra, corrija por ela e use a transcrição só pelos tempos. Escreva um `LETRA.md` com o segundo de cada verso: é nele que as cenas se apoiam.

## Dividir em cenas

- Corte no fim do verso ou na respiração, nunca no meio da palavra. Cenas de 3 a 5 s; acima de 8 s a imagem se perde.
- Intercale: personagem cantando ou falando, depois história ou detalhe. Uma boa mistura é metade e metade, com o rosto cantando nos refrões.
- Em solo e trecho sem voz não ponha a pessoa cantando.

## A boca no ritmo

Cena com `"tipo": "fala"` recebe o pedaço da voz e mexe a boca por ele. O projeto precisa de `"voz": "audio/voz/vocals.wav"` (só voz) e de
`"audio"` (o som que se ouve no vídeo). O `gerar.py` começa 0,3 s antes da cena e o `montar.py` acerta o encaixe sozinho.

O que faz a boca funcionar, em ordem de efeito:
1. **A foto inicial já com a boca aberta no meio de uma palavra.** Foto de boca fechada ou sorrindo contamina a cena inteira.
2. **No prompt**: `sings in Portuguese with quiet intensity, articulating every word clearly with open lips, furrowed brow`. Para fala:
   `speaks to the camera in Portuguese, natural clear lip movements`.
3. **Evite**: `softly` e `whisper` (a boca quase não mexe); `passionately`, `full emotion` e `smile` (ele ri ou exagera, mesmo em verso triste).
4. Rosto grande no quadro, de frente ou em três quartos.

Confira com `folha.py take.mp4 --n 16 --recorte X,Y,L,A` na boca: ela abre onde há voz e fecha nas pausas? Isso mostra se canta, mas não prova
sincronia. Diga à pessoa que conferiu por quadros parados e peça para ela reparar na boca.

Programas que refazem a boca depois (MuseTalk, LatentSync) foram testados: um borrou o rosto, o outro levaria horas por cena no Mac. Vale mais
gerar a cena de novo com outra `--semente`.

## Só narração

Grave com a pessoa, ou use uma voz gerada: `npx hyperframes@0.10.15 tts texto.txt --lang pt-br --output narracao.wav` (local e gratuito; instala um
pacote de Python na primeira vez). Transcreva a narração pronta e encaixe as cenas nos tempos dela, não o contrário.
