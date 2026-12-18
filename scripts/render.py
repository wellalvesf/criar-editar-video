"""Monta, valida, renderiza e confere o vídeo.

uso: python render.py <projeto> [--de 0 --ate 30]     prévia rápida (<projeto>/previas)
     python render.py <projeto> --final               entrega (<projeto>/final)
     python render.py --conferir video.mp4            só confere um arquivo pronto
"""
import argparse, json, re, subprocess, sys, time
from pathlib import Path
from comum import HYPERFRAMES, ambiente, exigir, ffanalisa, info, ler_projeto, rodar, sair

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("projeto", nargs="?"); p.add_argument("--final", action="store_true")
p.add_argument("--de", type=float, default=0); p.add_argument("--ate", type=float); p.add_argument("--conferir"); p.add_argument("--trabalhadores", type=int, default=2)
a = p.parse_args(); AQUI = Path(__file__).resolve().parent

def conferir(arq, espera=None):
    i = info(arq); print(f"\nCONFERÊNCIA: {i['duracao']:.2f}s · {i.get('largura')}x{i.get('altura')} · {i.get('fps', 0):.2f} fps · {Path(arq).stat().st_size/1e6:.0f} MB"); ok = True
    if espera and abs(i["duracao"] - espera) > .25: print(f"  PROBLEMA: esperava {espera:.2f}s"); ok = False
    e = ffanalisa("-i", arq, "-vf", "freezedetect=n=-55dB:d=0.5,blackdetect=d=0.3:pix_th=0.06", *(["-af", "ebur128=peak=true:framelog=quiet"] if i["som"] else []))
    for x, d in re.findall(r"freeze_start: ([\d.]+)[\s\S]*?freeze_duration: ([\d.]+)", e): print(f"  imagem parada em {float(x):.2f}s por {float(d):.2f}s")
    for x, d in re.findall(r"black_start:([\d.]+).*?black_duration:([\d.]+)", e): print(f"  tela preta em {float(x):.2f}s por {float(d):.2f}s")
    if i["som"]:
        lufs = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", e); pico = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", e)
        if lufs: print(f"  volume {lufs[-1]} LUFS · pico {pico[-1] if pico else '?'} dBFS (redes sociais: perto de -14, pico até -1)")
    else: print("  sem som")
    r = subprocess.run([sys.executable, str(AQUI / "folha.py"), str(arq), "--n", "24", "--colunas", "6"], stdout=subprocess.PIPE, text=True, encoding="utf-8")
    print("  folha para olhar: " + (r.stdout.splitlines() or ["não saiu"])[0]); return ok

if a.conferir: sys.exit(0 if conferir(a.conferir) else 1)
if not a.projeto: sair("diga a pasta do projeto")
exigir("npx", "ffmpeg", "ffprobe"); raiz, proj = ler_projeto(a.projeto); ed = raiz / "edicao"; total = proj.get("duracao") or max(c["fim"] for c in proj["cenas"])
m = subprocess.run([sys.executable, str(AQUI / "montar.py"), str(raiz), *(["--final"] if a.final else [])], env=ambiente())
if m.returncode: sys.exit(m.returncode)
HF = ["npx", "--yes", f"hyperframes@{HYPERFRAMES}"]
ac = proj.get("acabamento", {"grain": .06, "vignette": .08})
if a.final and ac and any(c.get("aprovado") for c in proj["cenas"]):  # grão e vinheta leves disfarçam a limpeza excessiva das cenas de IA
    rodar([*HF, "media-treatment", "--selector", ".gerada", "--grading", json.dumps({"details": ac}), "--apply"], cwd=ed)
def achados(o):
    if isinstance(o, dict):
        if o.get("severity") == "error": yield f"{o.get('code')}: {o.get('message')}"
        for v in o.values(): yield from achados(v)
    elif isinstance(o, list):
        for v in o: yield from achados(v)
import shutil
r = subprocess.run([shutil.which("npx"), *HF[1:], "check", "--json"], cwd=ed, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", env=ambiente())
try: d = json.loads(r.stdout[r.stdout.index("{"):])
except ValueError: sair("a validação não respondeu:\n" + (r.stderr or r.stdout)[-1500:])
er = list(dict.fromkeys(achados(d)))
if er: sair("o projeto tem erros:\n- " + "\n- ".join(er[:10]))
trecho = a.de > 0 or a.ate is not None; ate = min(a.ate or total, total)
nome = re.sub(r'[\\/:*?"<>|]+', "-", proj.get("nome", raiz.name)); pasta = raiz / ("final" if a.final else "previas"); pasta.mkdir(exist_ok=True)
out = pasta / (nome + (f" - trecho {a.de:g}s a {ate:g}s" if trecho else "") + ("" if a.final else time.strftime(" - previa %d-%m %Hh%M")) + ".mp4"); t = time.time()
rodar([*HF, "render", "--fps", proj.get("fps", 24), "-w", a.trabalhadores, "-q", "delivery" if a.final else "draft", *(["--start", a.de, "--end", ate] if trecho else []), "-o", out], cwd=ed)
print(f"{out}\nrenderizado em {(time.time()-t)/60:.1f} min"); sys.exit(0 if conferir(out, ate - a.de) else 1)
