"""Verifica o computador e instala o que falta.

uso: python instalar.py verificar
     python instalar.py instalar --com basico [--pasta /caminho/video-ia]       mostra o plano e os tamanhos, sem instalar
     python instalar.py instalar --com basico,audio,gerar --pasta X --sim       instala
Pacotes:
  basico  FFmpeg, Node.js, uv, Git e HyperFrames: cortar, montar, legendar, renderizar
  audio   Demucs (separa a voz) e Whisper (transcreve com o tempo das palavras)
  gerar   LTX: cria cenas de vídeo a partir de fotos. Só em Mac com chip Apple ou PC com placa NVIDIA
  fala    só NVIDIA: arquivos a mais para cenas cantadas ou faladas (no Mac já vem no "gerar")
Modelos e ambientes vão para a --pasta (pode ser um SSD externo). Programas do sistema vão para o lugar padrão deles.
"""
import argparse, json, os, platform, re, shutil, subprocess
from pathlib import Path
from comum import CONFIG, HYPERFRAMES, WIN, achar, ambiente, apple, base, nvidia, py_venv, sair

SO = platform.system()
PROG = {"ffmpeg": ("ffmpeg", "Gyan.FFmpeg", "ffmpeg"), "node": ("node", "OpenJS.NodeJS.LTS", "nodejs"), "uv": ("uv", "astral-sh.uv", ""), "git": ("git", "Git.Git", "git")}
LTX_MAC, LTX_MAC_COMMIT = "https://github.com/dgrauet/ltx-2-mlx.git", "fb838fbdde30b8f93b6bdf27099528946181c524"  # versão testada
Q8 = ["*.json", "audio_vae.safetensors", "connector.safetensors", "spatial_upscaler_x2_v1_1.safetensors", "transformer-distilled-1.1.safetensors", "vae_*.safetensors", "vocoder.safetensors"]
NV = {"gerar": ["diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors", "text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors", "vae/ltx-2.5-video-vae-conv-bf16.safetensors",
                "vae/ltx-2.5-audio-vae-bf16.safetensors", "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"],
      "fala": ["diffusion_models/ltx-2.5-22b-dev-transformer-bf16.safetensors", "loras/ltx-2.5-22b-distilled-lora-450-bf16.safetensors"]}

