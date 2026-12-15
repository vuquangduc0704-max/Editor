"""Liệt kê điểm chuyển cảnh trong ±: để mỗi cảnh thật nằm trọn trong một shot."""
import re, subprocess
src = open("hinh_that.py", encoding="utf8").read(); g = {}
import ast
ID = ast.literal_eval(re.search(r"ID = (\{.*?\})", src).group(1))
F=(0,0,1,1); 
for n, k, s, d, v in re.findall(r'"(\w+)": \("(\w\w)", ([\d.]+), ([\d.]+), ([\d.]+),', src):
    s, d, v = float(s), float(d), float(v); a = s - 1
    o = subprocess.run(["ffmpeg","-hide_banner","-ss",str(a),"-t",str(d+3.5),"-i",f"anh/vid/{ID[k]}.mp4","-vf","scale=320:-2,select='gt(scene,0.18)',showinfo","-an","-f","null","-"],capture_output=True,text=True,encoding="utf8",errors="ignore").stderr
    c = [round(a+float(x),2) for x in re.findall(r"pts_time:([\d.]+)", o)]
    print(f"{n:14} {s}-{s+d:.2f} cần {d/v:.2f}s | cắt: {c}")
