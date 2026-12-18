"""Corta e junta trechos de um ou mais vídeos, sem mexer nos originais.

uso: python cortar.py cortes.json saida.mp4
cortes.json: {"fonte": "video.mp4", "manter": [[0.5, 4.2], [5.0, 9.1]]}
             um trecho pode vir de outro arquivo: {"fonte": "b.mp4", "de": 1.0, "ate": 3.0}
"""
import json, sys
from pathlib import Path
from comum import ffmpeg, info, rodar, sair
import re

if "-h" in sys.argv or "--help" in sys.argv: print(__doc__); sys.exit()
if len(sys.argv) != 3: sair(__doc__)
arq = Path(sys.argv[1]); d = json.loads(arq.read_text(encoding="utf-8")); out = Path(sys.argv[2])
def onde(f):
    f = Path(f); return f if f.is_absolute() else arq.resolve().parent / f
T = [(onde(t["fonte"]), t["de"], t["ate"]) if isinstance(t, dict) else (onde(d["fonte"]), t[0], t[1]) for t in d["manter"]]
if not T: sair("nenhum trecho para manter")
fontes = list(dict.fromkeys(t[0] for t in T)); I = {f: info(f) for f in fontes}
if out.resolve() in [f.resolve() for f in fontes]: sair("a saída não pode ser o próprio original")
ref = I[T[0][0]]; W, H, fps = ref["largura"] // 2 * 2, ref["altura"] // 2 * 2, round(ref["fps"], 3) or 30
g, rot = [], ""
for k, (f, a, b) in enumerate(T):
    b = min(b, I[f]["duracao"]); dur = b - a; n = fontes.index(f)
    if dur <= 0.04: sair(f"trecho {k+1} vazio: {a} a {b}")
    g.append(f"[{n}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[v{k}]")
    fd = min(0.012, dur / 4)  # entrada e saída de 12 ms tiram o estalo da emenda
    som = f"[{n}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{dur}" if I[f]["som"] else f"anullsrc=r=48000:cl=stereo,atrim=0:{dur}"
    g.append(f"{som},afade=t=in:d={fd},afade=t=out:st={dur - fd}:d={fd}[a{k}]"); rot += f"[v{k}][a{k}]"
g.append(f"{rot}concat=n={len(T)}:v=1:a=1[v][a]")
out.parent.mkdir(parents=True, exist_ok=True)
gf = out.with_suffix(".filtro.txt"); gf.write_text(";\n".join(g), encoding="utf-8")  # em arquivo: muitos cortes estouram o limite da linha de comando
ent = [x for f in fontes for x in ("-i", str(f))]
v = re.search(r"version n?(\d+)", rodar(["ffmpeg", "-version"]).stdout)  # o nome da opção mudou no FFmpeg 7
opc = "-filter_complex_script" if v and int(v[1]) < 7 else "-/filter_complex"
try: ffmpeg(*ent, opc, gf, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", "24", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out)
finally: gf.unlink()
print(out.resolve()); print(f"{len(T)} trechos · {info(out)['duracao']:.2f}s · {W}x{H} · {fps} fps")
