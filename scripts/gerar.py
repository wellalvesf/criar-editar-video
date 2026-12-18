"""Gera o vídeo das cenas com o LTX, uma por vez (duas juntas travam o computador).

uso: python gerar.py <projeto> todas                      gera o que falta
     python gerar.py <projeto> c03 c08                    só essas
     python gerar.py <projeto> c03 --versao v2 --semente 77   refaz com outro resultado (a v1 fica guardada)
     python gerar.py <projeto> todas --teste              mostra os comandos sem gerar
Se já houver outra geração rodando, espera a vez. Saída: <projeto>/takes/<id>_<versao>.mp4, .json e .log
"""
import argparse, json, math, os, subprocess, sys, time
from pathlib import Path
from comum import WIN, ambiente, apple, base, ffmpeg, info, ler_projeto, nvidia, sair

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("projeto"); p.add_argument("cenas", nargs="+"); p.add_argument("--versao", default="v1"); p.add_argument("--semente", type=int, default=42)
p.add_argument("--modelo", help="Mac: outro pacote, ex.: dgrauet/ltx-2.3-mlx-q4"); p.add_argument("--teste", action="store_true"); p.add_argument("--programa", choices=["apple", "nvidia"])
a = p.parse_args(); raiz, proj = ler_projeto(a.projeto)
W, H = proj.get("geracao", [704, 1280] if proj.get("altura", 1080) > proj.get("largura", 1920) else [1280, 704])
FPS = 24  # o LTX foi treinado em 24; a montagem final pode usar outro valor
if W % 64 or H % 64: sair("geracao: largura e altura precisam ser múltiplos de 64 (ex.: 1280x704, 704x1280, 960x960)")
prog = a.programa or ("apple" if apple() else "nvidia" if nvidia() else None)
if not prog: sair("este computador não tem chip Apple nem placa NVIDIA: não dá para gerar cenas aqui. Veja as alternativas em references/gerar-cenas.md")
MAC = base() / "tools" / "ltx-2-mlx"; NV = base() / "tools" / "LTX-2"; M = base() / "models" / "ltx-2.5"

todas = {c["id"]: c for c in proj["cenas"]}
for i in a.cenas:
    if i != "todas" and i not in todas: sair(f"cena {i} não existe no projeto")
sel = [c for c in proj["cenas"] if c.get("prompt") and (c["id"] in a.cenas or ("todas" in a.cenas and not c.get("aprovado")))]
if not sel: sair("nada para gerar: as cenas escolhidas não têm prompt ou já estão aprovadas")
(raiz / "takes").mkdir(exist_ok=True); (raiz / "tmp").mkdir(exist_ok=True)

def comando(c, img, nf, som, out):
    pr = f"{c['prompt'].strip().rstrip('.')}. One single continuous shot with no cuts and no scene change, the same people and the same place from the first to the last frame."
    if proj.get("visual"): pr += f" {proj['visual'].strip().rstrip('.')}."
    tam = ["--height", H, "--width", W, "--num-frames", nf, "--frame-rate", FPS, "--seed", a.semente]
    if prog == "apple":
        exe = MAC / ".venv" / "bin" / "ltx-2-mlx"
        cmd = [exe, "a2v" if som else "generate", "--distilled", "-p", pr, *(["--audio", som] if som else []), "-i", img, "-H", H, "-W", W, "-f", nf,
               "--frame-rate", FPS, "--seed", a.semente, "--low-ram", *(["--model", a.modelo] if a.modelo else []), "-o", out]
        return cmd, None, exe
    py = NV / ".venv" / ("Scripts/python.exe" if WIN else "bin/python")
    com = ["--text-encoder-path", M / "text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors", "--video-vae-path", M / "vae/ltx-2.5-video-vae-conv-bf16.safetensors",
           "--audio-vae-path", M / "vae/ltx-2.5-audio-vae-bf16.safetensors", "--spatial-upsampler-path", M / "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
           *tam, "--image", img, "0", "1.0", "--quantization", "fp8-cast", "--offload", "cpu", "--prompt", pr, "--output-path", out]
    T = M / "diffusion_models"
    if som: cmd = [py, "-m", "ltx_pipelines.a2vid_two_stage", "--transformer-path", T / "ltx-2.5-22b-dev-transformer-bf16.safetensors",
                   "--distilled-lora", M / "loras/ltx-2.5-22b-distilled-lora-450-bf16.safetensors", "--audio-path", som, *com]
    else: cmd = [py, "-m", "ltx_pipelines.distilled", "--transformer-path", T / "ltx-2.5-22b-distilled-transformer-bf16.safetensors", *com]
    return cmd, NV, py

