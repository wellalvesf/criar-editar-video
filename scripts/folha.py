"""Folha de conferência: vários quadros do vídeo numa imagem só, para a IA olhar.

uso: python folha.py video.mp4 [--n 12] [--de 3.0] [--ate 6.0] [--recorte X,Y,LARG,ALT] [--colunas 4] [--saida folha.jpg]
--recorte amplia um pedaço (boca, mãos, celular); as medidas são em pixels do vídeo.
"""
import argparse, math
from pathlib import Path
from comum import ffmpeg, info, sair

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("video"); a.add_argument("--n", type=int, default=12); a.add_argument("--de", type=float, default=0.0)
a.add_argument("--ate", type=float); a.add_argument("--recorte"); a.add_argument("--colunas", type=int, default=4); a.add_argument("--saida")
a = a.parse_args()
i = info(a.video)
if "fps" not in i: sair("esse arquivo não tem imagem")
fps = i["fps"] or 24
q0 = int(a.de * fps); q1 = min(i["quadros"] - 1, int((a.ate if a.ate is not None else i["duracao"]) * fps))
if q1 < q0: sair("trecho vazio: confira --de e --ate")
n = max(1, min(a.n, q1 - q0 + 1))
qs = sorted({round(q0 + k * (q1 - q0) / max(1, n - 1)) for k in range(n)})
col = min(a.colunas, len(qs)); lin = math.ceil(len(qs) / col)
f = "select='" + "+".join(f"eq(n,{q})" for q in qs) + "'"
if a.recorte:
    x, y, w, h = a.recorte.split(","); f += f",crop={w}:{h}:{x}:{y}"
f += f",scale={1920 // col}:-2:flags=lanczos,tile={col}x{lin}"
out = Path(a.saida or Path(a.video).with_name(Path(a.video).stem + "_folha.jpg"))
ffmpeg("-i", a.video, "-vf", f, "-fps_mode", "passthrough", "-frames:v", "1", "-q:v", "3", out)
print(out.resolve()); print("ordem: esquerda para a direita, linha por linha")
for k in range(lin): print(f"linha {k+1}: " + " · ".join(f"q{q} {q/fps:.2f}s" for q in qs[k*col:(k+1)*col]))
