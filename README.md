# Criar e editar vídeo com IA

Uma skill que ensina a sua IA a **criar e editar vídeos no seu computador**, com programas gratuitos. Funciona no Claude Code, no Codex, no app do ChatGPT para
computador e em qualquer outra IA que rode comandos na sua máquina.

Você pede com suas palavras e ela cuida do resto:

- "Corta as pausas deste vídeo e põe legenda"
- "Cria um anúncio vertical de 20 segundos com estas fotos do meu produto"
- "Faz um videoclipe desta música, com um personagem cantando"
- "Anima esta foto"

## O que ela faz

- Corta silêncios e erros, junta trechos, legenda, põe títulos, trilha e efeitos, na vertical ou na horizontal
- Cria cenas de vídeo a partir de fotos, com personagem que fala ou canta no ritmo do áudio
- Separa a voz da música e transcreve com o tempo de cada palavra
- Confere o próprio trabalho: olha os quadros, procura defeito, imagem parada, tela preta e volume errado
- Verifica o seu computador e instala o que falta, avisando antes o tamanho e a pasta

## Instalar

**Claude Code**

```
git clone https://github.com/wellalvesf/criar-editar-video ~/.claude/skills/criar-editar-video
```

**Codex e app do ChatGPT no computador**

```
git clone https://github.com/wellalvesf/criar-editar-video ~/.agents/skills/criar-editar-video
```

**Sem usar o terminal**: baixe o `criar-editar-video.zip` em [Releases](https://github.com/wellalvesf/criar-editar-video/releases/latest), descompacte e coloque a pasta num dos lugares acima.

**Claude no navegador**: envie esse mesmo `.zip` na área de Skills das configurações.

**Outra IA**: deixe a pasta onde quiser e diga "leia o SKILL.md desta pasta e siga".

Depois, abra uma conversa nova e peça:

> Use a skill criar-editar-video. Verifique meu computador e me diga o que falta instalar para editar vídeos.

## O que o computador precisa

| | Editar (cortar, legendar, montar) | Criar cenas com IA |
|---|---|---|
| Mac com chip Apple | sim | sim; 24 GB de memória é o ideal |
| PC com placa NVIDIA | sim | deve funcionar, mas ainda **não foi testado** |
| Outros computadores | sim | não |

- **Espaço**: de 1 a 6 GB para editar; de 40 a 130 GB para criar cenas. Pode ser num SSD externo.
- **Tempo**: cada cena de 4 segundos leva de 16 a 20 minutos num Mac M4 Pro.
- **No navegador**, Claude e ChatGPT ajudam no roteiro e no plano, mas não usam a placa do seu computador.

Testada no macOS. No Windows e no Linux, os comandos seguem a documentação oficial de cada programa. Achou um problema? Abra uma
[issue](https://github.com/wellalvesf/criar-editar-video/issues).

## Programas usados

[FFmpeg](https://ffmpeg.org) · [HyperFrames](https://github.com/heygen-com/hyperframes) · [LTX-2](https://github.com/Lightricks/LTX-2) ·
[ltx-2-mlx](https://github.com/dgrauet/ltx-2-mlx) · [Demucs](https://github.com/adefossez/demucs) · [Whisper](https://github.com/openai/whisper)

Eles não vêm dentro da skill: são baixados dos sites oficiais, cada um com a própria licença. Os modelos LTX são gratuitos para uso comercial de quem fatura menos de
10 milhões de dólares por ano.

## Licença

[MIT](LICENSE): use, mude e compartilhe, mantendo o crédito.
