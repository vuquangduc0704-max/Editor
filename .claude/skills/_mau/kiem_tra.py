"""Đối chiếu công thức Log với colour-science (chỉ cần khi sửa nen_log.py): pip install colour-science rồi python kiem_tra.py"""
import numpy as np, colour, nen_log as N
x = np.concatenate([np.linspace(0, .02, 40), np.geomspace(.02, 6, 200)])
L = colour.models
CAP = {"slog3": L.log_encoding_SLog3, "slog2": L.log_encoding_SLog2, "vlog": L.log_encoding_VLog, "flog": L.log_encoding_FLog, "flog2": L.log_encoding_FLog2,
       "nlog": L.log_encoding_NLog, "dlog": L.log_encoding_DJIDLog, "applelog": L.log_encoding_AppleLogProfile, "logc3": L.log_encoding_ARRILogC3,
       "clog": L.log_encoding_CanonLog, "clog2": L.log_encoding_CanonLog2, "clog3": L.log_encoding_CanonLog3}
hong = 0
for k, f in CAP.items():
    try: v = np.asarray(f(x)); r = N.PROFILE[k][0](v)
    except Exception as e: print(k, "LỖI", e); hong += 1; continue
    ok = (v <= 1.0); ev = np.abs(np.log2((r[ok] + .01) / (x[ok] + .01))).max(); hong += ev > .01
    print(f"{k:9s} lệch lớn nhất {ev:.5f} EV  xám18={float(f(.18)):.4f}", "OK" if ev <= .01 else "SAI")
G = {"rec2020": "ITU-R BT.2020", "sgamut3cine": "S-Gamut3.Cine", "sgamut3": "S-Gamut3", "cinemagamut": "Cinema Gamut", "vgamut": "V-Gamut", "dgamut": "DJI D-Gamut", "awg3": "ARRI Wide Gamut 3"}
for k, n in G.items():
    d = np.abs(np.array(N.GAMUT[k]) - colour.RGB_COLOURSPACES[n].primaries).max(); hong += d > 1e-3
    print(f"{k:12s} lệch toạ độ {d:.5f}", "OK" if d <= 1e-3 else "SAI")
raise SystemExit(int(hong > 0))
