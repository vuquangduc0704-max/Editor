"""Blender 4.5 (EEVEE) — dựng toàn bộ cảnh 3D cho demo kiểu B từ khối cơ bản (không dùng tài sản ngoài).
Chạy: blender -b -P canh_3d.py -- [--thu] [--canh s1,s2]
Mỗi cảnh (set) đặt cách nhau 300 m trên trục X, camera riêng; render ra frames/<shot>/####.png (1080x1920, 30 fps).
Thời lượng cảnh lấy từ am/moc.json (giọng đọc) → hình khớp lời.
"""
import bpy, json, math, random, sys
from pathlib import Path
from mathutils import Vector

D = Path(__file__).parent
FPS = 30
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
THU = "--thu" in ARGS
CHON = ARGS[ARGS.index("--canh") + 1].split(",") if "--canh" in ARGS else None
moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
C = {c["id"]: c for c in moc["cau"]}


def tu_t(cid, chu):
    for s, e, w in C[cid]["tu"]:
        if chu in w.lower(): return s
    return C[cid]["s"]


# ranh giới cảnh: đổi cảnh ngay trước câu mới 0.15 s
B = lambda cid: max(0.0, C[cid]["s"] - 0.15)
DUOI = 3.6  # cảnh 5–7 render dư để ghép 3 khung ở câu b8
SHOTS = [("s1", 0.0, B("b2")), ("s2", B("b2"), B("b3")), ("s3", B("b3"), B("b4")), ("s4", B("b4"), B("b5")),
         ("s5", B("b5"), B("b6") + DUOI), ("s6", B("b6"), B("b7") + DUOI), ("s7", B("b7"), B("b8") + DUOI),
         ("s9", B("b9"), moc["dai"])]

random.seed(7)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- render ----------
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = FPS
sc.eevee.taa_render_samples = 24
for k in ("use_shadows", "use_raytracing"):
    if hasattr(sc.eevee, k): setattr(sc.eevee, k, True)
sc.view_settings.view_transform = "Standard"     # màu bão hoà, đậm như mẫu (AgX làm nhạt màu)
for lk in ("Medium High Contrast", "Standard - Medium High Contrast"):
    try: sc.view_settings.look = lk; break
    except TypeError: pass
sc.view_settings.exposure = -0.35
sc.render.image_settings.file_format = "PNG"
sc.render.film_transparent = False
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.018, 0.007, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

# bloom bằng compositor (Glare)
sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers"); gl = nt.nodes.new("CompositorNodeGlare"); out = nt.nodes.new("CompositorNodeComposite")
try: gl.glare_type = "BLOOM"
except TypeError: gl.glare_type = "FOG_GLOW"
for nm, v in (("threshold", 0.9), ("size", 8), ("quality", "HIGH")):
    try: setattr(gl, nm, v)
    except Exception: pass
for nm, v in (("Threshold", 0.9), ("Highlights Threshold", 0.9), ("Strength", 0.8), ("Size", 0.75)):
    if nm in gl.inputs:
        try: gl.inputs[nm].default_value = v
        except Exception: pass
nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], out.inputs["Image"])