def versao(prog, *arg):
    if not achar(prog): return None
    t = subprocess.run([achar(prog), *arg], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace").stdout
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", t); return tuple(int(x or 0) for x in m.groups()) if m else (0, 0, 0)

def memoria():
    try:
        if SO == "Darwin": return round(int(subprocess.check_output(["sysctl", "-n", "hw.memsize"])) / 2**30)
        if WIN: return round(int(subprocess.check_output(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"], text=True)) / 2**30)
        return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30)
    except Exception: return 0

def existente(p):
    while not p.exists() and p != p.parent: p = p.parent
    return p

def problemas():
    f = {}
    for n, arg, mi in (("ffmpeg", "-version", (5, 1, 0)), ("node", "--version", (22, 19, 0)), ("uv", "--version", (0, 4, 0)), ("git", "--version", (2, 0, 0))):
        v = versao(n, arg)
        if v is None: f[n] = "não instalado"
        elif v < mi and v != (0, 0, 0): f[n] = f"versão {'.'.join(map(str, v))}, precisa da {'.'.join(map(str, mi))} ou mais nova"
    return f

def ltx_ok():
    b = base() / "tools"
    if apple(): return (b / "ltx-2-mlx/.venv/bin/ltx-2-mlx").exists()
    return py_venv(b / "LTX-2" / ".venv").exists() and all((base() / "models/ltx-2.5" / x).exists() for x in NV["gerar"])

def verificar():
    f, g, mem, b = problemas(), nvidia(), memoria(), base(); livre = shutil.disk_usage(existente(b)).free / 1e9
    print(f"Computador: {SO} {platform.machine()} · {mem} GB de memória · placa NVIDIA: {f'{g[0]} ({g[1]} GB)' if g else 'não'}")
    print(f"Pasta dos modelos: {b} · {livre:.0f} GB livres" + ("" if b.exists() else "  (ainda não existe; se for um disco externo, confira se está conectado)"))
    for n in PROG: print(f"  {'FALTA' if n in f else 'ok   '} {n}" + (f": {f[n]}" if n in f else ""))
    audio = py_venv(b / "tools/audio-venv").exists(); print(f"  {'ok   ' if audio else 'FALTA'} pacote audio (Demucs e Whisper)")
    if apple(): pode = "sim, pelo chip Apple" if mem >= 24 else "sim, mas devagar e no limite da memória" if mem >= 16 else "não: precisa de 16 GB de memória ou mais"
    elif g: pode = "provavelmente sim, pela placa NVIDIA" if g[1] >= 16 else "incerto: pouca memória de vídeo, teste com uma cena curta" if g[1] >= 12 else "não: precisa de 12 GB de memória de vídeo ou mais"
    else: pode = "não: precisa de Mac com chip Apple ou placa NVIDIA"
    print(f"  {'ok   ' if ltx_ok() else 'FALTA'} pacote gerar (LTX) · este computador consegue gerar cenas? {pode}")
    print("\nPRONTO PARA: " + (", ".join(x for x, s in (("editar e renderizar", not f), ("transcrever e separar voz", audio and not f), ("gerar cenas", ltx_ok() and not f)) if s) or "nada ainda; instale o pacote basico"))

def plano(com):
    """Lista de (descrição, GB, função)."""
    P, b, f = [], base(), problemas(); T = b / "tools"; E = ambiente
    def sh(*c, **k):
        c = [str(x) for x in c]; print("  $ " + subprocess.list2cmdline(c), flush=True)
        if subprocess.run([achar(c[0]) or c[0], *c[1:]], env={**E(), **k.pop("env", {})}, **k).returncode: sair("esse passo falhou; corrija e rode de novo (o que já foi feito não se repete)")
    if "basico" in com:
        for n in f:
            br, wg, ap = PROG[n]
            if SO == "Darwin":
                if not achar("brew"): sair("instale primeiro o Homebrew (https://brew.sh) e rode de novo")
                P.append((f"{n} (Homebrew, no disco do sistema)", .2, lambda br=br: sh("brew", "upgrade" if versao(br, "--version") else "install", br)))
            elif WIN: P.append((f"{n} (winget, no disco do sistema)", .2, lambda wg=wg: sh("winget", "install", "-e", "--id", wg, "--accept-source-agreements", "--accept-package-agreements")))
            else: print(f"No Linux, instale você mesmo o {n} ({f[n]}): " + {"uv": "https://docs.astral.sh/uv/getting-started/installation/", "node": "https://nodejs.org (22.19 ou mais novo)"}.get(n, f"sudo apt install {ap}"))
        P.append((f"HyperFrames {HYPERFRAMES} e o navegador que ele usa", .4, lambda: sh("npx", "--yes", f"hyperframes@{HYPERFRAMES}", "browser", "ensure")))
    if "audio" in com:
        v = T / "audio-venv"
        def f_audio():
            if not py_venv(v).exists(): sh("uv", "venv", "--python", "3.11", v)
            sh("uv", "pip", "install", "--python", py_venv(v), "torch==2.5.1", "torchaudio==2.5.1", "demucs==4.1.0", "soundfile", "faster-whisper")
        P.append(("Demucs e Whisper (os modelos baixam no primeiro uso, mais uns 3,5 GB)", 1.5, f_audio))
    if "gerar" in com or "fala" in com:
        if apple():
            d = T / "ltx-2-mlx"
            def f_mac():
                if not d.exists(): sh("git", "clone", LTX_MAC, d); sh("git", "-C", d, "checkout", "-q", LTX_MAC_COMMIT)
                sh("uv", "sync", "--all-extras", cwd=d)
                cod = f"from huggingface_hub import snapshot_download as s; s('dgrauet/ltx-2.3-mlx-q8', allow_patterns={Q8!r}); s('mlx-community/gemma-3-12b-it-4bit')"
                sh(d / ".venv/bin/python", "-c", cod, env={"HF_HUB_OFFLINE": "0"})
            P.append(("LTX-2.3 para chip Apple, com os modelos", 39, f_mac))
        elif nvidia():
            d, m = T / "LTX-2", b / "models/ltx-2.5"; arq = [x for k in ("gerar", "fala") if k in com for x in NV[k]]
            def f_nv():
                if not d.exists(): sh("git", "clone", "https://github.com/Lightricks/LTX-2.git", d)
                sh("uv", "sync", cwd=d)
                print("  Se pedir permissão (erro 401/403): aceite os termos em https://huggingface.co/Lightricks/LTX-2.5 e rode: uvx --from huggingface_hub hf auth login")
                sh("uvx", "--from", "huggingface_hub", "hf", "download", "Lightricks/LTX-2.5", *arq, "--local-dir", m)
            P.append(("LTX-2.5 para placa NVIDIA, com os modelos", (72 if "gerar" in com else 0) + (51 if "fala" in com else 0) + 8, f_nv))
        else: sair("este computador não gera cenas (precisa de chip Apple ou placa NVIDIA). Instale só basico,audio")
    return P

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("acao", choices=["verificar", "instalar"])
    p.add_argument("--com", default="basico"); p.add_argument("--pasta"); p.add_argument("--sim", action="store_true"); a = p.parse_args()
    if a.acao == "verificar": verificar(); raise SystemExit
    com = {x.strip() for x in a.com.split(",")}
    if com - {"basico", "audio", "gerar", "fala"}: sair("pacotes: basico, audio, gerar, fala")
    if a.pasta: os.environ["VIDEO_IA_HOME"] = str(Path(a.pasta).expanduser().resolve())
    P = plano(com); gb = sum(x[1] for x in P); livre = shutil.disk_usage(existente(base())).free / 1e9
    print(f"Pasta: {base()} ({livre:.0f} GB livres)\nVai instalar, baixando até {gb:.0f} GB:"); [print(f"  - {n} (~{g:g} GB)") for n, g, _ in P]
    if not a.sim: print("\nNada foi instalado. Confirme com a pessoa a pasta e o tamanho e rode de novo com --sim"); raise SystemExit
    if livre < gb * 1.15: sair("não há espaço suficiente nessa pasta")
    (base() / "tools").mkdir(parents=True, exist_ok=True); CONFIG.write_text(json.dumps({"base": str(base())}), encoding="utf-8")
    for n, _, f in P: print(f"\n== {n}", flush=True); f()
    print(); verificar()
