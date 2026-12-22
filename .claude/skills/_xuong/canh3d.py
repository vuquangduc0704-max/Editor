"""Cảnh 3D chung (chạy TRONG Blender 4.5): blender -b -P canh3d.py -- spec.json
kieu: san_pham (xoay 360° liền vòng) | tach_roi (tách linh kiện) | dien_anh (danh sách cú máy) | nguyen_ly (mặt cắt đèn bi: cos_pha | tan_nhiet)
Trục sản phẩm = Y, mặt trước quay về −Y (phía máy), Z hướng lên; vật nạp vào được co về bán kính ~1,2.
Ghi moc.json = toạ độ pixel từng linh kiện theo khung (để vẽ nhãn tiếng Việt bằng 2D, chữ không nằm trong render)."""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector, Matrix
S = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")); R = S["_r"]
F0, F1 = R["khung"]; FPS = R["fps"]; W, H = R["co"]; DOC = H > W; sc = bpy.context.scene
TOI = S.get("nen", "toi") != "sang"
def fr(t): return F0 + t * (F1 - F0)                       # t 0..1 → khung
def hexl(c):
    c = c.lstrip("#"); v = [int(c[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)

# ---------- render ----------
def dat_render():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    sc.frame_start, sc.frame_end = F0, F1; r.fps = FPS; r.film_transparent = R["trong"]
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA" if R["trong"] else "RGB"; r.image_settings.compression = 15
    r.filepath = os.path.join(R["ra"], "k_####"); r.engine = "CYCLES"; c = sc.cycles
    p = bpy.context.preferences.addons["cycles"].preferences; may = "CPU"
    for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try: p.compute_device_type = t; p.get_devices()
        except Exception: continue
        if any(d.type == t for d in p.devices):
            for d in p.devices: d.use = d.type == t
            may = t; break
    c.device = "CPU" if may == "CPU" else "GPU"
    c.samples = R["mau"]; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_prefilter = "FAST"                           # ACCURATE chậm gấp rưỡi, mắt không thấy khác ở 32 mẫu
    if hasattr(c, "denoising_quality"): c.denoising_quality = "BALANCED"
    if hasattr(c, "denoising_use_gpu"): c.denoising_use_gpu = may != "CPU"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 10, 2, 5, 8, 16
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.blur_glossy = 1
    r.use_persistent_data = False                            # KHÔNG bật: đệm + light linking + nhoè chuyển động làm 1 khung tối đen lúc vật vừa dừng
    if S.get("nhoe", True): r.use_motion_blur = True; r.motion_blur_shutter = .35
    v = sc.view_settings; v.view_transform = "AgX"; v.look = "AgX - Medium High Contrast"; v.exposure = S.get("phoi", 0)
    print("MAY", may, flush=True)

# ---------- vật liệu ----------
def vl(ten, mau="#888888", nham=.4, kl=0., kinh=0., phat=0., phu=0., ior=1.5, san=0.):
    m = bpy.data.materials.new(ten); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]
    for k, x in (("Base Color", (*hexl(mau), 1)), ("Roughness", nham), ("Metallic", kl), ("Transmission Weight", kinh), ("IOR", ior),
                 ("Coat Weight", phu), ("Emission Color", (*hexl(mau), 1)), ("Emission Strength", phat)): p.inputs[k].default_value = x
    if san:                                                  # vân sần rất nhỏ: bề mặt nhôm phun cát, bớt vẻ nhựa CG
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 90; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = san
        b.inputs["Distance"].default_value = .01; L.new(n.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
    return m
def bo_vl():
    return dict(den=vl("den", "#17181B", .36, .75, san=.12), ghi=vl("ghi", "#6B7077", .32, 1, san=.12), bac=vl("bac", "#D8DADD", .06, 1), dong=vl("dong", "#C77B4A", .25, 1),
                cat=vl("cat", "#B4BAC2", .5, .3), kinh=vl("kinh", "#E4EEFF", .0, 0, 1, ior=1.49), do=vl("do", S.get("nhan_mau", "#E11C28"), .3, .4, phu=.6), bo=vl("bo", "#E9ECEF", .45),
                led=vl("led", "#FFD76A", .5), nhua=vl("nhua", "#101113", .5, 0, san=.1))

# ---------- hình khối (trục Y) ----------
def noi(ten, bm, mat, bo=0., goc=35):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(ten); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(goc)); o = bpy.data.objects.new(ten, me); sc.collection.objects.link(o); me.materials.append(mat)
    if bo:
        m = o.modifiers.new("bo", "BEVEL"); m.width = bo; m.segments = 3; m.limit_method = "ANGLE"; m.angle_limit = math.radians(40)
    return o
def tien(ten, ho_so, mat, cat=False, n=128, bo=0.):
    """Khối tròn xoay quanh Y từ hồ sơ KÍN [(r, y)…]. cat=True: chỉ nửa x ≤ 0, có mặt cắt (nhìn từ +X thấy bên trong)."""
    bm = bmesh.new(); a0, a1 = (90, 270) if cat else (0, 360); k = n // 2 if cat else n; vong = []
    for i in range(k + (1 if cat else 0)):
        a = math.radians(a0 + (a1 - a0) * i / k); vong.append([bm.verts.new((r * math.cos(a), y, r * math.sin(a))) for r, y in ho_so])
    m = len(ho_so)
    for i in range(k):
        A, B = vong[i], vong[(i + 1) % len(vong)]
        for j in range(m): bm.faces.new((A[j], A[(j+1) % m], B[(j+1) % m], B[j]))
    if cat:
        for q in (vong[0], list(reversed(vong[-1]))): bm.faces.new(q).material_index = 1     # mặt cắt sáng màu cho dễ đọc
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    o = noi(ten, bm, mat, bo)
    if cat: o.data.materials.append(mat if mat.name in ("kinh", "dong") else bpy.data.materials["cat"])
    return o
def hop(ten, tam, co, mat, bo=.01, xoay_y=0.):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=co, verts=bm.verts); bmesh.ops.translate(bm, vec=tam, verts=bm.verts)
    if xoay_y: bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(xoay_y, 3, "Y"), verts=bm.verts)
    return noi(ten, bm, mat, bo)
def gop(ten, ds):
    """Nhiều vật → 1 linh kiện (cha rỗng) để tách/di chuyển cùng nhau."""
    e = bpy.data.objects.new(ten, None); sc.collection.objects.link(e)
    for o in ds: o.parent = e
    return e