# ---------- vật liệu ----------
def M(name, col, emit=None, es=0.0, rough=0.5, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in p.inputs: p.inputs["Coat Weight"].default_value = coat
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = es
    return m


def M_vien(name, col, rim, strength=3.0, power=2.5):
    """Vật liệu tối có viền phát sáng (rim) — 'chất' đặc trưng của mẫu B."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    p = n["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = 0.6
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*rim, 1); em.inputs["Strength"].default_value = strength
    mx = n.new("ShaderNodeMixShader"); o = n["Material Output"]
    l.new(lw.outputs["Facing"], pw.inputs[0]); l.new(pw.outputs[0], mx.inputs[0])
    l.new(p.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs["Surface"])
    return m


def M_cua_so(name, scale=6.0):
    """Tường nhà có cửa sổ sáng ngẫu nhiên (checker + noise)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    p = n["Principled BSDF"]; p.inputs["Base Color"].default_value = (0.03, 0.09, 0.05, 1)
    br = n.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = 0.08
    br.inputs["Color1"].default_value = (1, 0.85, 0.4, 1); br.inputs["Color2"].default_value = (0.05, 0.25, 0.1, 1); br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    br.offset = 0.0
    l.new(br.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 0.9
    return m


MAT = dict(
    nen=M("nen", (0.02, 0.07, 0.03), rough=0.8), tuong=M("tuong", (0.015, 0.05, 0.022), rough=0.9),
    ban=M("ban", (0.16, 0.10, 0.05), rough=0.6), go=M("go", (0.10, 0.25, 0.10), rough=0.7),
    be=M_vien("be", (0.10, 0.32, 0.12), (0.5, 1.0, 0.3), 1.6, 3.0), vien_be=M("vien_be", (0.4, 1, 0.3), (0.5, 1.0, 0.25), 6),
    dau=M_vien("dau", (0.004, 0.03, 0.012), (0.3, 1.0, 0.4), 2.2, 4.5), mu=M("mu", (1.0, 0.62, 0.0), (1.0, 0.6, 0.0), 0.5, rough=0.35),
    mat=M("mat", (0.8, 1, 0.8), (0.85, 1.0, 0.8), 8), ao=M("ao", (0.015, 0.04, 0.025), rough=0.7), ca_vat=M("ca_vat", (0.8, 0.05, 0.03), rough=0.5),
    kinh=M("kinh", (0.01, 0.03, 0.02), rough=0.08, metal=0.2), lop=M("lop", (0.01, 0.012, 0.01), rough=0.85),
    mam=M("mam", (0.3, 1, 0.3), (0.4, 1, 0.3), 5), den_pha=M("den_pha", (1, 1, 0.8), (1, 0.95, 0.7), 18), den_hau=M("den_hau", (1, 0.05, 0.03), (1, 0.05, 0.02), 10),
    duong=M("duong", (0.012, 0.03, 0.018), rough=0.7), vach=M("vach", (0.9, 0.9, 0.5), (0.9, 0.9, 0.4), 2.5),
    la=M_vien("la", (0.05, 0.3, 0.08), (0.4, 1, 0.2), 1.5, 2.5), than_cay=M("than_cay", (0.08, 0.05, 0.02)),
    nha=M_cua_so("nha"), den_treo=M("den_treo", (0.02, 0.06, 0.03), rough=0.4), bong_den=M("bong_den", (1, 1, 0.7), (1, 0.95, 0.6), 25),
    nui1=M("nui1", (0.75, 0.48, 0.22), rough=0.9), nui2=M("nui2", (0.55, 0.32, 0.15), rough=0.9), nui3=M("nui3", (0.9, 0.62, 0.32), rough=0.9),
)
XE_MAU = {"xanh_la": (0.06, 0.55, 0.16), "xanh": (0.03, 0.15, 0.85), "do": (0.85, 0.04, 0.03)}


def obj_cur(): return bpy.context.active_object


def khoi(loc, sc_, mat, bevel=0.0, seg=3, name="k", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = obj_cur(); o.name = name; o.scale = sc_
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "NONE"
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth() if bevel else None
    return o


def cau(loc, r, mat, sc_=(1, 1, 1), name="c", seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, radius=r, segments=seg, ring_count=seg // 2); o = obj_cur(); o.name = name
    o.scale = sc_; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o


def tru(loc, r, d, mat, rot=(0, 0, 0), name="t", v=48):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=r, depth=d, rotation=rot, vertices=v); o = obj_cur(); o.name = name
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o


def non(loc, r, d, mat, name="n", v=6):
    bpy.ops.mesh.primitive_cone_add(location=loc, radius1=r, depth=d, vertices=v); o = obj_cur(); o.name = name
    o.data.materials.append(mat); return o


def xuyen(loc, r1, r2, mat, rot=(0, 0, 0), name="x"):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=r1, minor_radius=r2, rotation=rot, major_segments=96); o = obj_cur(); o.name = name
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o


def chu3d(txt, loc, size, mat, font=None, rot=(math.radians(90), 0, 0), ext=0.04, name="chu"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = txt; cu.size = size; cu.extrude = ext; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat); return o


def con(o, p):
    o.parent = p; return o


def den_spot(loc, energy, color=(1, 0.95, 0.75), size=40, blend=0.6, rot=(0, 0, 0), name="spot", radius=0.3):
    li = bpy.data.lights.new(name, "SPOT"); li.energy = energy; li.color = color; li.spot_size = math.radians(size); li.spot_blend = blend
    li.shadow_soft_size = radius
    o = bpy.data.objects.new(name, li); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o


def den_vung(loc, energy, color, size=4, rot=(0, 0, 0), name="area"):
    li = bpy.data.lights.new(name, "AREA"); li.energy = energy; li.color = color; li.size = size
    o = bpy.data.objects.new(name, li); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o


def nhin(o, dich):
    d = Vector(dich) - o.location; o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def cam(name, loc, dich, lens=40):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
    o = bpy.data.objects.new(name, cd); bpy.context.collection.objects.link(o); o.location = loc; nhin(o, dich); return o


def kf(o, path, f, val, idx=None, interp="BEZIER"):
    if idx is None: setattr(o, path, val) if not isinstance(val, (tuple, list)) else setattr(o, path, val)
    else: getattr(o, path)[idx] = val
    o.keyframe_insert(path, index=-1 if idx is None else idx, frame=f)
    if o.animation_data and o.animation_data.action:
        try:
            for fc in o.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    if k.co[0] == f: k.interpolation = interp
        except AttributeError: pass


def cam_dich(c, f, loc, dich):
    c.location = loc; nhin(c, dich); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)


def F(t): return int(round(t * FPS)) + 1


# ---------- mô hình ----------
def xe(goc, mau, name="xe"):
    """Xe hatchback hoạt hình: thân bo tròn, cabin kính, 4 bánh mâm phát sáng, đèn pha/hậu."""
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = goc
    mt = M(name + "_son", mau, rough=0.25, coat=1.0)
    con(khoi((0, 0, 0.62), (2.05, 0.92, 0.34), mt, 0.22, 5, name + "_than"), e)
    con(khoi((-0.25, 0, 1.12), (1.25, 0.80, 0.30), mt, 0.24, 5, name + "_mui"), e)
    con(khoi((-0.25, 0, 1.12), (1.20, 0.815, 0.22), MAT["kinh"], 0.15, 3, name + "_kinh"), e)
    con(khoi((0.93, 0, 1.08), (0.12, 0.74, 0.2), MAT["kinh"], 0.06, 2, name + "_kinh_truoc", rot=(0, math.radians(-35), 0)), e)
    banh = []
    for x in (1.3, -1.3):
        for y in (0.86, -0.86):
            b = con(tru((x, y, 0.40), 0.40, 0.32, MAT["lop"], (math.radians(90), 0, 0), name + "_banh"), e)
            m = con(tru((0, 0, 0.17 if y > 0 else -0.17), 0.22, 0.02, MAT["mam"], name=name + "_mam"), b)
            banh.append(b)
    for y in (0.58, -0.58):
        con(khoi((2.04, y, 0.74), (0.05, 0.22, 0.08), MAT["den_pha"], 0.03, 2, name + "_pha"), e)
        con(khoi((-2.04, y, 0.80), (0.05, 0.22, 0.07), MAT["den_hau"], 0.03, 2, name + "_hau"), e)
    return e, banh


def quay_banh(banh, f0, f1, vong):
    for b in banh:
        b.rotation_euler = (math.radians(90), 0, 0); b.keyframe_insert("rotation_euler", frame=f0)
        b.rotation_euler = (math.radians(90), 0, 0) ; b.rotation_euler[1] = vong * 2 * math.pi; b.keyframe_insert("rotation_euler", frame=f1)
        for fc in (b.animation_data.action.fcurves if hasattr(b.animation_data.action, "fcurves") else []):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"


def den_treo(loc):
    x, y, z = loc
    tru((x, y, z + 3), 0.015, 6, MAT["den_treo"], name="day")
    bpy.ops.mesh.primitive_cone_add(location=(x, y, z), radius1=0.75, radius2=0.12, depth=0.55, vertices=48); o = obj_cur()
    o.data.materials.append(MAT["den_treo"]); bpy.ops.object.shade_smooth()
    cau((x, y, z - 0.18), 0.17, MAT["bong_den"], name="bong")
    den_spot((x, y, z - 0.3), 900, (1, 0.93, 0.7), 75, 0.7, name="spot_treo", radius=0.25)


def be_tru(loc, r=2.6):
    x, y, z = loc
    tru((x, y, z - 0.3), r, 0.6, MAT["be"], name="be"); xuyen((x, y, z), r, 0.035, MAT["vien_be"], name="vien")


def linh_vat(goc, kieu="noi"):
    """Linh vật đầu tròn tối, viền sáng xanh, mũ vàng, mắt phát sáng; kieu: noi / boi_roi / vui."""
    X, Y, Z = goc
    e = bpy.data.objects.new("lv", None); bpy.context.collection.objects.link(e); e.location = goc
    con(cau((0, 0, 0.75), 0.95, MAT["ao"], (1.15, 0.8, 0.75), "vai"), e)
    con(khoi((0, -0.74, 0.95), (0.09, 0.03, 0.32), MAT["ca_vat"], 0.02, 2, "ca_vat"), e)
    dau = con(cau((0, 0, 2.15), 1.0, MAT["dau"], name="dau"), e)
    con(cau((0, 0.05, 2.55), 1.03, MAT["mu"], (1, 1, 0.62), "mu"), e)
    mat_t = con(cau((-0.34, -0.9, 2.22), 0.15, MAT["mat"], (1, 0.5, 1.1), "mat_t"), e)
    mat_p = con(cau((0.34, -0.9, 2.22), 0.15, MAT["mat"], (1, 0.5, 1.1), "mat_p"), e)
    mieng = con(xuyen((0, -0.93, 1.78), 0.16, 0.045, MAT["mat"], (math.radians(90), 0, 0), "mieng"), e)
    may = []
    for s_ in (-1, 1):
        mm = con(khoi((0.34 * s_, -0.93, 2.52), (0.17, 0.03, 0.035), MAT["mat"], 0.02, 2, "may"), e); may.append(mm)
    return e, dict(dau=dau, mt=mat_t, mp=mat_p, mieng=mieng, may=may)


def hoat_linh_vat(p, f0, f1, kieu, nhay=()):
    """Miệng nhép theo lời, chớp mắt, biểu cảm theo kiểu."""
    mi = p["mieng"]
    for f in range(f0, f1 + 1, 3):
        mi.scale = (1, 1, 1); s = random.uniform(0.35, 1.25)
        mi.scale = (1.0 + 0.2 * s, 1, 0.4 + 0.9 * s); mi.keyframe_insert("scale", frame=f)
    for f in range(f0 + 40, f1, 75):
        for m_ in (p["mt"], p["mp"]):
            m_.keyframe_insert("scale", frame=f - 2); s0 = tuple(m_.scale); m_.scale = (s0[0], s0[1], 0.1); m_.keyframe_insert("scale", frame=f)
            m_.scale = s0; m_.keyframe_insert("scale", frame=f + 3)
    if kieu == "boi_roi":
        p["may"][0].rotation_euler = (0, math.radians(-18), 0); p["may"][1].rotation_euler = (0, math.radians(30), 0)
        p["may"][1].location.z += 0.08
    elif kieu == "vui":
        for m_ in (p["mt"], p["mp"]): m_.scale = (1.2, 0.5, 0.45)
        for mm in p["may"]: mm.location.z += 0.1
    d = p["dau"]
    for f in range(f0, f1, 24):
        d.rotation_euler = (math.radians(random.uniform(-3, 3)), math.radians(random.uniform(-4, 4)), math.radians(random.uniform(-5, 5)))
        d.keyframe_insert("rotation_euler", frame=f)


def phong(goc):
    """Phòng làm việc tối: sàn, tường có ô cửa, bàn, ly, đèn treo."""
    X, Y, Z = goc
    khoi((X, Y + 4, Z - 0.05), (14, 14, 0.05), MAT["nen"], name="san")
    khoi((X, Y + 5, Z + 5), (14, 0.1, 6), MAT["tuong"], name="tuong")
    m_cs = M("o_cua", (0.05, 0.2, 0.08), (0.12, 0.45, 0.15), 0.6)
    for i in range(-2, 3):
        for j in range(2):
            khoi((X + i * 2.3, Y + 4.85, Z + 3.0 + j * 2.4), (0.95, 0.03, 1.0), m_cs, name="o")
    khoi((X, Y - 1.6, Z + 1.0), (3.2, 1.0, 0.08), MAT["ban"], 0.03, 2, "ban")
    tru((X - 2.0, Y - 1.8, Z + 1.28), 0.18, 0.45, MAT["go"], name="ly"); tru((X + 2.2, Y - 1.5, Z + 1.24), 0.16, 0.35, MAT["go"], name="ly2")
    khoi((X + 1.1, Y - 1.9, Z + 1.12), (0.65, 0.45, 0.03), MAT["den_treo"], 0.02, 2, "laptop")
    den_treo((X, Y - 1.3, Z + 5.2))
    den_vung((X, Y - 6, Z + 4), 300, (0.5, 1, 0.55), 6, (math.radians(60), 0, 0), "fill")
    den_vung((X + 3, Y + 3, Z + 4), 500, (0.4, 1, 0.45), 3, (math.radians(-50), math.radians(30), 0), "rim")


# ---------- các cảnh ----------
SET = {}


def set_linh_vat(id_, x0, kieu, t0, t1, cam_tu, cam_den):
    goc = (x0, 0, 0); phong(goc); _, p = linh_vat((x0, 0, 0.2), kieu)
    f0, f1 = 1, F(t1 - t0)
    hoat_linh_vat(p, f0, f1, kieu)
    c = cam("cam_" + id_, (x0 + cam_tu[0], cam_tu[1], cam_tu[2]), (x0, 0, 2.0), 42)
    cam_dich(c, f0, (x0 + cam_tu[0], cam_tu[1], cam_tu[2]), (x0, 0, 2.0)); cam_dich(c, f1, (x0 + cam_den[0], cam_den[1], cam_den[2]), (x0, 0, 2.05))
    SET[id_] = (c, f1)


def set_ba_poster(id_, x0, t0, t1):
    """3 poster quảng cáo cùng một xe: xanh / đỏ / đổi chữ — camera lướt qua từng bản theo lời."""
    khoi((x0, 4, -0.05), (16, 12, 0.05), MAT["nen"], name="san"); khoi((x0, 3.2, 5), (16, 0.1, 6), MAT["tuong"], name="tuong")
    poster = [(-3.4, (0.02, 0.1, 0.9), "xanh", r"C:\Windows\Fonts\arialbd.ttf"), (0, (0.85, 0.02, 0.02), "do", r"C:\Windows\Fonts\arialbd.ttf"),
              (3.4, (0.02, 0.35, 0.1), "xanh_la", r"C:\Windows\Fonts\timesbi.ttf")]
    trang = M("trang", (1, 1, 1), (1, 1, 1), 3)
    for dx, col, xm, fnt in poster:
        khoi((x0 + dx, 3.0, 2.6), (1.5, 0.05, 2.1), M("pt", col, col, 1.3), 0.05, 2, "poster")
        chu3d("XE MỚI", (x0 + dx, 2.9, 3.8), 0.55, trang, fnt)
        e, _ = xe((x0 + dx, 2.5, 1.0), XE_MAU[xm], "mini_" + xm); e.scale = (0.55, 0.55, 0.55); e.rotation_euler = (0, 0, math.radians(200))
        khoi((x0 + dx, 2.5, 0.45), (1.25, 0.5, 0.45), MAT["be"], 0.05, 2, "ke")
        den_spot((x0 + dx, -1.5, 6.5), 1200, (1, 0.95, 0.8), 35, 0.6, (math.radians(40), 0, 0), "sp")
    den_vung((x0, -8, 5), 400, (0.5, 1, 0.5), 10, (math.radians(70), 0, 0), "fill")
    f1 = F(t1 - t0); c = cam("cam_" + id_, (x0, -12, 3), (x0, 3, 2.4), 32)
    tx, td, tc = tu_t("b2", "xanh") - t0, tu_t("b2", "đỏ") - t0, tu_t("b2", "chữ") - t0
    cam_dich(c, 1, (x0, -13, 3.2), (x0, 3, 2.6)); cam_dich(c, F(max(0.3, tx - 0.35)), (x0, -11.5, 3.0), (x0, 3, 2.6))
    for t_, dx in ((tx, -3.4), (td, 0), (tc, 3.4)):
        cam_dich(c, F(t_ + 0.05), (x0 + dx, -5.4, 2.5), (x0 + dx, 3, 2.4)); cam_dich(c, F(t_ + 0.05) + int(0.9 * FPS), (x0 + dx * 1.02, -5.0, 2.45), (x0 + dx, 3, 2.4))
    SET[id_] = (c, f1)


def set_xe_be(id_, x0, t0, t1):
    """Xe xanh trên bệ xoay, đèn treo — 'cùng một chiếc xe'."""
    khoi((x0, 4, -0.62), (16, 16, 0.05), MAT["nen"], name="san"); khoi((x0, 9, 5), (16, 0.1, 8), MAT["tuong"], name="tuong")
    be_tru((x0, 0, 0), 3.2)
    e, banh = xe((x0, 0, 0), XE_MAU["xanh_la"], "hero")
    f1 = F(t1 - t0)
    e.rotation_euler = (0, 0, math.radians(-150)); e.keyframe_insert("rotation_euler", frame=1)
    e.rotation_euler = (0, 0, math.radians(-75)); e.keyframe_insert("rotation_euler", frame=f1)
    den_treo((x0, 0, 6.5)); den_vung((x0 - 5, -4, 4), 900, (0.5, 1, 0.5), 5, (math.radians(60), 0, math.radians(-50)), "key")
    den_vung((x0 + 5, 4, 3), 800, (0.4, 1, 0.4), 4, (math.radians(-60), 0, math.radians(130)), "rim")
    c = cam("cam_" + id_, (x0, -10, 3.5), (x0, 0, 1.0), 45)
    cam_dich(c, 1, (x0 + 1.5, -11, 4.2), (x0, 0, 1.0)); cam_dich(c, f1, (x0 - 0.5, -8.2, 2.6), (x0, 0, 1.0))
    SET[id_] = (c, f1)


def cay(loc, s=1.0):
    x, y, z = loc
    tru((x, y, z + 0.8 * s), 0.12 * s, 1.6 * s, MAT["than_cay"], name="than"); cau((x, y, z + 2.1 * s), 0.95 * s, MAT["la"], name="tan", seg=24)


def nha_cua_so(x, y, h, w=1.7, d=1.6):
    """Toà nhà tối + lưới cửa sổ phát sáng ngẫu nhiên ở mặt trước (hướng -Y)."""
    khoi((x, y, h), (w, d, h), MAT["tuong"], name="nha")
    sang = M("cs_sang", (1, 0.85, 0.45), (1, 0.82, 0.4), 3.0); toi = M("cs_toi", (0.05, 0.2, 0.08), (0.1, 0.4, 0.15), 0.6)
    for i in range(int(w * 2 - 1)):
        for j in range(int(h * 2 / 1.2) - 1):
            xx = x - w + 0.55 + i * 0.95; zz = 0.9 + j * 1.2
            if xx > x + w - 0.4 or zz > 2 * h - 0.6: continue
            khoi((xx, y - d - 0.02, zz), (0.28, 0.02, 0.34), sang if random.random() < 0.45 else toi, name="cs")


def set_pho(id_, x0, t0, t1):
    """Hướng 1 — đi làm: phố buổi sáng, nhà cao cửa sổ sáng, xe len giữa dòng; camera bám theo xe."""
    khoi((x0, 0, -0.05), (70, 30, 0.05), MAT["nen"], name="san"); khoi((x0, 0, -0.02), (70, 2.4, 0.03), MAT["duong"], name="duong")
    for i in range(-34, 36, 3): khoi((x0 + i, 0, 0.02), (0.6, 0.05, 0.01), MAT["vach"], name="vach")
    khoi((x0, 2.9, 0.08), (70, 0.5, 0.1), MAT["go"], name="le")
    random.seed(3)
    for i in range(-32, 36, 4):
        nha_cua_so(x0 + i, 6.2 + random.uniform(0, 1.5), random.uniform(3.5, 8))
        cay((x0 + i + 2, 3.7, 0), random.uniform(0.8, 1.1))
    f1 = F(t1 - t0); L = 24.0
    e, banh = xe((x0 - 12, -0.6, 0), XE_MAU["xanh_la"], "xe_pho")
    e.keyframe_insert("location", frame=1); e.location.x = x0 - 12 + L; e.keyframe_insert("location", frame=f1)
    for fc in (e.animation_data.action.fcurves if hasattr(e.animation_data.action, "fcurves") else []):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    quay_banh(banh, 1, f1, L / (2 * math.pi * 0.4))
    for k_, (dx, dy) in enumerate(((-4, 0.9), (10, 0.9))):                 # xe khác chạy ngược chiều
        o, bb = xe((x0 + dx, dy, 0), (0.75, 0.7, 0.2), f"xe_khac{k_}"); o.rotation_euler = (0, 0, math.pi)
        o.keyframe_insert("location", frame=1); o.location.x -= 16; o.keyframe_insert("location", frame=f1)
        for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []):
            for kk in fc.keyframe_points: kk.interpolation = "LINEAR"
    sun = bpy.data.lights.new("nang", "SUN"); sun.energy = 3.5; sun.color = (1, 0.9, 0.6)
    so = bpy.data.objects.new("nang", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-35))
    den_vung((x0, -12, 6), 2500, (0.6, 1, 0.6), 30, (math.radians(65), 0, 0), "fill")
    c = cam("cam_" + id_, (x0 - 15, -7.5, 1.6), (x0 - 12, 0, 1.4), 30)
    for f, xc in ((1, x0 - 15.5), (f1, x0 - 12 + L - 1.5)):
        cam_dich(c, f, (xc - 1.0, -10.5, 1.9), (xc + 3.2, 1.0, 1.9))
    for fc in (c.animation_data.action.fcurves if hasattr(c.animation_data.action, "fcurves") else []):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    SET[id_] = (c, f1)


