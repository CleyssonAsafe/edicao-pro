"""Caixas do rosto num video (YuNet, 2 por segundo). Imprime JSON {w, h, caixas: [[t, x, y, w, h, olho_y]]}.
Uso (python do editor-video, que tem cv2): .venv/bin/python3 rosto_medio.py <video.mp4>"""
import json, os, subprocess, sys
import cv2, numpy as np
SK = os.environ.get('EDITOR_VIDEO', os.path.expanduser('~/.claude/skills/editor-video'))
v = sys.argv[1]
W, H = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', v],
                               capture_output=True, text=True).stdout.strip().split(',')[:2])
s = 0.5; w, h = int(W * s), int(H * s)
det = cv2.FaceDetectorYN.create(f'{SK}/assets/models/face_detection_yunet_2023mar.onnx', '', (w, h), 0.6, 0.3, 50)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'fps=2,scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
cx, i = [], 0
while True:
    b = p.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    _, f = det.detect(np.frombuffer(b, np.uint8).reshape(h, w, 3))
    if f is not None and len(f):
        r = max(f, key=lambda r: r[2] * r[3])
        cx.append([round(i / 2, 2)] + [round(float(q) / s) for q in (r[0], r[1], r[2], r[3], (r[5] + r[7]) / 2)])
    i += 1
print(json.dumps({'w': W, 'h': H, 'caixas': cx}))