# ---------- mô hình mẫu: đèn bi LED (không logo, không phải sản phẩm thật) ----------
F_LED, F_CHAN, A_EL, Y_KINH = .75, -.35, .85, -1.45         # tiêu điểm 1 (LED), tiêu điểm 2 (màn chắn), bán trục elip, mặt phẳng thấu kính
C_EL = (F_LED + F_CHAN) / 2; B_EL = math.sqrt(A_EL**2 - ((F_LED - F_CHAN) / 2)**2)
def den_bi(cat=False):
    V = bo_vl(); L = []
    kinh = [(0, -1.36)] + [(.95, -1.36), (.95, -1.44)] + [(.95 * math.cos(math.radians(a)), -1.44 - .52 * math.sin(math.radians(a))) for a in range(6, 90, 6)] + [(0, -1.96)]
    L.append(("Thấu kính", tien("kinh", kinh, V["kinh"], cat)))
    L.append(("Vòng giữ kính", gop("giu", [tien("giu1", [(.96, -1.3), (1.14, -1.3), (1.14, -1.56), (1.06, -1.62), (.97, -1.58)], V["den"], cat, bo=.012),
                                          tien("giu2", [(1.13, -1.40), (1.155, -1.40), (1.155, -1.46), (1.13, -1.46)], V["do"], cat)])))
    vo = [tien("vo1", [(.99, -1.29), (1.10, -1.29), (1.10, -.62), (1.02, -.56), (1.02, -.16), (1.08, -.1), (1.08, .0), (.93, .0), (.93, -.5)], V["den"], cat, bo=.01)]
    for i in range(24):                                      # gân dọc quanh vỏ
        a = math.radians(15 * i + 7.5)
        if not cat or math.sin(a) < -.05: vo.append(hop(f"gan{i}", (0, -.95, 1.105), (.09, .5, .035), V["ghi"], .012, a))
    for i in range(3):                                       # 3 tai bắt vít
        a = math.radians(120 * i + 60)
        if not cat or math.sin(a) < -.05: vo.append(hop(f"tai{i}", (0, -.05, 1.16), (.26, .1, .26), V["den"], .02, a))
    L.append(("Vỏ dẫn sáng", gop("vo", vo)))
    chan = [hop("chan1", (-.42 if cat else 0, F_CHAN, -.42), (.84 if cat else 1.62, .03, .84), V["do" if cat else "ghi"], .008), hop("chan2", (-.3 if cat else 0, F_CHAN + .1, -.80), (.3, .2, .14), V["dong"], .02)]
    L.append(("Màn chắn cos / pha", gop("chan", chan)))
    ngoai, trong = [], []
    for i in range(0, 25):                                   # chóa elip: LED ở tiêu điểm 1, hội tụ về tiêu điểm 2
        y = .06 + (C_EL + A_EL - .035 - .06) * i / 24; r = B_EL * math.sqrt(max(0, 1 - ((y - C_EL) / A_EL)**2)); trong.append((r, y)); ngoai.append((r + .035, y + .008))
    L.append(("Chóa phản xạ", gop("choa", [tien("choa1", trong + ngoai[::-1], V["bac"], cat),
                                           tien("choa2", [(.68, .02), (.92, .02), (.92, .075), (.70, .075)], V["ghi"], cat, bo=.006)])))
    led = [tien("tru", [(0, F_LED + .05), (.10, F_LED + .05), (.10, 1.18), (0, 1.18)], V["dong"], cat), tien("bo", [(0, F_LED + .025), (.15, F_LED + .025), (.15, F_LED + .055), (0, F_LED + .055)], V["bo"], cat)]
    for i in range(3 if cat else 6):
        led.append(hop(f"led{i}", ((-.03 if cat else -.035 + .07 * (i % 2)), F_LED + .012, -.065 + .065 * (i % 3 if cat else i // 2)), (.045, .02, .045), V["led"], .004))
    L.append(("Chip LED", gop("led", led)))
    tan = [tien("tan0", [(0, 1.16), (.98, 1.16), (.98, 1.30), (0, 1.30)], V["ghi"], cat, bo=.012), tien("tan1", [(0, 1.29), (.34, 1.29), (.34, 1.98), (0, 1.98)], V["ghi"], cat)]
    for i in range(28):
        a = 2 * math.pi * (i + .5) / 28
        if not cat or math.sin(a) < -.45: tan.append(hop(f"canh{i}", (0, 1.64, .63), (.035, .68, .66), V["ghi"], .008, a))
    L.append(("Khối tản nhiệt", gop("tan", tan)))
    kq = [tien("kq", [(.88, 2.0), (1.0, 2.0), (1.0, 2.28), (.88, 2.28)], V["nhua"], cat, bo=.012)]
    canh = [tien("truc", [(0, 2.04), (.27, 2.04), (.27, 2.25), (0, 2.25)], V["nhua"], False, bo=.02)]
    for i in range(9):
        bm = bmesh.new(); hang = []
        for j in range(7):
            r = .25 + .60 * j / 6; tw = math.radians(42 - 14 * j / 6); b = .15 + .05 * j / 6
            hang.append([bm.verts.new((s * b * math.cos(tw) + .05 * (j / 6)**2, 2.145 + s * b * math.sin(tw) * .55, r)) for s in (-1, -.3, .3, 1)])
        for j in range(6):
            for k in range(3): bm.faces.new((hang[j][k], hang[j][k+1], hang[j+1][k+1], hang[j+1][k]))
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(2 * math.pi * i / 9, 3, "Y"), verts=bm.verts)
        o = noi(f"cq{i}", bm, V["nhua"]); m = o.modifiers.new("day", "SOLIDIFY"); m.thickness = .018; canh.append(o)
    roto = gop("roto", canh); khung_q = gop("quat", kq + [roto])
    for o in (roto,):                                        # quạt quay đều (nhoè chuyển động tự lo)
        o.rotation_euler = (0, 0, 0); o.keyframe_insert("rotation_euler", frame=F0); o.rotation_euler = (0, 2 * math.pi * round((F1 - F0) / FPS * 2.5), 0)
        o.keyframe_insert("rotation_euler", frame=F1 + 1); tuyen_tinh(o)
    L.append(("Quạt làm mát", khung_q))
    return L

# ---------- nạp mô hình / ảnh ----------
NAP = {".glb": bpy.ops.import_scene.gltf, ".gltf": bpy.ops.import_scene.gltf, ".obj": bpy.ops.wm.obj_import, ".fbx": bpy.ops.import_scene.fbx, ".stl": bpy.ops.wm.stl_import}
def hop_bao(ds):
    bpy.context.view_layer.update(); p = []
    for g in ds:
        for o in [g, *g.children_recursive]:
            if o.type == "MESH": p += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(v[i] for v in p) for i in range(3)]), Vector([max(v[i] for v in p) for i in range(3)])
def nap(path):
    d = os.path.splitext(path)[1].lower()
    if d not in NAP: raise SystemExit(f"Không nạp được {d} — đổi sang .glb/.obj/.fbx/.stl (file .step/.skp: xuất lại từ phần mềm gốc)")
    cu = set(bpy.data.objects); NAP[d](filepath=path); moi = [o for o in bpy.data.objects if o not in cu]
    luoi = [o for o in moi if o.type == "MESH"]
    if not luoi: raise SystemExit("File không có lưới 3D")
    goc = [o for o in moi if o.parent is None]
    while len(goc) == 1 and goc[0].children and goc[0].type != "MESH": goc = list(goc[0].children)   # bỏ các lớp vỏ bọc ngoài
    lo, hi = hop_bao(luoi); k = 2.6 / max(hi - lo); T = Matrix.Rotation(math.radians(S.get("xoay_dau", 0)), 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2)
    mt = {o: T @ o.matrix_world for o in luoi}; nhom = []
    for g in goc:                                            # mỗi nhánh cấp trên cùng = 1 linh kiện
        con = [o for o in [g, *g.children_recursive] if o.type == "MESH"]
        if con: nhom.append((g.name.rsplit(".", 1)[0] if g.name[-3:].isdigit() else g.name, con))
    ra = []
    for t, con in nhom:
        P = gop("lk_" + t, [])
        for o in con:
            o.animation_data_clear(); o.parent = P; o.matrix_parent_inverse.identity(); o.matrix_basis = mt[o]
            if not o.data.materials: o.data.materials.append(vl("mac_dinh", "#6B7077", .35, .9))
        ra.append((t, P))
    for o in moi:
        if o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update(); return ra
def anh(path):
    """Ảnh sản phẩm đã tách nền → tấm đứng nhận sáng (2,5D). Chỉ nghiêng ít độ: ảnh không có mặt sau."""
    im = bpy.data.images.load(path); w, h = im.size; k = 2.7 / max(w, h)
    bm = bmesh.new(); v = [bm.verts.new((x * w * k / 2, 0, z * h * k / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = bm.faces.new(v)
    uv = bm.loops.layers.uv.new("UV")
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
    me = bpy.data.meshes.new("anh"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("anh", me); sc.collection.objects.link(o)
    m = bpy.data.materials.new("anh"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    t = N.new("ShaderNodeTexImage"); t.image = im; em = N.new("ShaderNodeEmission"); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); out = N.new("ShaderNodeOutputMaterial")
    L.new(t.outputs[0], em.inputs[0]); L.new(t.outputs[1], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    me.materials.append(m); sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"   # giữ đúng màu ảnh sản phẩm
    return [("Sản phẩm", o)]

# ---------- keyframe ----------
def duong(o):
    a = o.animation_data; return list(a.action.fcurves) if a and a.action else []
def tuyen_tinh(o):
    for f in duong(o):
        for k in f.keyframe_points: k.interpolation = "LINEAR"
def khoa(o, tt, ds, em="SINE", ra="EASE_IN_OUT"):
    for t, v in ds:
        setattr(o, tt, v); o.keyframe_insert(tt, frame=fr(t))
    for f in duong(o):
        if f.data_path == tt:
            for k in f.keyframe_points: k.interpolation = em; k.easing = ra

# ---------- studio ----------
def nhin(o, d): o.rotation_euler = (Vector(d) - o.location).to_track_quat("-Z", "Y").to_euler()
def den(ten, vt, dich, co, w, mau="#FFFFFF"):
    l = bpy.data.lights.new(ten, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = co; l.energy = w; l.color = hexl(mau)
    o = bpy.data.objects.new(ten, l); sc.collection.objects.link(o); o.location = vt; nhin(o, dich); o.visible_camera = False; return o
def studio(day=-1.25, san=True, quet=True, manh=1., phuong=0):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]
    b.inputs[0].default_value = (*hexl("#20242C" if TOI else "#F2F1EE"), 1); b.inputs[1].default_value = .10 if TOI else .75
    if TOI:                                                  # tia phản xạ thấy môi trường sáng hơn → crôm/kính có khối, không đen kịt
        N, L = w.node_tree.nodes, w.node_tree.links; lp = N.new("ShaderNodeLightPath"); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"
        q.inputs[1].default_value = .9; q.inputs[2].default_value = .10; L.new(lp.outputs["Is Glossy Ray"], q.inputs[0]); L.new(q.outputs[0], b.inputs[1])
    if TOI:                                                  # nền tối: 2 dải sáng mảnh vẽ viền + softbox trên + đèn nền tím than
        den("vienT", (-4.2, 1.2, 1.6), (0, 0, 0), (.5, 5), 420 * manh, "#DDE8FF"); den("vienP", (4.2, 1.6, 1.0), (0, 0, 0), (.4, 5), 360 * manh, "#FFF1E2")
        den("tren", (0, -1.0, 4.6), (0, 0, 0), (4, 1.6), 260 * manh); den("truoc", (-3.4, -6, 2.6), (0, 0, 0), (.9, 5.5), 170 * manh)
        q = den("quet", (-5, -4, 2.2), (0, 0, 0), (.35, 3.6), 330 * manh)
    else:
        den("chinh", (-4, -4.5, 4.5), (0, 0, 0), (4, 3), 620 * manh, "#FFF7EE"); den("phu", (4.6, -3, 2), (0, 0, 0), (3, 3), 230 * manh, "#EEF4FF")
        den("sau", (1.5, 5, 3.6), (0, 0, 0), (1, 4), 380 * manh); q = den("quet", (-5, -4, 2.2), (0, 0, 0), (.4, 3.6), 200 * manh)
    if quet:                                                 # dải sáng lướt qua vật 1 lần/clip
        for t, x in ((0, -5.5), (1, 5.5)):
            q.location = (x, -4, 2.2); nhin(q, (0, 0, 0)); q.keyframe_insert("location", frame=fr(t)); q.keyframe_insert("rotation_euler", frame=fr(t))
    if san and not S.get("mat_na"):
        bm = bmesh.new(); hs = [(q, 0) for q in (3, 6, 9, 12, 14, 16)] + [(18 + 6 * math.sin(math.radians(a)), 6 - 6 * math.cos(math.radians(a))) for a in range(0, 91, 9)] + [(24, z) for z in range(7, 30)]
        n = 192; vg = [[bm.verts.new((q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z + day)) for q, z in hs] for i in range(n)]; bm.faces.new([v[0] for v in vg])
        for i in range(n):                                   # nền vô cực hình lòng chảo: máy đặt hướng nào cũng có phông
            for j in range(len(hs) - 1): bm.faces.new((vg[i][j], vg[(i+1) % n][j], vg[(i+1) % n][j+1], vg[i][j+1]))
        o = noi("san", bm, vl("san", "#0B0C0F" if TOI else "#EDECE9", .3 if TOI else .5, .0), goc=80); o.is_shadow_catcher = R["trong"]
        if TOI and not R["trong"]:
            ca = o.data.color_attributes.new("quang", "FLOAT_COLOR", "POINT"); v = -cau(1, phuong, 0); mau = hexl(S.get("nen_mau", "#565B66"))
            for i, q in enumerate(o.data.vertices):          # quầng sáng nền tính sẵn theo đỉnh: mượt, không nhiễu, không vệt
                x = Vector((q.co.x, q.co.y)); z = q.co.z - day; g = x.normalized().angle(Vector((v.x, v.y)), 0) if x.length else 0
                k = S.get("nen_sang", .42) * math.exp(-(g / .75)**2) * math.exp(-(max(0, z) / 7.5)**2) * min(1, max(0, (x.length - 5) / 13))**2; ca.data[i].color = (*[c * k for c in mau], 1)
            N, L = o.data.materials[0].node_tree.nodes, o.data.materials[0].node_tree.links; at = N.new("ShaderNodeVertexColor"); at.layer_name = "quang"
            L.new(at.outputs[0], N["Principled BSDF"].inputs["Emission Color"]); N["Principled BSDF"].inputs["Emission Strength"].default_value = 1
        if TOI: # đèn chiếu vật không loang vệt lên sàn (light linking)
            q = bpy.data.collections.new("vat_nhan_sang")
            for x in bpy.data.objects:
                if x.type in ("MESH", "CURVE") and x.name != "san": q.objects.link(x)
            for x in bpy.data.objects:
                if x.type == "LIGHT" and x.name not in ("nen", "tren"): x.light_linking.receiver_collection = q

def may(vt, dich, tieu=70, mo=5.6, net=None, ten="cam"):
    c = bpy.data.cameras.new(ten); c.lens = tieu; c.sensor_fit = "HORIZONTAL" if not DOC else "VERTICAL"; c.sensor_width = c.sensor_height = 36
    o = bpy.data.objects.new(ten, c); sc.collection.objects.link(o); sc.camera = o; o.location = vt
    d = bpy.data.objects.new(ten + "_dich", None); sc.collection.objects.link(d); d.location = dich
    k = o.constraints.new("TRACK_TO"); k.target = d; k.track_axis, k.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    n = bpy.data.objects.new(ten + "_net", None); sc.collection.objects.link(n); n.location = net if net is not None else dich
    c.dof.use_dof = True; c.dof.focus_object = n; c.dof.aperture_fstop = mo
    return o, d, n
def cau(kc, phuong, cao):                                    # toạ độ cầu: phương vị 0° = chính diện (−Y), dương = sang phải
    a, e = math.radians(phuong), math.radians(cao); return Vector((kc * math.cos(e) * math.sin(a), -kc * math.cos(e) * math.cos(a), kc * math.sin(e)))
def xa(cao_vat, rong_vat, tieu, day=.62):
    """Khoảng cách để vật chiếm `day` khung theo cạnh chật nhất."""
    ch, cr = 36 * min(1, H / W), 36 * min(1, W / H)
    return max(cao_vat / day / (ch / tieu), rong_vat / day / (cr / tieu))
def ghi_moc(vat):
    """Mỗi khung, mỗi linh kiện: [x tâm, y tâm, y đỉnh, y đáy, x trái, x phải] pixel — lấy trên ĐỈNH LƯỚI thật để chấm nhãn chạm đúng vật."""
    import numpy as np
    luoi = {}
    for ten, g in vat:
        luoi[ten] = []
        for o in [g, *g.children_recursive]:
            if o.type == "MESH":
                v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); luoi[ten].append((o, np.c_[v.reshape(-1, 3), np.ones(len(v) // 3)]))
    ds = []; dg = bpy.context.evaluated_depsgraph_get()
    for f in (R["chi"] or range(F0, F1 + 1)):
        sc.frame_set(f); c = sc.camera; P = np.array(c.calc_matrix_camera(dg, x=W, y=H) @ c.matrix_world.inverted()); d = {"k": f}
        for ten, ob in luoi.items():
            q = np.concatenate([v @ (P @ np.array(o.matrix_world)).T for o, v in ob]); x, y = (q[:, 0] / q[:, 3] + 1) / 2 * W, (1 - q[:, 1] / q[:, 3]) / 2 * H
            cx, cy = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2; gx = np.abs(x - cx) <= max(4, (x.max() - x.min()) * .06); gy = np.abs(y - cy) <= max(4, (y.max() - y.min()) * .12)
            gx = gx if gx.any() else np.abs(x - cx).argsort() < 5; gy = gy if gy.any() else np.abs(y - cy).argsort() < 5
            d[ten] = [round(float(v), 1) for v in (cx, cy, y[gx].min(), y[gx].max(), x[gy].min(), x[gy].max())]
        ds.append(d)
    json.dump(ds, open(os.path.join(R["ra"], "moc.json"), "w", encoding="utf-8"), ensure_ascii=False)

def tim_lk(vat, ten):
    q = [(t, o) for t, o in vat if ten.strip().lower() in t.lower()]
    if not q: raise SystemExit(f"Không có linh kiện '{ten}'. Có: {', '.join(t for t, _ in vat)}")
    return q
def vo_kinh(vat):
    """Biến linh kiện thành vỏ kính trong, sáng viền → thấy ruột bên trong."""
    if not S.get("vo_kinh"): return vat
    m = bpy.data.materials.new("vo_kinh"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .22; tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.93, .96, 1, 1)
    e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*hexl("#BCD2FF"), 1); e.inputs[1].default_value = .55; g = N.new("ShaderNodeBsdfGlossy"); g.inputs[1].default_value = .12; ad = N.new("ShaderNodeAddShader"); mx = N.new("ShaderNodeMixShader"); out = N.new("ShaderNodeOutputMaterial")
    L.new(e.outputs[0], ad.inputs[0]); L.new(g.outputs[0], ad.inputs[1]); L.new(lw.outputs["Fresnel"], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    for ten in S["vo_kinh"].split(","):
        for _, g0 in tim_lk(vat, ten):
            for o in [g0, *g0.children_recursive]:
                if o.type == "MESH":
                    o.visible_shadow = False
                    for i in range(len(o.data.materials)): o.data.materials[i] = m
    return vat
def lay_vat(cat=False): return vo_kinh(lay_goc(cat))
def lay_goc(cat=False):
    v = S.get("vat", "den_bi")
    if v == "den_bi": return den_bi(cat)
    if os.path.splitext(v)[1].lower() in (".png", ".jpg", ".jpeg", ".webp"): return anh(v)
    return nap(v)

# ---------- 1. sản phẩm xoay ----------
def san_pham():
    vat = lay_vat(); la_anh = vat[0][1].name.startswith("anh"); lo, hi = hop_bao([o for _, o in vat])
    g = gop("xoay", []); tam = (lo + hi) / 2; g.location = tam
    bpy.context.view_layer.update()
    for _, o in vat: m = o.matrix_world.copy(); o.parent = g; o.matrix_world = m
    if la_anh: khoa(g, "rotation_euler", [(0, (0, 0, math.radians(-9))), (1, (0, 0, math.radians(9)))])
    else:
        g.rotation_euler = (0, 0, math.radians(S.get("goc_dau", -35))); g.keyframe_insert("rotation_euler", frame=F0)
        g.rotation_euler = (0, 0, math.radians(S.get("goc_dau", -35) + 360 * S.get("vong", 1))); g.keyframe_insert("rotation_euler", frame=F1 + 1); tuyen_tinh(g)   # F1+1 → lặp liền
    d = hi - lo; rong = math.hypot(d.x, d.y) if not la_anh else d.x; studio(day=lo.z - (.02 if la_anh else .004), san=S.get("san", True), quet=S.get("quet", False), manh=.4 if la_anh and not TOI else 1)
    kc = xa(d.z, rong, 75, S.get("day", .60)) + rong / 2; c, dich, net = may(tam + cau(kc, 0, S.get("cao", 12 if not la_anh else 3)), tam, 75, 11, tam)

# ---------- 2. tách rời ----------
def tach_roi():
    vat = lay_vat()
    if len(vat) < 2: raise SystemExit("Mô hình chỉ có 1 khối, không tách được. Cần file 3D mà mỗi linh kiện là 1 vật riêng.")
    hb = {}; 
    for t, o in vat: a, b = hop_bao([o]); hb[t + str(id(o))] = (a, b)
    lo, hi = hop_bao([o for _, o in vat]); d = hi - lo; T = (lo + hi) / 2; huong = S.get("huong") or "xyz"[list(d).index(max(d))]
    khe = S.get("khe", .34) * min(1, 8 / len(vat)); bien = {}
    if huong == "toa":
        for t, o in vat: a, b = hb[t + str(id(o))]; v = (a + b) / 2 - T; bien[id(o)] = v.normalized() * (.5 + v.length) * khe * 3 if v.length > .02 else Vector()
    else:                                                    # xếp dọc trục, khe đều theo KÍCH THƯỚC THẬT từng món
        k = "xyz".index(huong); ds = sorted(vat, key=lambda x: sum(hb[x[0] + str(id(x[1]))][i][k] for i in (0, 1))); con = 0
        for t, o in ds: a, b = hb[t + str(id(o))]; bien[id(o)] = con - a[k]; con += b[k] - a[k] + khe
        tong = con - khe
        for t, o in ds: v = Vector(); v[k] = bien[id(o)] - tong / 2 + T[k] * 0; bien[id(o)] = v
    n = len(vat); t1, t2, t3 = S.get("moc_tach", [.10, .48, .82]); lap = S.get("lap_lai", False)
    tt = S.get("tuan_tu", False); hang = {id(o): i for i, (_, o) in enumerate(sorted(vat, key=lambda x: -bien[id(x[1])].length))}      # tuần tự: món ngoài cùng ra trước
    for i, (t, o) in enumerate(vat):
        if tt:
            p0 = o.location.copy(); p1 = p0 + bien[id(o)]; q = .40 * (t2 - t1); s0 = t1 + (t2 - t1 - q) * hang[id(o)] / max(1, n - 1); s1 = t3 + .10 * (n - 1 - hang[id(o)]) / max(1, n - 1)
            khoa(o, "location", [(0, p0), (s0, p0), (s0 + q, p1)] + ([(s1, p1), (min(1, s1 + .09), p0)] if lap else []), "QUART", "EASE_OUT"); continue
        so = .10 * abs(i - (n - 1) / 2) / n; p0 = o.location.copy(); p1 = p0 + bien[id(o)]     # so le: hai đầu bung trước
        ds = [(0, p0), (max(0, t1 - so), p0), (t2 - so, p1)] + ([(t3 + so, p1), (min(1, t3 + .16 + so), p0)] if lap else [])
        khoa(o, "location", ds, "CUBIC")
        if t in ("Quạt làm mát",): continue
    bpy.context.view_layer.update(); sc.frame_set(round(fr(t2 + .02))); l2, h2 = hop_bao([o for _, o in vat]); d2 = h2 - l2; T2 = (l2 + h2) / 2; sc.frame_set(F0)
    doc_truc = huong == "y"; ph = S.get("phuong", 62 if doc_truc else 25); cao = S.get("cao", 17)
    a = math.radians(ph); be = lambda d: (abs(d.y * math.sin(a)) + abs(d.x * math.cos(a)), d.z + max(abs(d.y * math.cos(a)), d.x) * math.sin(math.radians(cao)))
    if DOC and huong != "z":                                 # khung dọc: dựng trục đứng lên cho kín khung
        g = gop("dung", []); 
        for _, o in vat: o.parent = g
        g.rotation_euler = (-math.pi / 2, 0, 0) if huong == "y" else (0, math.pi / 2, 0); bpy.context.view_layer.update()
        sc.frame_set(round(fr(t2 + .02))); l2, h2 = hop_bao([o for _, o in vat]); d2 = h2 - l2; T2 = (l2 + h2) / 2; sc.frame_set(F0); l0, h0 = hop_bao([o for _, o in vat]); d, T = h0 - l0, (l0 + h0) / 2
        ph, cao = 25, 10; be = lambda d: (d.x, d.z)
    studio(day=min(lo.z, l2.z) - .35, quet=True, manh=1.6, phuong=ph); r1, c1 = be(d); r2, c2 = be(d2); kc1 = xa(c1, r1, 70, .5) + 1.2; kc2 = xa(c2, r2, 70, S.get("day", .78)) + 1.2
    c, dich, net = may(T + cau(kc1, ph, cao), T, 70, 16)
    lia = S.get("lia", 52 if tt and not DOC else 14); kd = [(0, T + cau(kc1, ph - lia, cao)), (t2, T2 + cau(kc2, ph, cao)), (1, T2 + cau(kc2 * .97, ph + 5, cao))]; kt = [(0, T), (t2, T2), (1, T2)]
    if S.get("can_vao"):                                     # đẩy máy vào sát 1 linh kiện sau khi tách xong
        g = tim_lk(vat, S["can_vao"])[0][1]; sc.frame_set(round(fr(t2 + .02))); a0, b0 = hop_bao([g]); sc.frame_set(F0); q = (a0 + b0) / 2; k3 = max(2.6, xa(b0.z - a0.z, max(b0.y - a0.y, b0.x - a0.x), 70, .42) + (b0 - a0).length / 2); t4 = S.get("moc_can", .66)
        kd[2:] = [(t4, T2 + cau(kc2 * .98, ph + 3, cao)), (.93, q + cau(k3, ph - 14, cao + 6)), (1, q + cau(k3 * .97, ph - 11, cao + 6))]; kt[2:] = [(t4, T2), (.93, q), (1, q)]; c.data.dof.aperture_fstop = 2.2
        m = bpy.data.materials.get("led") if S.get("bat_den") else None      # vào tới nơi thì chip LED bật sáng, hắt lên chóa và khối nhôm
        if m:
            e = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; l = bpy.data.lights.new("sang_led", "POINT"); l.shadow_soft_size = .08; l.color = hexl("#FFF1D0"); lo_ = bpy.data.objects.new("sang_led", l); sc.collection.objects.link(lo_); lo_.location = Vector((q.x, a0.y - .06, q.z))
            for t, v in ((0, 0), (.885, 0), (.90, 1), (.908, .15), (.92, 1), (1, 1)): e.default_value = 3 * v; e.keyframe_insert("default_value", frame=fr(t)); l.energy = .5 * v; l.keyframe_insert("energy", frame=fr(t))
    khoa(c, "location", kd); khoa(dich, "location", kt); khoa(net, "location", kt)
    ghi_moc(vat)

# ---------- 3. máy quay điện ảnh ----------
CU = ("day_vao", "lui_ra", "luot_ngang", "vong_cung", "can_cau", "can_canh", "doi_net", "dolly_zoom", "he_sang")
def he_sang(a, b, T, ph):
    """Tắt hết studio, 1 dải sáng mảnh chạy sau lưng vẽ dần đường viền, cuối cú hé 1/3 sáng thân (kiểu teaser nền đen)."""
    f0, f1 = round(fr(a)) if a else F0, round(fr(b)); w = sc.world.node_tree.nodes; san = bpy.data.objects.get("san"); ds = [(o.data, "energy", o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
    for n in w:
        if n.type == "MATH": ds += [(n.inputs[1], "default_value", .9), (n.inputs[2], "default_value", .10)]
    if san and TOI: q = san.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; ds.append((q, "default_value", 1.))
    for o, tt, v in ds:
        for f, k in (((f0 - 1, 1),) if a else ()) + ((f0, 0), (f0 + .55 * (f1 - f0), 0), (f1 - 1, .34)) + (((f1, 1),) if b < .999 else ()): setattr(o, tt, v * k); o.keyframe_insert(tt, frame=f)
        ac = o.id_data.animation_data.action
        for c in ac.fcurves:
            for p in c.keyframe_points:
                if any(abs(p.co[0] - f) < .01 for f in (f0 - 1, f1 - 1)): p.interpolation = "CONSTANT"
    l = den("he3", T - cau(3.2, ph, 0) + Vector((0, 0, 2.7)), T, (3.4, .3), 0, "#CFE0FF"); col = bpy.data.collections.get("vat_nhan_sang")        # viền trên cố định: giữ được dáng khi 2 dải kia đi qua
    if col: l.light_linking.receiver_collection = col
    for f, v in (((f0 - 1, 0),) if a else ()) + ((f0, 0), (f0 + .35 * (f1 - f0), 210), (f1 - 1, 210)) + (((f1, 0),) if b < .999 else ()): l.data.energy = v; l.data.keyframe_insert("energy", frame=f)
    for p in l.data.animation_data.action.fcurves[0].keyframe_points: p.interpolation = "CONSTANT" if abs(p.co[0] - f1 + 1) < .01 else "LINEAR"
    phia = T - cau(1, ph, 0); ngang = Vector((math.cos(math.radians(ph)), math.sin(math.radians(ph)), 0)); lui = (phia - T).normalized()
    for ten, cao, w0, m in (("he1", 1.9, 520, "#E6EEFF"), ("he2", -.2, 260, "#FFE9D6")):
        l = den(ten, T, T, (.22, 2.6), w0, m); so = 1 if ten == "he1" else -1; col = bpy.data.collections.get("vat_nhan_sang")
        if col: l.light_linking.receiver_collection = col
        for k in range(9):
            u = k / 8; f = f0 + (f1 - f0) * u; l.location = T + lui * 2.3 + ngang * (so * (-3.4 + 6.8 * u)) + Vector((0, 0, cao)); nhin(l, T); l.keyframe_insert("location", frame=f); l.keyframe_insert("rotation_euler", frame=f)
        for f, v in (((f0 - 1, 0),) if a else ()) + ((f0, 0), (f0 + .25 * (f1 - f0), w0), (f1 - 1, w0)) + (((f1, 0),) if b < .999 else ()): l.data.energy = v; l.data.keyframe_insert("energy", frame=f)
        for p in l.data.animation_data.action.fcurves[0].keyframe_points: p.interpolation = "CONSTANT" if abs(p.co[0] - f1 + 1) < .01 else "LINEAR"
def dien_anh():
    vat = lay_vat(); lo, hi = hop_bao([o for _, o in vat]); d = hi - lo; T = (lo + hi) / 2; studio(day=lo.z - .004, quet=True)
    truoc = Vector((T.x, lo.y, T.z)); ds = S.get("cu_may") or ["can_canh", "luot_ngang", "vong_cung", "day_vao"]
    ds = [x if isinstance(x, dict) else {"cu": x} for x in ds]; tong = sum(x.get("dai", 1) for x in ds); t = 0; B = max(d.x, d.z); D0 = xa(d.z, d.x, 70, .5) + d.y / 2
    for i, x in enumerate(ds):
        a, b = t, t + x.get("dai", 1) / tong; t = b; cu = x["cu"]; ph = x.get("phuong", (-32, 28, -20, 24)[i % 4]); l = x.get("luc", 1)
        if cu not in CU: raise SystemExit(f"Không có cú máy '{cu}'. Có: {', '.join(CU)}")
        c, dich, net = may((0, 0, 0), T, 70, x.get("khau", 4), ten=f"c{i}"); K = lambda o, *v: khoa(o, "location", [(a, v[0]), (b, v[1])], "SINE")
        if cu == "day_vao": K(c, T + cau(D0 * 1.15, ph, 10), T + cau(D0 * (1.15 - .38 * l), ph * .55, 6)); K(dich, T, T.lerp(truoc, .4)); K(net, truoc, truoc)
        elif cu == "lui_ra": K(c, truoc + cau(B * 1.6, ph * .4, 4), T + cau(D0 * 1.25, ph, 11)); K(dich, truoc, T); K(net, truoc, truoc)
        elif cu == "luot_ngang": K(c, T + cau(D0 * .8, ph, 5) + Vector((-.7 * l, 0, 0)), T + cau(D0 * .8, ph, 5) + Vector((.7 * l, 0, 0))); K(dich, T + Vector((-.45 * l, 0, 0)), T + Vector((.45 * l, 0, 0))); K(net, truoc, truoc)
        elif cu == "vong_cung":
            ks = [(a + (b - a) * j / 8, T + cau(D0, ph - 40 * l + 80 * l * j / 8, 9)) for j in range(9)]; khoa(c, "location", ks, "BEZIER"); net.location = T
        elif cu == "can_cau": K(c, T + cau(D0, ph, 48), T + cau(D0 * .92, ph, 4)); net.location = truoc
        elif cu == "can_canh":
            c.data.lens = 100; K(c, truoc + cau(B * 2.1, ph, 24) + Vector((-.3 * l, 0, 0)), truoc + cau(B * 1.8, ph * .6, 14) + Vector((.3 * l, 0, 0))); q = truoc + Vector((math.copysign(d.x * .2, ph), .45, d.z * .26)); dich.location = q; net.location = q
        elif cu == "doi_net":
            c.data.lens = 90; c.data.dof.aperture_fstop = x.get("khau", .16); v = T + cau(D0 * .8, 48, 10); K(c, v, v * .97); sau = Vector((T.x, hi.y - .2, T.z)); khoa(net, "location", [(a, sau), (a + (b - a) * .35, sau), (a + (b - a) * .7, truoc), (b, truoc)])
        elif cu == "dolly_zoom":
            xa_nhat = min(1.5, 15.5 / D0); K(c, T + cau(D0 * xa_nhat, ph, 6), T + cau(D0 * .55, ph, 6))     # lùi quá 16 là xuyên ra ngoài phông → hình đen
            for tt, k in ((a, xa_nhat), (b, .55)): c.data.lens = 70 * k; c.data.keyframe_insert("lens", frame=fr(tt))
        elif cu == "he_sang": K(c, T + cau(D0 * .84, ph, 8), T + cau(D0 * .72, ph * .8, 6)); he_sang(a, b, T, ph)
        m = sc.timeline_markers.new(f"cu{i}", frame=F0 if i == 0 else round(fr(a))); m.camera = c
    sc.camera = sc.timeline_markers[0].camera

# ---------- 4. nguyên lý ----------
def ong(ten, pts, mat, r=.011):
    c = bpy.data.curves.new(ten, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 2; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.bevel_factor_mapping_end = "SPLINE"; c.materials.append(mat); o = bpy.data.objects.new(ten, c); sc.collection.objects.link(o); o.visible_shadow = False; return o
def lon(o, a, b):
    c = o.data
    for t, v in ((0, 0.), (a, 0.), (b, 1.)): c.bevel_factor_end = v; c.keyframe_insert("bevel_factor_end", frame=fr(t))
    for k in c.animation_data.action.fcurves[0].keyframe_points: k.interpolation = "LINEAR"
    for t, v in ((0, True), (a, False)): o.hide_render = v; o.keyframe_insert("hide_render", frame=fr(t))
def tia():
    """Dò tia THẬT trong mặt phẳng Y–Z: LED (tiêu điểm 1) → phản xạ gương trên elip → mặt phẳng màn chắn (tiêu điểm 2, độ cao u)
    → thấu kính mỏng: hướng ra = −u/f. Phần u < 0 đi lên → màn chắn che u < 0 = cos; hạ màn chắn = pha."""
    f = F_CHAN - Y_KINH; kq = []
    for z0 in (-.075, -.03, .03, .075):
        for g in range(62, 150, 4):
            for dau in (1, -1):
                th = math.radians(g); dy, dz = -math.cos(th), dau * math.sin(th); y0 = F_LED
                a = (dy / A_EL)**2 + (dz / B_EL)**2; b = 2 * ((y0 - C_EL) * dy / A_EL**2 + z0 * dz / B_EL**2); c = ((y0 - C_EL) / A_EL)**2 + (z0 / B_EL)**2 - 1
                s = (-b + math.sqrt(b*b - 4*a*c)) / (2*a); y1, z1 = y0 + s*dy, z0 + s*dz
                if not .08 < y1 < C_EL + A_EL - .06 or (y1 > .72 and abs(z1) < .2): continue
                n = Vector(((y1 - C_EL) / A_EL**2, z1 / B_EL**2)).normalized(); v = Vector((dy, dz)); v = v - 2 * v.dot(n) * n
                if v.x >= -.05: continue
                u = z1 + v.y * (F_CHAN - y1) / v.x; zk = u + v.y / v.x * (Y_KINH - F_CHAN)
                if abs(zk) > .84: continue
                kq.append(dict(p=[(y0, z0), (y1, z1), (F_CHAN, u), (Y_KINH, zk)], u=u, doc=-u / f))
    kq.sort(key=lambda k: k["p"][3][1]); return kq
def nguyen_ly():
    loai = S.get("loai", "cos_pha"); vat = den_bi(cat=True); ten = dict(vat); led = bpy.data.materials["led"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    X = .02
    if loai == "cos_pha":
        t_bat, t_pha = S.get("moc_bat", .12), S.get("moc_pha", .55)
        for t, v in ((0, 0), (t_bat - .02, 0), (t_bat, 18)): led.default_value = v; led.keyframe_insert("default_value", frame=fr(t))
        ch = ten["Màn chắn cos / pha"]; z = ch.location.copy(); khoa(ch, "location", [(0, z), (t_pha - .05, z), (t_pha + .03, z + Vector((0, 0, -.36)))], "CUBIC")
        cos = vl("tia_cos", "#FFE9B8", .5, phat=S.get("sang_tia", 5)); pha = vl("tia_pha", "#8FC4FF", .5, phat=S.get("sang_tia", 5) * 1.1); ds = tia(); xa_y = -7.0
        tr, du = [k for k in ds if k["u"] >= .008], [k for k in ds if k["u"] <= -.008]; so = S.get("so_tia", 9)
        chon = lambda q: [q[round(i * (len(q) - 1) / (so - 1))] for i in range(min(so, len(q)))]
        ket = {"tia_cos": len(tr), "tia_pha": len(du), "cos_doc_lon_nhat": max(k["doc"] for k in tr), "pha_doc_lon_nhat": max(k["doc"] for k in du)}
        json.dump(ket, open(os.path.join(R["ra"], "tia.json"), "w")); print("TIA", ket, flush=True)
        for i, k in enumerate(chon(tr)):
            p = k["p"]; pt = [(X, *q) for q in p] + [(X, xa_y, p[3][1] + k["doc"] * (Y_KINH - xa_y))]; lon(ong(f"c{i}", pt, cos), t_bat, t_bat + .24)
        for i, k in enumerate(chon(du)):
            p = k["p"]; lon(ong(f"d{i}", [(X, *q) for q in p[:3]], cos), t_bat, t_bat + .1)
            lon(ong(f"p{i}", [(X, *p[2]), (X, *p[3]), (X, xa_y, p[3][1] + k["doc"] * (Y_KINH - xa_y))], pha), t_pha, t_pha + .16)
        T, kc, ph = Vector((0, -1.7, 0)), xa(2.6, 8.2, 60, .92), 90
        if DOC: T, kc = Vector((0, -.4, 0)), xa(2.6, 5.4, 60, .95)
    else:                                                    # tan_nhiet: nhiệt từ chip → trụ đồng → cánh nhôm; gió quạt mang nhiệt ra
        m = bpy.data.materials["led"]; led.default_value = 14; rnd = random.Random(7)
        for tn, y_a, y_b in (("dong", F_LED, 1.2), ("ghi", 1.0, 2.0), ("cat", 1.0, 2.0)):
            m = bpy.data.materials[tn].copy(); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]
            geo = N.new("ShaderNodeNewGeometry"); vm = N.new("ShaderNodeVectorMath"); vm.operation = "DISTANCE"; vm.inputs[1].default_value = (0, F_LED + .1, 0)
            mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value, mr.inputs[4].default_value = 1, 0; cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = (*hexl("#FF5A1F"), 1)
            e = cr.color_ramp.elements.new(.45); e.color = (*hexl("#7A1408"), 1)
            L.new(geo.outputs["Position"], vm.inputs[0]); L.new(vm.outputs["Value"], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .9
            for t, v in ((0, .05), (.5, 1.75), (1, 1.75)): mr.inputs[2].default_value = v; mr.inputs[2].keyframe_insert("default_value", frame=fr(t))
            for g in ("Chip LED", "Khối tản nhiệt"):
                for o in ten[g].children_recursive:
                    if o.type == "MESH":
                        for s in o.material_slots:
                            if s.material and s.material.name == tn: s.material = m
        lanh, nong = vl("gio_lanh", "#6FB7FF", .5, phat=4), vl("gio_nong", "#FF7A2E", .5, phat=4); n = S.get("so_hat", 170)
        me = {}
        for tn, mt in (("lanh", lanh), ("nong", nong)):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.026); q = bpy.data.meshes.new(tn); bm.to_mesh(q); bm.free(); q.materials.append(mt); me[tn] = q
        ck = .34                                              # chu kỳ 1 hạt (tỉ lệ clip): vào qua quạt → chạy dọc khe cánh → toả ra ngoài
        for i in range(n):
            a = math.radians(rnd.choice((rnd.uniform(92, 128), rnd.uniform(232, 268)))); r = rnd.uniform(.42, .84); lech = rnd.random() * ck; ux, uz = math.cos(a), math.sin(a)
            D = [Vector((r * ux, 3.5, r * uz)), Vector((r * ux, 2.0, r * uz)), Vector((r * ux, 1.5, r * uz)), Vector(((r + .35) * ux, 1.36, (r + .35) * uz)), Vector((1.42 * ux, 1.22, 1.42 * uz))]
            for tn, doan, u0, u1 in (("lanh", D[:3], 0, .5), ("nong", D[2:], .5, 1)):
                o = bpy.data.objects.new(f"h{tn}{i}", me[tn]); sc.collection.objects.link(o); o.visible_shadow = False; t = lech - ck
                while t < 1:
                    for j, p in enumerate(doan): o.location = p; o.keyframe_insert("location", frame=fr(t + ck * (u0 + (u1 - u0) * j / (len(doan) - 1))))
                    for tt, s in (((t, 1), (t + ck * .5, 0)) if tn == "lanh" else ((t, 0), (t + ck * .5, 1), (t + ck, 0))):
                        if tt < 1.01: o.scale = (s,) * 3; o.keyframe_insert("scale", frame=fr(tt))
                    t += ck
                for f in duong(o):
                    for k in f.keyframe_points: k.interpolation = "CONSTANT" if f.data_path == "scale" else "LINEAR"
        T, kc, ph = Vector((0, 1.35, 0)), xa(2.6, 5.6, 60, .74), 90
    den("ben", (6, 0, 3.5), (0, 0, 0), (4, 2), 260 if loai == "cos_pha" else 110); studio(day=-1.75, quet=False, manh=.9, phuong=90)
    c, dich, net = may(T + cau(kc, ph - 13, 9), T, 60, 32)
    khoa(c, "location", [(0, T + cau(kc, ph - 16, 11)), (1, T + cau(kc * .95, ph - 7, 6))]); ghi_moc(vat)

def xuat_glb():
    den_bi(); sc.frame_set(F0); bpy.ops.export_scene.gltf(filepath=S["ra_glb"], export_animations=False)
dat_render(); {"xuat_glb": xuat_glb, "san_pham": san_pham, "tach_roi": tach_roi, "dien_anh": dien_anh, "nguyen_ly": nguyen_ly}[S["kieu"]]()
if R["chi"]:
    for f in R["chi"]:
        sc.frame_set(f)
        ms = [m for m in sc.timeline_markers if m.camera and m.frame <= f]
        if ms: sc.camera = max(ms, key=lambda m: m.frame).camera
        sc.render.filepath = os.path.join(R["ra"], f"k_{f:04d}"); bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(animation=True)