def set_gia_dinh(id_, x0, t0, t1):
    """Hướng 2 — gia đình: xe đỗ, vali/thùng đồ lần lượt rơi xếp chồng sau cốp."""
    khoi((x0, 4, -0.05), (20, 20, 0.05), MAT["nen"], name="san"); be_tru((x0, 0, 0), 4.2)
    e, _ = xe((x0 + 0.6, 0.2, 0), XE_MAU["xanh_la"], "xe_gd"); e.rotation_euler = (0, 0, math.radians(200))
    f1 = F(t1 - t0); t_cop = tu_t("b6", "cốp") - t0
    mau = [(1, 0.8, 0.1), (0.3, 1, 0.3), (0.9, 0.95, 0.85), (1, 0.5, 0.1), (0.2, 0.7, 1.0), (0.85, 0.2, 0.25)]
    vt = [(-2.2, -1.4, 0.35, 0.55, 0.4, 0.35), (-2.2, -0.4, 0.3, 0.5, 0.45, 0.3), (-2.3, -0.9, 0.95, 0.5, 0.4, 0.28),
          (-1.6, -1.9, 0.25, 0.3, 0.3, 0.25), (-2.6, 0.5, 0.4, 0.4, 0.35, 0.4), (-2.25, -0.9, 1.5, 0.35, 0.3, 0.25)]
    for k, ((x, y, z, sx, sy, sz), col) in enumerate(zip(vt, mau)):
        o = khoi((x0 + x, y, z), (sx, sy, sz), M(f"vali{k}", col, col, 0.25, 0.5), 0.07, 3, f"vali{k}")
        fa = F(max(0.1, t_cop - 0.2 + 0.32 * k)); o.location.z = z + 6; o.keyframe_insert("location", frame=1); o.keyframe_insert("location", frame=fa)
        o.location.z = z; o.keyframe_insert("location", frame=fa + 7); o.location.z = z + 0.25; o.keyframe_insert("location", frame=fa + 10)
        o.location.z = z; o.keyframe_insert("location", frame=fa + 13)
    den_treo((x0, 0, 7)); den_vung((x0 - 6, -5, 5), 1200, (0.55, 1, 0.5), 6, (math.radians(55), 0, math.radians(-50)), "key")
    den_vung((x0 + 6, 5, 3), 700, (0.4, 1, 0.45), 4, (math.radians(-60), 0, math.radians(130)), "rim")
    c = cam("cam_" + id_, (x0 - 8, -8, 4), (x0 - 0.8, 0, 0.9), 40)
    cam_dich(c, 1, (x0 - 9, -7.5, 4.5), (x0 - 0.8, 0, 0.9)); cam_dich(c, f1, (x0 - 5.5, -9.5, 3.2), (x0 - 0.8, 0, 1.0))
    SET[id_] = (c, f1)


