# Revisar e consertar cenas

## Conferir

`folha.py take.mp4 --n 12` para ver a cena; depois `--de 1.5 --ate 2.5 --n 12 --recorte X,Y,L,A` onde houver mão, rosto ou objeto em movimento. Defeito de
IA costuma durar meio segundo e some numa folha de poucos quadros.

Procure:
- **Corpo**: cabeça torcida, dedo a mais, mão que vira ao contrário, braço que aparece do nada, perna que troca.
- **Rosto**: deixou de ser a mesma pessoa, riu em cena triste, exagerou, dentes derretendo.
- **Gente e objetos**: alguém surgiu no fundo, objeto sumiu ou mudou, roupa diferente da cena anterior.
- **Telas e letras**: celular vazio, texto inventado.
- **Movimento**: parou (parece foto), corte no meio, câmera que dispara.
- **Sequência**: combina com a cena de antes e a de depois? Lado, luz, chão molhado, roupa, o que está na mão.
- **Fala**: boca parada com voz, ou mexendo no silêncio.

## Consertar, do mais barato ao mais caro

1. **Usar só o trecho bom**: mude `inicio`/`fim` da cena e da vizinha, ou use `"de"` para pular o começo.
2. **Câmera lenta no trecho bom**: `conserto.py lenta take.mp4 take_s.mp4 --de-quadro 0 --ate-quadro 50 --duracao 3.8`. Ótimo em cena de emoção ou paisagem. Nunca em
   cena de fala, porque a boca sai do ritmo. Acima de 2,3 vezes fica artificial.
3. **Aproximar**: `conserto.py aproximar take.mp4 take_z.mp4 --zoom 1.25 --x 0.5 --y 0.4` tira da tela um defeito na borda.
4. **Cobrir**: outra cena curta, um detalhe ou um texto em cima do meio segundo ruim.
5. **Refazer com outra semente**: quando a foto e o prompt estão bons e deu azar.
6. **Refazer a foto ou o prompt**: quando o mesmo defeito aparece duas vezes. Repetir sem mudar nada só gasta tempo.

| Defeito | O que mudar |
|---|---|
| Riu ou exagerou | foto com `NOT smiling, relaxed cheeks`; prompt com `quiet intensity`, sem palavras de emoção forte |
| Boca quase não mexe | tirar `softly` e `whisper`; foto de boca aberta; `articulating every word clearly` |
| Pessoa fantasma no fundo | plano mais fechado, fundo desfocado, `completely alone, no other people` |
| Mão estranha | mãos paradas ou fora do quadro; já segurando o objeto na foto |
| Ficou parado | um verbo de movimento claro, e câmera `slow push-in` |
| Mudou de rosto | rosto maior na foto, ficha repetida no prompt, cena mais curta |

O take novo ganha outro nome (`c07_v2.mp4`, `c07_v1s.mp4`); guarde o antigo até a entrega. Troque o `"aprovado"` e faça a prévia de novo.

Avise a pessoa do que ficou no limite, com o minuto e em palavras dela: "aos 0:34 aparece um fio por menos de um segundo".
