#!/usr/bin/env python3
"""Junta o render do editor-video com a cor e o fecho da ficha do cliente, e ja faz o acabamento.

Uso: python3 montar_final.py <render.mp4> <saida.mp4> --ficha <cliente> --titulo 'Frase do fecho'
       [--linha 'Linha de apoio'] [--rodape '@perfil'] [--foto foto_9x16_com_grade.png] [--fecho-dur 4]
       [--sem-fecho] [--sem-grade] [--trilha musica.mp3 --trilha-db 23 --trilha-entra 2.9]
Passos: grade da ficha no video, fecho.py, fusao de 0,5 s pro fecho (voz some na fusao), trilha com duck
(mixar_trilha.py do editor-video) seguindo no fecho e, no fim, finalizar.py (-14 LUFS, rotacao 0, vao de audio,
versao de envio).
"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ficha as FI

AQUI = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('render'); ap.add_argument('saida')
ap.add_argument('--ficha', default='_casa'); ap.add_argument('--titulo', default='')
ap.add_argument('--linha', default=''); ap.add_argument('--rodape')
ap.add_argument('--foto'); ap.add_argument('--fecho-dur', type=float, default=4.0)
ap.add_argument('--sem-fecho', action='store_true'); ap.add_argument('--sem-grade', action='store_true')
ap.add_argument('--trilha', help='musica livre: entra com duck abaixo da voz e segue no fecho')
ap.add_argument('--trilha-db', default='23', help='dB abaixo da voz: fala 22 a 24, evento 8 a 12')
ap.add_argument('--trilha-entra', help='segundo em que a trilha entra (evento: na frase-chave)')
a = ap.parse_args()
if not a.sem_fecho and not a.titulo:
    sys.exit('falta --titulo do fecho (ou --sem-fecho)')

F = FI.carregar(a.ficha)
base = os.path.splitext(a.saida)[0]
temp = []
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.render],
                           capture_output=True, text=True).stdout)
grade = '' if a.sem_grade else open(FI.caminho(F['grade'])).read().strip() + ','
mov = base + '_mix.mov'; temp.append(mov)
if a.sem_fecho:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.render, '-filter_complex',
                    f'[0:v]{grade}fps=30,format=yuv420p,setsar=1[v]', '-map', '[v]', '-map', '0:a', '-c:v', 'libx264',
                    '-preset', 'slow', '-crf', '16', '-c:a', 'pcm_s16le', '-ar', '48000', mov], check=True)
else:
    fecho = base + '_fecho.mp4'; temp.append(fecho)
    cmd = [sys.executable, os.path.join(AQUI, 'fecho.py'), '--ficha', a.ficha, '--titulo', a.titulo,
           '--linha', a.linha, '--dur', str(a.fecho_dur), '--saida', fecho]
    if a.rodape is not None:
        cmd += ['--rodape', a.rodape]
    if a.foto:
        cmd += ['--foto', a.foto]
    subprocess.run(cmd, check=True)
    X = 0.5
    fc = (f'[0:v]{grade}fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];'
          f'[v0][v1]xfade=transition=fade:duration={X}:offset={dur - X:.3f}[v];'
          f'[0:a]afade=t=out:st={dur - X - 0.3:.3f}:d={X + 0.3},apad=pad_dur={a.fecho_dur}[a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.render, '-i', fecho, '-filter_complex', fc,
                    '-map', '[v]', '-map', '[a]', '-t', f'{dur - X + a.fecho_dur:.3f}', '-c:v', 'libx264',
                    '-preset', 'slow', '-crf', '16', '-c:a', 'pcm_s16le', '-ar', '48000', mov], check=True)
ent = mov
if a.trilha:
    sk = os.path.expanduser('~/.claude/skills/editor-video')
    uv = os.path.expanduser('~/.local/bin/uv')
    ent = base + '_trilha.mp4'; temp.append(ent)
    subprocess.run([uv, 'run', '--directory', sk, 'python', 'helpers/mixar_trilha.py', '--video', os.path.abspath(mov),
                    '--trilha', os.path.abspath(a.trilha), '--abaixo-da-voz', a.trilha_db, '--fade-fim', '1.5',
                    '--saida', os.path.abspath(ent)] + (['--entrada-em', a.trilha_entra] if a.trilha_entra else []),
                   check=True)
r = subprocess.run([sys.executable, os.path.join(AQUI, 'finalizar.py'), ent, a.saida, '--envio'])
for f in temp:
    if os.path.exists(f):
        os.remove(f)
sys.exit(r.returncode)
