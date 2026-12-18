"""Funções usadas por todos os scripts. Só biblioteca padrão do Python (3.9+) e FFmpeg."""
import json, os, platform, re, shutil, subprocess, sys
from pathlib import Path

HYPERFRAMES = os.environ.get("HYPERFRAMES_VERSAO", "0.10.15")  # versão com que a skill foi testada
CONFIG = Path.home() / ".criar-editar-video.json"
WIN = os.name == "nt"
for _s in (sys.stdout, sys.stderr):  # o terminal do Windows nem sempre é UTF-8
    try: _s.reconfigure(encoding="utf-8")
    except Exception: pass

def sair(msg):
    print("ERRO: " + msg, file=sys.stderr); sys.exit(1)

def base():
    """Pasta onde ficam programas pesados e modelos: VIDEO_IA_HOME, ou a escolhida no instalar.py, ou ~/video-ia."""
    if os.environ.get("VIDEO_IA_HOME"): return Path(os.environ["VIDEO_IA_HOME"])
    if CONFIG.exists(): return Path(json.loads(CONFIG.read_text(encoding="utf-8"))["base"])
    return Path.home() / "video-ia"

def ambiente():
    """Variáveis que mantêm modelos e caches dentro da pasta base."""
    b, e = base(), dict(os.environ)
    if b.parent.exists():
        for k, v in {"HF_HOME": "hf-cache", "UV_CACHE_DIR": "uv-cache", "TORCH_HOME": "torch-cache"}.items():
            e.setdefault(k, str(b / v))
    e["PYTHONUTF8"] = "1"
    return e

def py_venv(pasta):
    return Path(pasta) / ("Scripts/python.exe" if WIN else "bin/python")

def achar(nome):
    return shutil.which(nome)

def exigir(*nomes):
    falta = [n for n in nomes if not achar(n)]
    if falta: sair("falta instalar: " + ", ".join(falta) + ". Rode: python instalar.py verificar")

def rodar(cmd, **kw):
    """Roda e para com a mensagem de erro do programa se falhar."""
    kw.setdefault("env", ambiente())
    cmd = [str(c) for c in cmd]
    if WIN and not cmd[0].lower().endswith(".exe"): cmd[0] = achar(cmd[0]) or cmd[0]  # npx é .cmd no Windows
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode: sair(f"{Path(cmd[0]).name} falhou ({r.returncode}):\n" + (r.stderr or r.stdout)[-2500:])
    return r

def ffmpeg(*args):
    exigir("ffmpeg", "ffprobe")
    return rodar(["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-y", *args])

def ffanalisa(*args):
    """FFmpeg sem gerar arquivo; devolve o que os filtros de medição escreveram."""
    exigir("ffmpeg")
    return rodar(["ffmpeg", "-hide_banner", "-nostats", *args, "-f", "null", "-"]).stderr

def info(arq):
    """Duração, tamanho, fps, quadros e se tem som."""
    if not Path(arq).exists(): sair(f"arquivo não encontrado: {arq}")
    exigir("ffprobe")
    d = json.loads(rodar(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", arq]).stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    out = {"duracao": float(d["format"].get("duration", 0) or 0), "som": any(s["codec_type"] == "audio" for s in d["streams"])}
    out["som_duracao"] = next((float(s.get("duration") or out["duracao"]) for s in d["streams"] if s["codec_type"] == "audio"), 0.0)
    if v:
        n, m = (v.get("avg_frame_rate") or "0/1").split("/")
        w, h = int(v["width"]), int(v["height"])
        giro = next((abs(int(x["rotation"])) for x in v.get("side_data_list", []) if "rotation" in x), 0)
        if giro in (90, 270): w, h = h, w  # vídeo de celular gravado em pé
        fps = float(n) / float(m) if float(m) else 0
        out.update(largura=w, altura=h, fps=fps, quadros=int(v.get("nb_frames") or 0) or round(out["duracao"] * fps))
    return out

def ler_projeto(caminho):
    p = Path(caminho).resolve()
    if p.is_dir(): p = p / "projeto.json"
    if not p.exists(): sair(f"projeto não encontrado: {p}")
    try: d = json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e: sair(f"projeto.json com erro de escrita: {e}")
    ids = [c.get("id") for c in d.get("cenas", [])]
    if not ids: sair("o projeto não tem cenas")
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"[A-Za-z0-9-]+", i or "") for i in ids):
        sair("cada cena precisa de um id único, só com letras, números e hífen")
    for c in d["cenas"]:
        if not (isinstance(c.get("inicio"), (int, float)) and isinstance(c.get("fim"), (int, float)) and 0 <= c["inicio"] < c["fim"]):
            sair(f"cena {c['id']}: inicio e fim em segundos, com fim maior que inicio")
    return p.parent, d

def apple():
    return platform.system() == "Darwin" and platform.machine() == "arm64"

def nvidia():
    """(nome, GB de memória de vídeo) ou None."""
    if not achar("nvidia-smi"): return None
    r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"], stdout=subprocess.PIPE, text=True)
    if r.returncode or not r.stdout.strip(): return None
    n, m = r.stdout.strip().splitlines()[0].rsplit(",", 1)
    return n.strip(), round(float(m) / 1024)
