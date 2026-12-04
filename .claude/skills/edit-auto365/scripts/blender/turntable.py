"""Cảnh: SẢN PHẨM TRÊN BỆ trong studio sáng — nạp mô hình người dùng đưa (.glb/.gltf/.obj/.fbx/.stl), tự co về cỡ chuẩn,
đặt lên bệ tròn, xoay CHẬM (tổng ≤ 40°) và/hoặc máy TIẾN chậm (ease). Máy mặc định nằm ngang + shift (đường dọc thẳng).
Dùng khi có file mô hình thật (đèn, phụ kiện…). KHÔNG chữ trong render; ghi anchors.json (toạ độ 2D tâm/đỉnh vật theo khung).
args (JSON):
  model: "D:/…/den.glb" (bắt buộc) · size: 1.0 (m, cạnh dài nhất sau khi co) · yaw0: 180 (độ; mặt trước mô hình chuẩn hướng −Y, máy ở phía +Y)
  rot: [-15, 15] (độ, xoay từ → tới; |tới − từ| bị kẹp ≤ 40) · dolly: 0.0 (tỉ lệ tiến vào, vd. 0.06; âm = lùi)
  cam: {"elev": 12, "azim": -25, "lens": 85, "fstop": 8, "fill": 0.45, "level": true, "dist": null, "shift_x": 0.0}
  pedestal: {"color": "#F1EFEC", "rough": 0.35, "h": 0.12, "r": null} | false · bg: "#EEEAE4" · world: 0.55
  power: 0.15 (hệ số đèn chiếu vật — vật đặc cần thấp để màu đậm không cháy) · bg_light: 1.0 (đèn rọi riêng nền → nền trắng)
  reflect: 1.0 (0 = ẩn softbox khỏi phản xạ) · key/fill/rim/top: hệ số từng đèn · flags: true"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
import common as C

IMPORT = {
    ".glb": lambda p: bpy.ops.import_scene.gltf(filepath=p), ".gltf": lambda p: bpy.ops.import_scene.gltf(filepath=p),
    ".obj": lambda p: bpy.ops.wm.obj_import(filepath=p), ".fbx": lambda p: bpy.ops.import_scene.fbx(filepath=p),
    ".stl": lambda p: bpy.ops.wm.stl_import(filepath=p),
}

def load_model(path):
    ext = os.path.splitext(path)[1].lower()
    if ext not in IMPORT: raise SystemExit(f"E365 lỗi: không nạp được đuôi {ext} (dùng .glb/.gltf/.obj/.fbx/.stl)")
    if not os.path.exists(path): raise SystemExit(f"E365 lỗi: không thấy mô hình {path}")
    before = set(bpy.data.objects); IMPORT[ext](path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:                                                   # bỏ camera/đèn đi kèm file → dùng studio của mình
        if o.type in ("CAMERA", "LIGHT"): bpy.data.objects.remove(o, do_unlink=True)
    new = [o for o in bpy.data.objects if o not in before]
    if not any(o.type == "MESH" for o in new): raise SystemExit("E365 lỗi: file không có lưới (mesh)")
    return new

def main():
    A = C.args(); R = A.get("_render", {}); sc = C.reset(); C.setup_render(R, sc)
    f0, f1 = R.get("frames", (1, 72))
    objs = load_model(A["model"]); bpy.context.view_layer.update()
    lo, hi = C.bbox_world(objs); dim = hi - lo; s = A.get("size", 1.0) / max(dim.x, dim.y, dim.z, 1e-6)

    ped = A.get("pedestal", {}); ph = 0.0
    if ped is not False:
        ph = ped.get("h", 0.12) * A.get("size", 1.0)
        pr = ped.get("r") or (0.62 * max(dim.x, dim.y) * s + 0.08 * A.get("size", 1.0))
        p = C.cylinder("Pedestal", pr, ph, bevel=0.012 * A.get("size", 1.0))
        p.data.materials.append(C.mat_basic("Pedestal_m", ped.get("color", "#F1EFEC"), rough=ped.get("rough", 0.35), coat=0.2))

    pivot = C.link(bpy.data.objects.new("Pivot", None)); pivot.location = (0, 0, ph)    # xoay quanh trục đứng qua tâm vật
    fit = C.link(bpy.data.objects.new("Fit", None)); fit.parent = pivot
    fit.scale = (s, s, s); cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    fit.location = (-cx * s, -cy * s, -lo.z * s)
    for o in objs:
        if o.parent is None: o.parent = fit
    bpy.context.view_layer.update()

    rot = A.get("rot", [-15, 15]); r0 = rot[0]; r1 = r0 + max(-40, min(40, rot[1] - rot[0]))
    y0 = A.get("yaw0", 180)            # mô hình chuẩn Blender/glTF: mặt trước hướng −Y; máy đặt phía +Y → xoay 180°
    C.key(pivot, "rotation_euler", [(f0, Euler((0, 0, math.radians(y0 + r0)))), (f1, Euler((0, 0, math.radians(y0 + r1))))])

    H = dim.z * s; Wd = max(dim.x, dim.y) * s; tgt = Vector((0, 0, ph + H / 2))
    C.world(A.get("world_color", "#F4F1EC"), A.get("world", 0.55))
    sz = max(A.get("size", 1.0), 0.5)
    C.studio(tgt, scale=sz, key=A.get("key", 1.0), fill=A.get("fill", 0.35), rim=A.get("rim", 0.8), top=A.get("top", 0.4),
             flags=A.get("flags", True), reflect=A.get("reflect", 1.0), power=A.get("power", 0.15), bg=A.get("bg_light", 1.0))
    cm = A.get("cam", {}); lens = cm.get("lens", 85); el = math.radians(cm.get("elev", 12)); az = math.radians(cm.get("azim", -25))
    aspect = R.get("res", [1920, 1080]); sw = 36.0; shh = sw * aspect[1] / aspect[0]; fill = cm.get("fill", 0.45)
    dist = cm.get("dist") or max(H / fill / (shh / lens), Wd / fill / (sw / lens)) + Wd / 2
    pos = tgt + Vector((dist * math.cos(el) * math.sin(az), dist * math.cos(el) * math.cos(az), dist * math.sin(el)))
    cam = C.camera(pos, tgt, lens=lens, fstop=cm.get("fstop", 8), level=cm.get("level", True))
    cam.data.shift_x += cm.get("shift_x", 0.0)
    C.cyclorama(A.get("bg", "#EEEAE4"), front=cam.location.y + 0.3)
    if A.get("dolly"): C.dolly(cam, f0, f1, A["dolly"], target=tgt)

    out = {"res": R.get("res", [1920, 1080]), "fps": R.get("fps", 24), "frame_start": f0, "frame_end": f1,
           "note": "pixel gốc trên-trái: center = tâm vật, top = đỉnh giữa vật, base = mép trước bệ", "frames": []}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        out["frames"].append({"f": f, "center": C.project(cam, tgt, sc), "top": C.project(cam, (0, 0, ph + H), sc),
                              "base": C.project(cam, (0, Wd / 2, ph), sc)})
    with open(os.path.join(R.get("out_dir", "."), "anchors.json"), "w", encoding="utf-8") as fh: json.dump(out, fh)
    sc.frame_set(f0)
    if not R.get("no_render"): C.render_anim(R)

main()
