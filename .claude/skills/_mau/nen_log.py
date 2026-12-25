"""Đường cong Log + không gian màu các hãng → Rec.709. Công thức theo tài liệu hãng, đã đối chiếu thư viện colour-science (kiem_tra.py).
Đầu vào của giai_ma() là mã tín hiệu 0..1 trên thang 10 bit ĐẦY ĐỦ (mã/1023), ra ánh sáng tuyến tính, xám 18 % = 0,18."""
import numpy as np
D65 = (0.3127, 0.3290)
GAMUT = {  # (R, G, B) xy
    "rec709": ((.64, .33), (.30, .60), (.15, .06)), "rec2020": ((.708, .292), (.170, .797), (.131, .046)),
    "sgamut3cine": ((.766, .275), (.225, .800), (.089, -.087)), "sgamut3": ((.730, .280), (.140, .855), (.100, -.050)),
    "cinemagamut": ((.740, .270), (.170, 1.140), (.080, -.100)), "vgamut": ((.730, .280), (.165, .840), (.100, -.030)),
    "dgamut": ((.71, .31), (.21, .88), (.09, -.08)), "awg3": ((.6840, .3130), (.2210, .8480), (.0861, -.1020))}

def _rgb_xyz(g):
    P = np.array([[x / y, 1, (1 - x - y) / y] for x, y in GAMUT[g]]).T
    W = np.array([D65[0] / D65[1], 1, (1 - D65[0] - D65[1]) / D65[1]])
    return P * np.linalg.solve(P, W)

def ma_tran(tu, den="rec709"): return np.linalg.solve(_rgb_xyz(den), _rgb_xyz(tu))
def _p10(x): return np.power(10.0, x)

def _slog3(v):
    c = v * 1023
    return np.where(c >= 171.2102946929, _p10((c - 420) / 261.5) * .19 - .01, (c - 95) * .01125 / (171.2102946929 - 95))
def _slog2(v):
    y = (v * 1023 - 64) / 876
    return .9 * 219 / 155 * np.where(y >= .030001222851889303, _p10((y - .616596 - .03) / .432699) - .037584, (y - .030001222851889303) / 5)
def _vlog(v): return np.where(v < .181, (v - .125) / 5.6, _p10((v - .598206) / .241514) - .00873)
def _flog(v): return np.where(v < .100537775223865, (v - .092864) / 8.735631, _p10((v - .790453) / .344676) / .555556 - .009468 / .555556)
def _flog2(v): return np.where(v < .100686685370811, (v - .092864) / 8.799461, _p10((v - .384316) / .245281) / 5.555556 - .064829 / 5.555556)
def _nlog(v):
    c = v * 1023
    return np.where(c < 452, (np.maximum(c, 0) / 650) ** 3 - .0075, np.exp((c - 619) / 150))
def _dlog(v): return np.where(v <= .14, (v - .0929) / 6.025, (_p10(3.89616 * v - 2.27752) - .0108) / .9892)
def _applelog(v):
    r0, c, b, g, d = -.05641088, 47.28711236, .00964052, .08550479, .69336945
    pt = c * (.01 - r0) ** 2
    return np.where(v >= pt, np.exp2((v - d) / g) - b, np.where(v >= 0, np.sqrt(np.maximum(v, 0) / c) + r0, r0))
def _logc3(v):                                                          # EI 800
    a, b, c, d, e, f, cut = 5.555556, .052272, .247190, .385537, 5.367655, .092809, .010591
    return np.where(v > e * cut + f, (_p10((v - d) / c) - b) / a, (v - f) / e)
def _clog(v):
    y = (v * 1023 - 64) / 876
    return .9 * np.where(y < .0730597, -(_p10((.0730597 - y) / .529136) - 1) / 10.1596, (_p10((y - .0730597) / .529136) - 1) / 10.1596)
def _clog2(v):
    y = (v * 1023 - 64) / 876
    return .9 * np.where(y < .035388128, -(_p10((.035388128 - y) / .281863093) - 1) / 87.09937546, (_p10((y - .035388128) / .281863093) - 1) / 87.09937546)
def _clog3(v):
    y = (v * 1023 - 64) / 876
    return .9 * np.where(y < .04076162, -(_p10((.07623209 - y) / .42889912) - 1) / 14.98325,
                         np.where(y <= .105357102, (y - .073059361) / 2.3069815, (_p10((y - .069886632) / .42889912) - 1) / 14.98325))
def _hlg(v):                                                            # tín hiệu thường; trắng khuếch tán 75 % → 0,9
    y = np.clip((v * 1023 - 64) / 876, 0, 1.09)
    a, b, c = .17883277, .28466892, .55991073
    return np.where(y <= .5, y * y / 3, (np.exp((y - c) / a) + b) / 12) * (.9 / .26496256)

PROFILE = {  # tên: (hàm giải mã, gamut mặc định, tên hiển thị)
    "slog3": (_slog3, "sgamut3cine", "Sony S-Log3"), "slog2": (_slog2, "sgamut3", "Sony S-Log2"),
    "vlog": (_vlog, "vgamut", "Panasonic V-Log"), "flog": (_flog, "rec2020", "Fujifilm F-Log"), "flog2": (_flog2, "rec2020", "Fujifilm F-Log2"),
    "nlog": (_nlog, "rec2020", "Nikon N-Log"), "dlog": (_dlog, "dgamut", "DJI D-Log"), "applelog": (_applelog, "rec2020", "Apple Log"),
    "logc3": (_logc3, "awg3", "ARRI LogC3 EI800"), "clog": (_clog, "cinemagamut", "Canon Log"), "clog2": (_clog2, "cinemagamut", "Canon Log 2"),
    "clog3": (_clog3, "cinemagamut", "Canon Log 3"), "hlg": (_hlg, "rec2020", "HLG (HDR iPhone/Sony)")}

def oetf709(x):
    x = np.maximum(x, 0); return np.where(x < .018, 4.5 * x, 1.099 * np.power(x, .45) - .099)

def sang_709(rgb, profile, gamut=None, ev=0.0, day_du=False, vai=.70):
    """rgb: tín hiệu đọc từ clip (đã giãn 64..940 → 0..1; day_du=True nếu file gắn thang đầy đủ) → Rec.709 đã nén vùng sáng mềm."""
    f, g, _ = PROFILE[profile]; g = gamut or g
    v = np.asarray(rgb, np.float64)
    ma = v if day_du else (v * 876 + 64) / 1023
    lin = f(ma) @ ma_tran(g).T * 2.0 ** ev
    A = np.maximum(lin.max(-1, keepdims=True), 1e-9); d = (A - lin) / A                       # màu ngoài Rec.709 (LED xanh tím, neon): ép mềm khoảng cách tới kênh lớn nhất,
    lin = np.where(lin.max(-1, keepdims=True) > 0, A * (1 - np.where(d > .80, .80 + .20 * (d - .80) / (.20 + d - .80), d)), 0)      # không dựa vào luma vì luma có thể âm → hoá đen
    dinh = float(np.max(f(np.array([1.0 if day_du else (1.09 * 876 + 64) / 1023])))) * 2.0 ** ev
    M = max(float(oetf709(np.array(dinh))), 1.05)
    c = oetf709(lin); s = (M - vai) / (1 - vai); u = np.clip((c - vai) / (M - vai), 0, 1)
    return np.where(c > vai, vai + (1 - vai) * s * u / (1 + (s - 1) * u), c)