class Vez:
    """Trava do sistema: some sozinha se o processo morrer."""
    def __enter__(s):
        base().mkdir(parents=True, exist_ok=True); s.f = open(base() / ".gerando", "a+"); avisou = False
        while True:
            try:
                if WIN: import msvcrt; s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_NBLCK, 1)
                else: import fcntl; fcntl.flock(s.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return
            except OSError:
                if not avisou: print("outra geração está rodando; esperando a vez", flush=True); avisou = True
                time.sleep(15)
    def __exit__(s, *_): s.f.close()

falhas = []
for c in sel:
    out = raiz / "takes" / f"{c['id']}_{a.versao}.mp4"; meta = out.with_suffix(".json")
    if out.exists() and meta.exists(): print(f"[pula] {out.name} já existe"); continue
    if not c.get("imagem") or not (raiz / c["imagem"]).exists(): print(f"FALHA {c['id']}: falta a imagem inicial ({c.get('imagem')})"); falhas.append(c["id"]); continue
    img = raiz / "tmp" / f"{c['id']}_{W}x{H}.png"
    ffmpeg("-i", raiz / c["imagem"], "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}", "-frames:v", "1", img)
    d = {"id": c["id"], "programa": prog, "semente": a.semente}; som = None; dur = c["fim"] - c["inicio"] + 0.5
    if c.get("tipo") == "fala":  # a boca segue este som: use a voz isolada, sem instrumentos
        voz = proj.get("voz")
        if not voz or not (raiz / voz).exists(): print(f"FALHA {c['id']}: cena de fala precisa de \"voz\" no projeto (som só com a voz)"); falhas.append(c["id"]); continue
        ini = max(0.0, c["inicio"] - 0.3); dur = c["fim"] + 0.4 - ini; d["som_inicio"] = round(ini, 3)
    nf = 8 * math.ceil((math.ceil(dur * FPS) - 1) / 8) + 1  # o LTX só aceita 8k+1 quadros
    if nf > 257: print(f"aviso: {c['id']} tem {nf/FPS:.0f}s; acima de 8 s a imagem costuma se perder, prefira dividir em duas")
    if d.get("som_inicio") is not None:
        som = raiz / "tmp" / f"{c['id']}_voz.wav"
        ffmpeg("-ss", d["som_inicio"], "-i", raiz / voz, "-af", "apad", "-t", f"{nf/FPS + 0.2:.3f}", "-ac", "2", "-ar", "48000", som)
    cmd, pasta, exe = comando(c, img, nf, som, out); cmd = [str(x) for x in cmd]
    if a.teste: print(f"\n# {c['id']} · {nf} quadros\n" + subprocess.list2cmdline(cmd)); continue
    if not exe.exists(): sair(f"o gerador não está instalado ({exe}). Rode: python instalar.py instalar --com gerar")
    with Vez():
        for tent in range(1, 4):
            print(f"== {c['id']} ({a.versao}) · {nf} quadros · {W}x{H} · {time.strftime('%H:%M')}" + (f" · tentativa {tent}" if tent > 1 else ""), flush=True); t = time.time()
            with open(out.with_suffix(".log"), "w", encoding="utf-8") as log: r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=pasta, env=ambiente())
            if r.returncode == 0 and out.exists(): break
            out.unlink(missing_ok=True); fim = out.with_suffix(".log").read_text(encoding="utf-8", errors="replace")[-600:]
            print(f"   não deu ({r.returncode}): {fim}", flush=True); time.sleep(20 if tent < 3 else 0)
        else: falhas.append(c["id"]); continue
    d.update(quadros=nf, minutos=round((time.time() - t) / 60, 1)); meta.write_text(json.dumps(d), encoding="utf-8")
    print(f"   OK em {d['minutos']} min -> {out}", flush=True)
print("TERMINOU" + (f" · falharam: {' '.join(falhas)}" if falhas else "")); sys.exit(1 if falhas else 0)
