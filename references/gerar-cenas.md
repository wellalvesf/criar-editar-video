# Gerar cenas com IA

O vídeo nasce de uma **foto inicial** mais um **prompt de movimento**. A foto decide quase tudo: rosto, roupa, luz, expressão, mãos. Defeito na foto
vira defeito na cena, e refazer a foto leva segundos, enquanto refazer a cena leva uns 20 minutos. Capriche e confira a foto antes.

## 1. Personagem e fotos

1. Crie de 1 a 3 **fotos de referência** de cada personagem (rosto de frente, três quartos, corpo) e mostre à pessoa antes de seguir.
2. Escreva uma **ficha fixa** de cada um: cabelo, marcas do rosto, roupa por parte da história, objetos. Repita o mesmo texto em todas as cenas.
3. Faça a foto de cada cena **anexando as referências**, no formato do vídeo.

Quem faz as fotos, conforme o que houver:
- **ChatGPT e Codex** têm gerador de imagem próprio. Outro agente pode chamar o Codex se a pessoa tiver instalado e logado (gasta o plano dela):
  `codex exec --skip-git-repo-check -s workspace-write -C <projeto>/imagens "<pedido>. Save the image as c01.png in the current directory." -i ref1.png ref2.png < /dev/null`
- **Claude** não gera fotos sozinho: use o Codex como acima, ou escreva os prompts para a pessoa gerar onde preferir e salvar em `imagens/`.
- Foto real ou print que a pessoa tenha também serve.

Pedido de foto que funciona (em inglês rende mais):

> Create ONE photorealistic image, landscape 16:9. Still frame from a film shot on 35mm, natural skin texture, shallow depth of field, no text, no logos,
> no watermark, correct anatomy, hands with five fingers, head and body naturally aligned. [NOME] is the fictional person in the attached references: keep
> EXACTLY the same face, hair and [marcas]. SCENE: [plano, lugar, hora, luz, roupa, o que faz, para onde olha, expressão].

Abra cada foto e confira: dedos, pescoço e cabeça, para onde olha, roupa certa para aquele momento, gente sobrando, texto inventado, tela de celular vazia.

## 2. O prompt de movimento

Escreva em inglês, nesta ordem: **plano e lugar → quem é → o que faz (uma ação só) → expressão → câmera**.

> Medium shot in a dark bedroom at night, a young man with short curly black hair in a white t-shirt sits on the edge of the bed and slowly looks up from
> his phone, tired eyes, mouth closed, only subtle natural movements, nobody enters or leaves the frame, static camera

- **Uma ação por cena.** Duas em 4 segundos saem atropeladas ou pela metade.
- Diga o que **não** muda: `mouth closed`, `static camera`, `he is completely alone`, `he never turns around`.
- Emoção forte exagera. Prefira `subtle`, `quiet`, `restrained`.
- `"visual"` do projeto vai para todas as cenas e mantém a unidade.
- O `gerar.py` já acrescenta "uma tomada só, sem cortes".

Armadilhas conhecidas: janela de ônibus, vitrine e multidão ao fundo criam pessoas fantasmas (feche o plano); mão pegando objeto multiplica dedos (mostre a mão
já segurando); abraço e contato entre duas pessoas trocam braços (comece já abraçados); texto e tela saem ilegíveis (faça em HTML, na montagem).

## 3. Gerar

```
gerar.py <projeto> c01                              # comece por UMA cena, para aprovar o estilo e medir o tempo
gerar.py <projeto> todas                            # o resto, em segundo plano
gerar.py <projeto> c07 --versao v2 --semente 77     # refazer; entra na fila se já houver outra rodando
```

- Cenas de 3 a 5 segundos. O script arredonda a quantidade de quadros que o LTX aceita e gera uma folga.
- Tamanho padrão: 1280x704, ou 704x1280 na vertical. `"geracao": [960, 960]` muda. A entrega é ampliada depois.
- Uma geração por vez, sempre. Não deixe o computador dormir: no Mac, `caffeinate -ims python3 .../gerar.py ...`.
- Só depois de conferir (`references/revisar-e-consertar.md`), escreva `"aprovado": "c01_v1.mp4"` na cena.
- Enquanto não há take aprovado, a montagem usa a foto com zoom lento, então dá para ver a prévia inteira desde o começo.
