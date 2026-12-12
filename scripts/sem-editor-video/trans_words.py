import sys, json, subprocess, os, mlx_whisper
for f in sys.argv[1:]:
    wav = f.replace(".mp4", "_16k.wav")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f,"-ac","1","-ar","16000",wav],check=True)
    t = mlx_whisper.transcribe(wav, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="pt", word_timestamps=True, condition_on_previous_text=False)
    ws = [{"w":w["word"].strip(),"s":round(w["start"],2),"e":round(w["end"],2)} for s in t["segments"] for w in s.get("words",[])]
    json.dump(ws, open(f.replace(".mp4","_words.json"),"w"), ensure_ascii=False)
    # frases legiveis: quebra em pausa >=0.25
    out=[]; cur=[ws[0]]
    for a,b in zip(ws,ws[1:]):
        if b["s"]-a["e"]>=0.25: out.append(cur); cur=[b]
        else: cur.append(b)
    out.append(cur)
    print("=====",f)
    for c in out: print(f'{c[0]["s"]:6.2f}-{c[-1]["e"]:6.2f} {" ".join(x["w"] for x in c)}')
