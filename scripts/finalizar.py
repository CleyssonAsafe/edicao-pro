#!/usr/bin/env python3
"""Acabamento final de qualquer video: volume em -14 LUFS (loudnorm em duas passadas, linear),
AAC 192k 48 kHz, video copiado sem reencode, rotacao zerada (celular grava com matriz -90 e o player gira)
e conferencia de buraco no audio (nenhum vao acima de 0,03 s).

Uso: python3 finalizar.py entrada.mp4 saida.mp4 [--envio]   (--envio gera tambem <saida>_envio.mp4 ~20 MB p/ WhatsApp)
"""
import json, re, subprocess, sys


def rodar(c):
    return subprocess.run(c, capture_output=True, text=True)


ent, sai = sys.argv[1], sys.argv[2]
r = rodar(['ffmpeg', '-hide_banner', '-i', ent, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
           '-f', 'null', '-'])
med = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)[-1])
af = ('loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:'
      f"measured_I={med['input_i']}:measured_TP={med['input_tp']}:measured_LRA={med['input_lra']}:"
      f"measured_thresh={med['input_thresh']}:offset={med['target_offset']},aresample=48000")
r = rodar(['ffmpeg', '-y', '-hide_banner', '-display_rotation', '0', '-i', ent, '-map', '0:v:0', '-map', '0:a:0',
           '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', sai])
if r.returncode:
    sys.exit(r.stderr[-1500:])

# conferencia
r = rodar(['ffmpeg', '-hide_banner', '-i', sai, '-af', 'ebur128', '-f', 'null', '-'])
lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1])
pk = rodar(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'packet=pts_time,duration_time',
            '-of', 'csv=p=0', sai]).stdout.split()
vao, fim = 0.0, None
for ln in pk:
    p = ln.split(',')
    if len(p) < 2 or p[0] in ('', 'N/A'):
        continue
    t, d = float(p[0]), float(p[1] or 0)
    if fim is not None:
        vao = max(vao, t - fim)
    fim = t + d
rot = rodar(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream_side_data=rotation',
             '-of', 'csv=p=0', sai]).stdout.strip()
ok = abs(lufs + 14) <= 1.0 and vao <= 0.03 and rot in ('', '0')
print(f'{"OK" if ok else "REVER"}  volume {lufs} LUFS · maior vao de audio {vao:.3f} s · rotacao {rot or 0}')

if '--envio' in sys.argv:
    env = sai.rsplit('.', 1)[0] + '_envio.mp4'
    rodar(['ffmpeg', '-y', '-i', sai, '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-maxrate', '7M',
           '-bufsize', '14M', '-c:a', 'copy', '-movflags', '+faststart', env])
    print('versao de envio:', env)
sys.exit(0 if ok else 1)
