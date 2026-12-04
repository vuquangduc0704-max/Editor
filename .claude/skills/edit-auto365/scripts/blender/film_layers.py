"""Cảnh: CẤU TRÚC NHIỀU LỚP của phim cách nhiệt (exploded view) — các tấm mỏng bo góc xếp chồng, tách dần theo trục (ease),
tuỳ chọn ghép lại. Studio sáng, máy đứng yên hoặc tiến chậm. KHÔNG có chữ: ghi layers.json (toạ độ 2D từng lớp theo khung)
để e365/Pillow vẽ nhãn tiếng Việt + đường dẫn đúng chỗ.
args (JSON, tất cả tuỳ chọn):
  layers: [{"name": "Lớp chống trầy", "kind": "hardcoat|pet|ceramic|metal|adhesive|liner|red|dark",
            "color": "#RRGGBB", "opacity": 0–1, "rough": 0–1, "thickness": 0.018}, …]   # thứ tự TRÊN → DƯỚI (ngoài → trong)
  size: [1.6, 1.0] (m) · radius: 0.05 · gap: 0.22 (khoảng cách khi tách) · closed_gap: 0.004
  layout: "stack" (tấm nằm, tách theo chiều đứng) | "stand" (tấm đứng, tách theo chiều sâu)
  shift: 0.0 (lệch ngang mỗi lớp khi tách, m — để thấy mép từng lớp)
  yaw: -28 (độ, xoay khối quanh trục đứng cho góc 3/4) · tilt: 0 (độ, nghiêng khối)
  open: [0.10, 0.55] (tỉ lệ thời lượng bắt đầu/kết thúc tách) · close: null | [0.78, 0.98] (ghép lại) · stagger: 0.05
  cam: {"elev": 24, "dist": 7.0, "lens": 70, "fstop": 8, "dolly": 0.05, "shift_x": 0.08 (>0 = khối lệch trái, chừa chỗ nhãn bên phải), "shift_y": 0.0, "target_z": null}
  bg: "#EEEAE4" (màu nền vô cực) · world: 0.55 · key/fill/rim/top: hệ số đèn · exposure (qua _render.look/exposure)
  float: 0.32 (độ cao đáy khối khi ghép so với sàn) · flags: true (tấm đen hắt viền)"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix, Euler
import common as C

DEFAULT_LAYERS = [
    {"name": "Lớp phủ chống trầy", "kind": "hardcoat"},
    {"name": "Màng PET quang học", "kind": "pet"},
    {"name": "Lớp nano-ceramic", "kind": "ceramic"},
    {"name": "Keo dán", "kind": "adhesive"},
    {"name": "Màng lót bảo vệ", "kind": "liner"},
]

def main():
    A = C.args(); R = A.get("_render", {}); sc = C.reset()
    R.setdefault("exposure", A.get("exposure", 0.0))
    C.setup_render(R, sc)
    f0, f1 = R.get("frames", (1, 72)); N = f1 - f0
    layers = A.get("layers") or DEFAULT_LAYERS
    w, d = A.get("size", [1.6, 1.0]); rad = A.get("radius", 0.05)
    gap, cgap, shift = A.get("gap", 0.22), A.get("closed_gap", 0.004), A.get("shift", 0.0)
    layout = A.get("layout", "stack"); flt = A.get("float", 0.32)
    th = [float(L.get("thickness", 0.018)) for L in layers]; n = len(layers)

    # vị trí theo trục tách (local Z của khối): lớp 0 trên cùng; ghép = sát nhau, tách = cách đều `gap`, tâm giữ nguyên
    closed, z = [], 0.0
    for i in range(n - 1, -1, -1):
        closed.insert(0, z + th[i] / 2); z += th[i] + cgap
    cmid = z / 2; closed = [c - cmid for c in closed]
    opened = [((n - 1) / 2 - i) * gap for i in range(n)]
    lat = [((n - 1) / 2 - i) * shift for i in range(n)]
    half_open = (n - 1) / 2 * gap + max(th)

    rig = bpy.data.objects.new("Rig", None); C.link(rig)
    if layout == "stand":
        rig.location = (0, 0, flt + d / 2 + 0.02)
        rig.rotation_euler = Euler((math.radians(-(90 - A.get("tilt", 8))), 0, math.radians(A.get("yaw", -28))))   # lớp ngoài cùng hướng về máy
    else:
        rig.location = (0, 0, flt + half_open)
        rig.rotation_euler = Euler((math.radians(A.get("tilt", 0)), 0, math.radians(A.get("yaw", -28))))

    objs = []
    for i, L in enumerate(layers):
        o = C.slab(f"L{i}", w, d, th[i], rad)
        for m in C.mat_kind(f"M{i}", L.get("kind", "pet"), L.get("color"), L.get("opacity"), L.get("rough")): o.data.materials.append(m)
        o.parent = rig; o.location = (0, 0, closed[i]); objs.append(o)

    # hoạt cảnh: tách (ease, lệch nhịp nhẹ từ lớp ngoài vào), giữ, tuỳ chọn ghép lại
    op = A.get("open", [0.10, 0.55]); cl = A.get("close"); stg = A.get("stagger", 0.05)
    for i, o in enumerate(objs):
        s = stg * i
        a0 = f0 + round(N * (op[0] + s)); a1 = f0 + round(N * min(op[1] + s, 1.0))
        kf = [(f0, Vector((0, 0, closed[i]))), (a0, Vector((0, 0, closed[i]))), (a1, Vector((lat[i], 0, opened[i])))]
        if cl:
            b0 = f0 + round(N * min(cl[0] + s * 0.5, 0.99)); b1 = f0 + round(N * min(cl[1] + s * 0.5, 1.0))
            kf += [(b0, Vector((lat[i], 0, opened[i]))), (b1, Vector((0, 0, closed[i])))]
        seen = {}
        for f, v in kf: seen[f] = v
        C.key(o, "location", sorted(seen.items()))

    # studio
    C.world(A.get("world_color", "#F4F1EC"), A.get("world", 0.55))
    tgt = Vector((0, 0, rig.location.z if layout == "stack" else rig.location.z))
    C.studio(tgt, scale=1.0, key=A.get("key", 1.0), fill=A.get("fill", 0.35), rim=A.get("rim", 0.8), top=A.get("top", 0.4),
             flags=A.get("flags", True))
    cm = A.get("cam", {}); el = math.radians(cm.get("elev", 24)); dist = cm.get("dist", 7.0)
    ct = Vector((0, 0, cm.get("target_z") if cm.get("target_z") is not None else tgt.z))
    cam = C.camera(ct + Vector((0, dist * math.cos(el), dist * math.sin(el))), ct, lens=cm.get("lens", 70),
                   fstop=cm.get("fstop", 8), level=False)
    cam.data.shift_x += cm.get("shift_x", 0.08); cam.data.shift_y += cm.get("shift_y", 0.0)
    C.cyclorama(A.get("bg", "#EEEAE4"), front=cam.location.y + 0.3)
    if cm.get("dolly", 0.05): C.dolly(cam, f0, f1, cm.get("dolly", 0.05), target=ct)

    # layers.json: toạ độ màn hình từng lớp theo khung (đã chiếu bằng camera, gốc trên-trái)
    out = {"res": R.get("res", [1920, 1080]), "fps": R.get("fps", 24), "frame_start": f0, "frame_end": f1,
           "note": "pixel, gốc trên-trái; corners = 4 góc mặt trên (local +x+y, -x+y, -x-y, +x-y); "
                   "right/left/front/back = trung điểm cạnh mặt trên; anchor_right/left = điểm xa nhất theo x màn hình; depth = m",
           "layers": [{"index": i, "name": L.get("name", f"Lớp {i + 1}"), "kind": L.get("kind", "pet"), "frames": []}
                      for i, L in enumerate(layers)]}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for i, o in enumerate(objs):
            M = o.matrix_world; hz = th[i] / 2
            P = lambda x, y: C.project(cam, M @ Vector((x, y, hz)), sc)
            cs = [P(w / 2, d / 2), P(-w / 2, d / 2), P(-w / 2, -d / 2), P(w / 2, -d / 2)]
            mids = {"right": P(w / 2, 0), "left": P(-w / 2, 0), "front": P(0, -d / 2), "back": P(0, d / 2)}
            pts = cs + list(mids.values())
            out["layers"][i]["frames"].append({"f": f, "center": P(0, 0), "corners": cs, **mids,
                                               "anchor_right": max(pts, key=lambda p: p[0]), "anchor_left": min(pts, key=lambda p: p[0])})
    with open(os.path.join(R.get("out_dir", "."), "layers.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False)
    sc.frame_set(f0)
    if not R.get("no_render"): C.render_anim(R)

main()
