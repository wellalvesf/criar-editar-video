# Editar uma gravação

```
audio.py pausas bruto/fala.mp4 --min 0.4 --saida cortes.json     # acha os silêncios e lista o que manter
cortar.py cortes.json bruto/corte.mp4                            # corta e junta
audio.py transcrever bruto/corte.mp4 --saida palavras.json       # tempo de cada palavra, já no vídeo cortado
```

1. **Transcreva o bruto primeiro** quando houver erros ou várias tomadas. Leia a lista que o script imprime e ache frase repetida, começo
   errado e "deixa eu falar de novo". A última tentativa inteira costuma ser a boa.
2. **Edite o `cortes.json`**: `manter` é uma lista de `[de, ate]` em segundos. Apague o que sai. Trecho de outro arquivo:
   `{"fonte": "b.mp4", "de": 1.0, "ate": 3.0}`.
3. **Confira as emendas.** O fim da palavra é o que mais se perde: se cortou seco demais, aumente `--folga` (padrão 0,08 s) ou mexa no número.
   `--min 0.25` deixa acelerado, de Reels; 0,6 preserva a respiração de uma aula ou depoimento.
4. **Transcreva de novo depois de cortar**: a legenda precisa dos tempos do vídeo novo.
5. **Revise a legenda.** O Whisper erra nome próprio, marca e gíria: corrija a `palavra` no `palavras.json`, sem mexer nos tempos.

No `projeto.json`, a gravação entra como cena com `"video"`. Para dar ritmo, divida em várias cenas do mesmo arquivo, mudando `"de"`, e
intercale com imagem, tela ou cena gerada. Quando a voz precisa continuar por baixo de outra imagem, ponha o som da gravação inteira em
`"audio"` e `"som": false` nas cenas de vídeo.

**Horizontal para vertical**: `largura` 1080 e `altura` 1920 já preenchem a tela cortando os lados. `"foco": "35% 50%"` escolhe que parte
fica visível (0% é a esquerda). Olhe a folha para ver se o rosto não saiu.

**Cuidados**
- Texto e legenda longe da borda: nas redes, os botões cobrem perto de 15% embaixo, 10% em cima e a faixa da direita.
- Nada em cima dos olhos nem da boca.
- Trilha embaixo da fala: `"volume"` entre 0.06 e 0.12. Ouça com fone ou compare o volume que o `render.py` mostra.
- Os três primeiros segundos decidem se a pessoa continua: comece na frase mais forte, não no "oi, tudo bem".
