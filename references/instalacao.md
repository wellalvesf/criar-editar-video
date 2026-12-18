# Instalação

Precisa de Python 3.9 ou mais novo para rodar os scripts. O Mac traz o `python3` junto das ferramentas de linha de comando
(`xcode-select --install`). No Windows: `winget install Python.Python.3.12`.

```
python3 scripts/instalar.py verificar
python3 scripts/instalar.py instalar --com basico,audio --pasta /Volumes/MeuSSD/video-ia        # só mostra o plano
python3 scripts/instalar.py instalar --com basico,audio --pasta /Volumes/MeuSSD/video-ia --sim  # instala
```

A pasta fica guardada em `~/.criar-editar-video.json`; a variável `VIDEO_IA_HOME` tem prioridade sobre ela. Rodar de novo continua de onde parou.

Antes de um download grande, pergunte se a internet é Wi-Fi ou do celular: só o pacote de gerar cenas come um plano de dados inteiro. Os modelos de áudio
baixam na primeira vez que são usados, sem barra de progresso.

## O que é cada coisa

| Pacote | Programas | Baixa | Para quê |
|---|---|---|---|
| `basico` | FFmpeg 5.1+, Node.js 22.19+, uv, Git, HyperFrames | ~1 GB | cortar, montar, legendar, renderizar |
| `audio` | Demucs, Whisper (faster-whisper) | ~5 GB com os modelos | separar voz, transcrever |
| `gerar` no Mac | ltx-2-mlx, LTX-2.3 q8, Gemma 3 12B | ~39 GB | criar cenas |
| `gerar` na NVIDIA | LTX-2 oficial, LTX-2.5 | ~80 GB | criar cenas |
| `fala` (só NVIDIA) | LTX-2.5 completo e LoRA | +51 GB | boca no ritmo da voz |

Instale só o que o pedido usa. Quem vai apenas editar gravação não precisa do `gerar`.

Modelos e ambientes de Python vão para a `--pasta`. FFmpeg, Node, uv, Git, o cache do npm e o navegador do HyperFrames vão para o lugar padrão do
sistema (cerca de 1 GB); avise quem pediu tudo num disco externo.

## Que computador consegue

| Computador | Editar | Gerar cenas |
|---|---|---|
| Mac com chip Apple, 24 GB ou mais | sim | sim, testado num M4 Pro de 24 GB |
| Mac com chip Apple, 16 GB | sim | no limite; tente `gerar.py ... --modelo dgrauet/ltx-2.3-mlx-q4` e cenas menores |
| Mac Intel, PC sem NVIDIA | sim | não |
| PC com NVIDIA | sim | depende da memória de vídeo; os comandos seguem a documentação oficial, mas **não foram testados por quem fez esta skill** |

Na NVIDIA, gere primeiro uma cena de 2 segundos. Faltou memória de vídeo: o caminho mais leve é o
[ComfyUI](https://www.comfy.org/download) com os modelos compactos (int8 ou nvfp4) do LTX-2.5. Gere lá, salve em `takes/` e siga o resto normalmente.
O modelo da NVIDIA exige aceitar os termos em https://huggingface.co/Lightricks/LTX-2.5 e entrar com `uvx --from huggingface_hub hf auth login`
(quem digita a senha ou o token é a pessoa).

Sem computador que gere: use fotos com zoom lento, gravações da pessoa, ou um serviço pago se ela quiser, com o ok dela antes.

## Licenças

FFmpeg, Demucs, Whisper, HyperFrames (Apache 2.0) e ltx-2-mlx (MIT) são abertos. Os modelos LTX têm licença própria: uso comercial sem custo
para quem fatura menos de 10 milhões de dólares por ano; acima disso é preciso contrato com a Lightricks. Ela também pode exigir avisar que o conteúdo é de IA
onde a lei pede. Confira o texto atual na página do modelo. YouTube, Instagram e TikTok têm regras próprias para marcar conteúdo realista feito com IA.

## Instalar a skill em cada IA

| Onde | Como |
|---|---|
| Claude Code | pasta `criar-editar-video` em `~/.claude/skills/` |
| Claude no navegador ou no app | enviar o `.zip` na área de Skills das configurações (precisa de execução de código ligada) |
| Codex e app do ChatGPT no computador | pasta em `~/.agents/skills/` |
| ChatGPT no navegador | não aceita skill solta; abra uma conversa, envie o `.zip` e peça "leia o SKILL.md e siga" |
| Gemini CLI, Cursor e outros | mesma ideia: deixe a pasta no computador e peça "leia `<pasta>/SKILL.md` e siga" |

## Deu errado

- **`npx` demora na primeira vez**: está baixando. Precisa de internet também para renderizar (a biblioteca de animação vem da rede).
- **Mac: erro de GPU (timeout, command buffer) no começo de uma cena**: acontece quando outra coisa usa a placa. O `gerar.py` tenta 3 vezes. Não renderize junto com o início de uma cena.
- **Tudo travou**: duas tarefas pesadas juntas enchem a memória. Uma por vez.
- **O disco externo mudou de nome ou saiu**: o `verificar` mostra a pasta esperada.