def set_deo(id_, x0, t0, t1):
    """Hướng 3 — du lịch: đường dẫn vào núi, hoàng hôn cam, xe chạy xa dần."""
    khoi((x0, 40, -0.05), (60, 60, 0.05), M("co", (0.06, 0.16, 0.05), rough=0.9), name="san")
    khoi((x0, 30, -0.02), (1.6, 40, 0.03), MAT["duong"], name="duong")
    for j in range(-8, 70, 4): khoi((x0, j, 0.02), (0.06, 0.8, 0.01), MAT["vach"], name="vach")
    random.seed(11)
    for k in range(16):
        side = -1 if k % 2 else 1; h = random.uniform(8, 20)
        non((x0 + side * random.uniform(8, 30), random.uniform(45, 75), h / 2), random.uniform(7, 14), h, MAT[random.choice(["nui1", "nui2", "nui3"])], v=random.choice([4, 5, 6]))
    for k in range(18): cay((x0 + random.choice([-1, 1]) * random.uniform(3, 9), random.uniform(-4, 30), 0), random.uniform(0.6, 1.0))
    bt = bpy.data.materials.new("troi"); bt.use_nodes = True; n = bt.node_tree.nodes; l = bt.node_tree.links
    em = n.new("ShaderNodeEmission"); gr = n.new("ShaderNodeTexGradient"); tc = n.new("ShaderNodeTexCoord"); cr = n.new("ShaderNodeValToRGB")
    mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.radians(90), 0)
    cr.color_ramp.elements[0].color = (1.0, 0.55, 0.15, 1); cr.color_ramp.elements[1].color = (0.02, 0.08, 0.05, 1)
    l.new(tc.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], gr.inputs[0]); l.new(gr.outputs["Fac"], cr.inputs[0]); l.new(cr.outputs[0], em.inputs[0])
    em.inputs["Strength"].default_value = 1.6; l.new(em.outputs[0], n["Material Output"].inputs["Surface"])
    khoi((x0, 95, 15), (90, 0.1, 30), bt, name="troi")
    sun = bpy.data.lights.new("hoang_hon", "SUN"); sun.energy = 4; sun.color = (1, 0.6, 0.3)
    so = bpy.data.objects.new("hoang_hon", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(80), 0, math.radians(180))
    den_vung((x0, -10, 6), 600, (0.5, 1, 0.5), 8, (math.radians(65), 0, 0), "fill")
    den_vung((x0, 20, 25), 60000, (1, 0.65, 0.35), 60, (math.radians(30), 0, 0), "nang_nui")   # chiếu ấm lên sườn núi
    f1 = F(t1 - t0)
    e, banh = xe((x0 - 0.45, -2, 0), XE_MAU["xanh_la"], "xe_deo"); e.rotation_euler = (0, 0, math.radians(90))
    e.keyframe_insert("location", frame=1); e.location.y = 28; e.keyframe_insert("location", frame=f1)
    for fc in (e.animation_data.action.fcurves if hasattr(e.animation_data.action, "fcurves") else []):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    quay_banh(banh, 1, f1, 30 / (2 * math.pi * 0.4))
    c = cam("cam_" + id_, (x0 + 2.5, -9, 2.2), (x0, 6, 1.5), 35)
    cam_dich(c, 1, (x0 + 2.8, -9, 2.0), (x0, 6, 2.0)); cam_dich(c, f1, (x0 + 1.5, 10, 3.2), (x0, 40, 3.0))
    SET[id_] = (c, f1)


BUILD = {"s1": lambda i, a, b: set_linh_vat(i, 0, "noi", a, b, (0.8, -7.5, 2.8), (0.3, -6.3, 2.6)),
         "s3": lambda i, a, b: set_linh_vat(i, 0, "boi_roi", a, b, (-0.5, -6.0, 2.5), (0, -5.0, 2.4)),
         "s9": lambda i, a, b: set_linh_vat(i, 0, "vui", a, b, (0, -6.8, 2.6), (0, -5.6, 2.5)),
         "s2": lambda i, a, b: set_ba_poster(i, 0, a, b), "s4": lambda i, a, b: set_xe_be(i, 0, a, b),
         "s5": lambda i, a, b: set_pho(i, 0, a, b), "s6": lambda i, a, b: set_gia_dinh(i, 0, a, b), "s7": lambda i, a, b: set_deo(i, 0, a, b)}

(D / "frames").mkdir(exist_ok=True)
(D / "frames" / "shots.json").write_text(json.dumps(SHOTS), encoding="utf-8")
for id_, t0, t1 in SHOTS:                       # mỗi cảnh dựng riêng → đèn cảnh này không lọt sang cảnh khác
    if CHON and id_ not in CHON: continue
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    random.seed(7); BUILD[id_](id_, t0, t1)
    c, f1 = SET[id_]; sc.camera = c
    if THU:
        sc.frame_set(max(1, int(f1 * 0.6))); sc.render.filepath = str(D / "frames" / f"thu_{id_}.png"); bpy.ops.render.render(write_still=True)
    else:
        sc.frame_start, sc.frame_end = 1, f1; sc.render.filepath = str(D / "frames" / id_) + "/"
        bpy.ops.render.render(animation=True)
    print("XONG", id_, f1, flush=True)
