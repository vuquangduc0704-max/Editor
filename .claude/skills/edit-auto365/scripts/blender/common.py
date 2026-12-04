"""Thư viện chung cho cảnh Blender của edit-auto365 (chạy BÊN TRONG Blender 4.5, `blender -b --factory-startup -P cảnh.py -- @args.json`).
Studio chụp sản phẩm SÁNG: nền vô cực (cyclorama) trắng ấm, đèn 3 điểm area lớn (key softbox + fill + rim) + tấm đen hắt viền (negative fill),
world màu nhẹ (không HDRI ngoài), vật liệu PBR (kính/PET/nano-ceramic/kim loại/keo), camera vật lý 50–85 mm DOF nhẹ, keyframe ease Bezier.
Gu Auto365: KHÔNG chữ, KHÔNG glow/flare/khói/tia, máy quay chỉ tiến/lùi chậm hoặc đứng yên."""
import bpy, bmesh, math, json, sys, os, time
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

# ---------------- args ----------------
def args():
    """Đọc JSON sau `--`: '{...}' hoặc '@đường_dẫn.json'."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv: return {"_render": {}}
    s = argv[0]
    if s.startswith("@"):
        with open(s[1:], encoding="utf-8") as f: return json.load(f)
    return json.loads(s)

def hexrgb(c, default=(0.8, 0.8, 0.8)):
    """'#RRGGBB' | [r,g,b] 0–255 | [r,g,b] 0–1 → tuple tuyến tính (linear) cho Blender."""
    if c is None: c = default
    if isinstance(c, str):
        c = c.lstrip("#"); c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    elif max(c) > 1: c = [x / 255 for x in c]
    s2l = lambda x: x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return tuple(s2l(x) for x in c[:3])

# ---------------- cảnh & render ----------------
def reset():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves):
        for x in list(coll): coll.remove(x)
    return bpy.context.scene

def _gpu(device="AUTO"):
    """Bật GPU Cycles: OptiX → CUDA → CPU. Chỉ bật thiết bị GPU (CPU+GPU lai thường chậm hơn trên RTX)."""
    p = bpy.context.preferences.addons["cycles"].preferences
    order = ["OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"] if device == "AUTO" else [device]
    for t in order:
        if t == "CPU": break
        try:
            p.compute_device_type = t; p.get_devices()
        except Exception: continue
        ds = [d for d in p.devices if d.type == t]
        if ds:
            for d in p.devices: d.use = d.type == t
            return t
    p.compute_device_type = "NONE"; return "CPU"

def setup_render(cfg, scene=None):
    """cfg = args['_render'] từ blender3d.render(). Cycles: GPU, ít sample + adaptive + denoise (OptiX trên GPU, OIDN trên CPU),
    nảy tia vừa đủ, persistent data. Màu: cfg view = "AgX" (mặc định, Filmic nếu bản cũ; look Medium High Contrast — hợp màng trong/kính)
    hoặc "Khronos PBR Neutral" (giữ ĐÚNG màu vật liệu: đỏ 3M không ngả hồng, đen không bạc — hợp vật đặc/sản phẩm)."""
    sc = scene or bpy.context.scene
    W, H = cfg.get("res", (1920, 1080)); a, b = cfg.get("frames", (1, 72))
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = int(W), int(H), 100
    sc.frame_start, sc.frame_end = int(a), int(b); r.fps = int(cfg.get("fps", 24))
    r.film_transparent = bool(cfg.get("alpha", False))
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA" if r.film_transparent else "RGB"
    r.image_settings.color_depth = "8"; r.image_settings.compression = 15
    r.filepath = os.path.join(cfg.get("out_dir", "//render"), "f_####")
    eng = cfg.get("engine", "CYCLES")
    if eng == "EEVEE":
        ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        r.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else "BLENDER_EEVEE"
        e = sc.eevee; e.taa_render_samples = int(cfg.get("samples") or 32)
        for k, v in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
            if hasattr(e, k): setattr(e, k, v)
        dev = "EEVEE"
    else:
        r.engine = "CYCLES"; c = sc.cycles
        dev = _gpu(cfg.get("device", "AUTO")); c.device = "CPU" if dev == "CPU" else "GPU"
        c.samples = int(cfg.get("samples") or 32); c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
        c.use_denoising = True
        dn = cfg.get("denoiser", "OIDN")                     # OIDN (chạy GPU trên RTX) sạch hơn OptiX với màng trong/kim loại; "OPTIX" nhanh hơn chút
        c.denoiser = "OPTIX" if dn == "OPTIX" and dev == "OPTIX" else "OPENIMAGEDENOISE"
        c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        if hasattr(c, "denoising_prefilter"): c.denoising_prefilter = "ACCURATE"
        if hasattr(c, "denoising_quality"): c.denoising_quality = "HIGH"
        if hasattr(c, "denoising_use_gpu"): c.denoising_use_gpu = dev != "CPU"
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 12, 3, 4
        c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 8, 24, 0
        c.caustics_reflective = c.caustics_refractive = False
        c.sample_clamp_indirect = 6.0; c.blur_glossy = 1.0
        if hasattr(c, "use_light_tree"): c.use_light_tree = True
        r.use_persistent_data = True
    vs = sc.view_settings                                    # enum view/look là động → đặt thử, lỗi thì lùi
    view = cfg.get("view", "AgX")
    for v in (view, "AgX", "Filmic", "Standard"):
        try: vs.view_transform = v; break
        except TypeError: continue
    want = cfg.get("look", "Medium High Contrast")
    for lk in (f"{vs.view_transform} - {want}", want, "None"):
        try: vs.look = lk; break
        except TypeError: continue
    vs.exposure = float(cfg.get("exposure", 0.0)); vs.gamma = 1.0
    sc["e365_device"] = dev
    print(f"E365 render: {r.engine} {dev} denoise {getattr(sc.cycles, 'denoiser', '-') if r.engine == 'CYCLES' else '-'} {W}x{H} khung {a}-{b} samples {cfg.get('samples') or 32} view {vs.view_transform}/{vs.look}", flush=True)
    return dev

def world(color="#F4F1EC", strength=0.6, glossy=0.08):
    """World màu đều (ánh sáng môi trường mềm, không HDRI ngoài). Với tia PHẢN XẠ (glossy) world tối đi còn `glossy` × —
    như studio thật tối phía sau máy: vật bóng/đỏ giữ màu đậm, không bị phủ trắng."""
    w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); bpy.context.scene.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = N.get("Background"); bg.inputs[0].default_value = (*hexrgb(color), 1); bg.inputs[1].default_value = strength
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"
    mx.inputs[1].default_value = strength * (glossy - 1); mx.inputs[2].default_value = strength   # = strength·(1 − glossy_ray·(1 − glossy))
    L.new(lp.outputs["Is Glossy Ray"], mx.inputs[0]); L.new(mx.outputs[0], bg.inputs[1])
    return w

def _timer(out_dir):
    """Ghi giây/khung vào out_dir/timing.json (render_pre/post)."""
    st = {"t": None, "frames": []}
    def pre(sc, *_): st["t"] = time.time()
    def post(sc, *_):
        dt = time.time() - st["t"]; st["frames"].append(round(dt, 3))
        print(f"E365 khung {sc.frame_current}: {dt:.2f} s", flush=True)
    def done(sc, *_):
        fr = st["frames"]; d = {"device": sc.get("e365_device", "?"), "engine": sc.render.engine, "frames": fr,
                                "avg_s": round(sum(fr[1:] or fr) / max(len(fr[1:] or fr), 1), 3), "first_s": fr[0] if fr else None}
        with open(os.path.join(out_dir, "timing.json"), "w") as f: json.dump(d, f)
    bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
    bpy.app.handlers.render_complete.append(done)

def render_anim(cfg):
    """Render cả dải khung; cfg['only'] = [khung, …] → chỉ render các khung lẻ đó (soát nhanh, cùng nhịp hoạt cảnh)."""
    out = cfg.get("out_dir", "."); _timer(out); sc = bpy.context.scene
    if cfg.get("only"):
        for f in cfg["only"]:
            sc.frame_set(int(f)); sc.render.filepath = os.path.join(out, f"f_{int(f):04d}")
            bpy.ops.render.render(write_still=True)
        bpy.app.handlers.render_complete[-1](sc)
    else:
        bpy.ops.render.render(animation=True)

# ---------------- hình khối ----------------
def link(o):
    bpy.context.scene.collection.objects.link(o); return o

def smooth(me, angle=35):
    for p in me.polygons: p.use_smooth = True
    if hasattr(me, "set_sharp_from_angle"): me.set_sharp_from_angle(angle=math.radians(angle))

def cyclorama(color="#EEEAE4", width=30, depth=14, height=10, radius=3.5, rough=0.55, back=-4.0, name="Cyc", front=None):
    """Nền vô cực: sàn + cung tròn bán kính `radius` + tường sau (mặt cong không có đường chân trời). Tường ở y = back.
    front = toạ độ y mép trước sàn (đặt ngay SAU máy quay: không có mặt sáng phía sau máy → vật bóng không bị phủ trắng)."""
    if front is not None: depth = max(1.0, front - back - radius)
    prof = [(y, 0.0) for y in (depth, depth / 2, 0.0)]
    n = 16
    for i in range(1, n + 1):
        t = i / n * math.pi / 2; prof.append((-radius * math.sin(t), radius - radius * math.cos(t)))
    prof.append((-radius, height))
    bm = bmesh.new(); rows = []
    for x in (-width / 2, width / 2):
        rows.append([bm.verts.new((x, y + back + radius, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me, 80)
    o = link(bpy.data.objects.new(name, me))
    o.data.materials.append(mat_basic(name + "_mat", color, rough=rough, spec=0.3))
    if bpy.context.scene.render.film_transparent: o.is_shadow_catcher = True   # nền trong suốt: chỉ giữ bóng đổ (ghép CapCut)
    return o

def rounded_rect(w, d, r, seg=8):
    r = max(0.0, min(r, w / 2 - 1e-4, d / 2 - 1e-4)); pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def slab(name, w, d, t, r=0.06, bevel=None, seg=8):
    """Tấm mỏng bo góc (rộng w theo X, sâu d theo Y, dày t theo Z, tâm ở gốc). Bevel cạnh nhỏ để bắt sáng (cạnh sắc 100 % trông giả).
    Mặt trên/dưới = vật liệu slot 0, mặt cạnh = slot 1 (gắn 2 vật liệu; chỉ gắn 1 thì cạnh dùng chung)."""
    bm = bmesh.new(); pts = rounded_rect(w, d, r, seg)
    bot = [bm.verts.new((x, y, -t / 2)) for x, y in pts]; top = [bm.verts.new((x, y, t / 2)) for x, y in pts]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n; f = bm.faces.new((bot[i], bot[j], top[j], top[i])); f.material_index = 1   # mặt cạnh → vật liệu 1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    bw = t * 0.3 if bevel is None else bevel
    if bw > 0:
        m = o.modifiers.new("bevel", "BEVEL"); m.width = bw; m.segments = 3; m.limit_method = "ANGLE"
        m.angle_limit = math.radians(60); m.harden_normals = False
    smooth(me, 40)
    return o

def cylinder(name, r, h, verts=96, bevel=0.01, z0=0.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, z0 + h / 2))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me))
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL"); m.width = bevel; m.segments = 4; m.limit_method = "ANGLE"
    smooth(me, 40); return o

# ---------------- vật liệu ----------------
def _set(node, name, val):
    if name in node.inputs: node.inputs[name].default_value = val

def mat_basic(name, color, rough=0.5, metal=0.0, spec=0.5, coat=0.0, coat_rough=0.05, transmission=0.0, ior=1.5, alpha=1.0):
    """Principled BSDF thuần (nhựa, sơn, gốm, kim loại…)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    _set(p, "Base Color", (*hexrgb(color), 1)); _set(p, "Roughness", rough); _set(p, "Metallic", metal)
    _set(p, "Specular IOR Level", spec); _set(p, "Coat Weight", coat); _set(p, "Coat Roughness", coat_rough)
    _set(p, "Transmission Weight", transmission); _set(p, "IOR", ior); _set(p, "Alpha", alpha)
    m.diffuse_color = (*hexrgb(color), 1)
    return m

def mat_film(name, color="#FFFFFF", opacity=0.08, rough=0.04, metal=0.0, ior=1.5, edge=None, coat=0.0):
    """Lớp màng mỏng (PET, keo, lớp phủ, gốm nano, kim loại phún xạ): thân = Transparent (màu nhuộm) ↔ Principled theo opacity,
    + phản xạ gương theo Fresnel chỉ ở mặt trước.
    Nhẹ và sạch nhiễu hơn kính khúc xạ thật (không tốn transmission bounce), đúng cảm giác tấm phim mỏng: trong ở chính diện,
    phản chiếu mạnh dần ở góc xiên. opacity = phần 'đặc' ở chính diện (0 = trong veo, 1 = đục). edge = màu cạnh (mặc định = color)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; out = N["Material Output"]
    col = hexrgb(color)
    _set(p, "Base Color", (*col, 1)); _set(p, "Roughness", rough); _set(p, "Metallic", metal); _set(p, "IOR", ior)
    _set(p, "Coat Weight", coat); _set(p, "Coat Roughness", 0.03)
    tr = N.new("ShaderNodeBsdfTransparent")
    tint = list(col) if metal < 0.5 else [min(1.0, 0.15 + 0.6 * c) for c in col]
    tr.inputs[0].default_value = (*tint, 1)
    body = N.new("ShaderNodeMixShader"); body.inputs[0].default_value = opacity           # thân: trong ↔ đặc theo opacity
    L.new(tr.outputs[0], body.inputs[1]); L.new(p.outputs[0], body.inputs[2])
    try: gl = N.new("ShaderNodeBsdfGlossy")
    except RuntimeError: gl = N.new("ShaderNodeBsdfAnisotropic")
    gl.inputs[0].default_value = (1, 1, 1, 1) if metal < 0.5 else (*col, 1); gl.inputs["Roughness"].default_value = rough
    fr = N.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = ior       # phản xạ gương theo góc nhìn (mặt trước)
    geo = N.new("ShaderNodeNewGeometry"); front = N.new("ShaderNodeMath"); front.operation = "SUBTRACT"
    front.inputs[0].default_value = 1.0; L.new(geo.outputs["Backfacing"], front.inputs[1])          # mặt sau: không phản xạ toàn phần
    rf = N.new("ShaderNodeMath"); rf.operation = "MULTIPLY"; L.new(fr.outputs[0], rf.inputs[0]); L.new(front.outputs[0], rf.inputs[1])
    mix = N.new("ShaderNodeMixShader"); L.new(rf.outputs[0], mix.inputs[0]); L.new(body.outputs[0], mix.inputs[1]); L.new(gl.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"): m.surface_render_method = "DITHERED"
    if hasattr(m, "blend_method"): m.blend_method = "HASHED"
    m.diffuse_color = (*col, 1)
    return m

# preset vật liệu lớp phim (kind → hàm). Màu có thể đè bằng "color" trong args.
FILM_KINDS = {
    "hardcoat": dict(color="#CFE4EE", opacity=0.12, rough=0.03),        # lớp chống trầy: trong, bóng
    "pet":      dict(color="#CFE6E1", opacity=0.10, rough=0.02),                  # PET trong suốt
    "ceramic":  dict(color="#2B3139", opacity=0.72, rough=0.20, metal=0.2),       # nano-ceramic: xám khói, ánh mờ
    "metal":    dict(color="#B9BEC4", opacity=0.55, rough=0.16, metal=1.0),       # kim loại phún xạ: bạc, bán trong
    "adhesive": dict(color="#EBD3A0", opacity=0.22, rough=0.25),                  # keo dán: hơi ngà, mờ nhẹ
    "liner":    dict(color="#C9D6E2", opacity=0.75, rough=0.40),                  # màng lót: xanh xám nhạt (tách khỏi nền trắng)
    "red":      dict(color="#E2202A", opacity=0.75, rough=0.30, coat=0.5),        # nhấn đỏ 3M (dùng tiết chế)
    "dark":     dict(color="#1C1E22", opacity=0.80, rough=0.25),                  # lớp tối / nhuộm đậm
}

def mat_kind(name, kind="pet", color=None, opacity=None, rough=None):
    """→ (vật liệu mặt, vật liệu cạnh). Cạnh tấm trong = đặc hơn, đậm hơn (như mép kính nhìn xanh đậm) → khối rõ trên nền trắng."""
    k = dict(FILM_KINDS.get(kind, FILM_KINDS["pet"]))
    if color is not None: k["color"] = color
    if opacity is not None: k["opacity"] = opacity
    if rough is not None: k["rough"] = rough
    face = mat_film(name, **k)
    e = dict(k); c = hexrgb(k["color"]); e["opacity"] = max(0.85, k["opacity"]); e["rough"] = max(0.08, k["rough"])
    e["color"] = [round(255 * (x * 0.55) ** (1 / 2.2)) for x in c]            # tối hơn ~ mép kính
    return face, mat_film(name + "_edge", **e)

# ---------------- ánh sáng ----------------
def area(name, loc, target, size=(3, 2), power=500, color="#FFFFFF", spread=None, shape="RECTANGLE", visible_glossy=True):
    li = bpy.data.lights.new(name, "AREA"); li.shape = shape; li.size = size[0]; li.size_y = size[1]
    li.energy = power; li.color = hexrgb(color)
    if spread is not None: li.spread = math.radians(spread)
    o = link(bpy.data.objects.new(name, li)); o.location = loc; look_at(o, target)
    o.visible_glossy = visible_glossy
    return o

def studio(target=(0, 0, 0.3), scale=1.0, key=1.0, fill=0.35, rim=0.8, top=0.4, warm="#FFF6EC", cool="#EEF4FF", flags=True,
           reflect=1.0, power=1.0, bg=0.0, back=-4.0):
    """Đèn 3 điểm chụp sản phẩm (đơn vị W cho cảnh ~1–2 m): key = softbox lớn trước-trái-cao (ánh sáng chính mềm),
    fill = tấm lớn phải yếu (mở bóng), rim = dải hẹp sau-cao (viền tách vật khỏi nền), top = tấm trần mềm.
    flags = 2 tấm đen ngoài khung (camera không thấy) cho vật trong suốt/kim loại có viền tối → rõ khối (negative fill).
    reflect < 1: đèn key/fill/top KHÔNG hiện trong phản xạ (chỉ rim giữ vệt viền) → vật bóng màu đậm (đỏ 3M, đen bóng) không bị
    loang trắng cả mặt; 1 = đúng vật lý (hợp kính/màng trong cần vệt phản chiếu).
    power = hệ số chung đèn chiếu VẬT; bg > 0 = thêm đèn rọi riêng tường nền (sau vật, không hiện trong phản xạ) →
    phơi sáng đúng cho vật (màu đậm không cháy) mà nền vẫn trắng — đúng cách chụp packshot."""
    key, fill, rim, top = key * power, fill * power, rim * power, top * power
    s, t = scale, Vector(target)
    L = {
        "key": area("Key", t + Vector((-2.6, 2.4, 2.6)) * s, t, (2.6 * s, 1.8 * s), 900 * key * s * s, warm),
        "fill": area("Fill", t + Vector((3.2, 2.0, 1.2)) * s, t, (3.0 * s, 2.0 * s), 900 * fill * s * s, cool),
        "rim": area("Rim", t + Vector((1.6, -2.8, 2.4)) * s, t, (0.6 * s, 2.6 * s), 700 * rim * s * s, "#FFFFFF"),
        "top": area("Top", t + Vector((0, 0.4, 3.4)) * s, t, (3.0 * s, 3.0 * s), 500 * top * s * s, "#FFFFFF"),
    }
    if reflect < 1:
        for k in ("key", "fill", "top"): L[k].visible_glossy = False
    if bg > 0:
        wall = Vector((0, back, 1.2 * s))
        L["bg"] = area("BgLight", Vector((0, t.y - 0.6 * s, t.z + 2.6 * s)), wall, (8.0, 3.0), 2500 * bg, "#FFFFFF")
        L["bg"].visible_glossy = False; L["bg"].visible_diffuse = True
    if flags:
        for nm, pos in (("FlagL", (-3.0, 0.6, 0.8)), ("FlagR", (3.0, -0.4, 0.8))):
            bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
            me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(nm, me))
            o.location = t + Vector(pos) * s; o.scale = (0.9 * s, 1.6 * s, 1); look_at(o, t, up="Y", axis="Z")
            o.data.materials.append(mat_basic(nm + "_m", "#0A0A0B", rough=0.9, spec=0.0))
            o.visible_camera = False; o.visible_shadow = False; o.visible_diffuse = False
        L["flags"] = True
    return L

# ---------------- camera ----------------
def look_at(o, target, up="Y", axis="-Z"):
    d = Vector(target) - o.location
    if d.length < 1e-6: return
    o.rotation_mode = "XYZ"; o.rotation_euler = d.to_track_quat(axis.replace("-", "-") if axis != "-Z" else "-Z", up).to_euler()

def camera(loc, target, lens=70, fstop=5.6, dof=True, sensor=36, level=False, name="Cam"):
    """Camera vật lý. level=True: thân máy nằm ngang (pitch 0) và dùng shift_y đưa vật vào khung → đường dọc thẳng
    (phối cảnh 2 điểm, kiểu chụp kiến trúc/sản phẩm cao). DOF nhẹ: f/5.6–8 lấy nét vào target."""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = sensor; cd.sensor_fit = "HORIZONTAL"
    cd.clip_start, cd.clip_end = 0.05, 200
    o = link(bpy.data.objects.new(name, cd)); o.location = loc; bpy.context.scene.camera = o
    aim(o, target, level)
    cd.dof.use_dof = bool(dof); cd.dof.aperture_fstop = fstop; cd.dof.aperture_blades = 7
    cd.dof.focus_distance = (Vector(target) - Vector(loc)).length
    return o

def aim(o, target, level=False):
    t = Vector(target); d = t - o.location
    if not level:
        look_at(o, t); o.data.shift_y = 0; return
    yaw = math.atan2(d.y, d.x) - math.pi / 2
    o.rotation_mode = "XYZ"; o.rotation_euler = (math.pi / 2, 0, yaw)
    horiz = math.hypot(d.x, d.y)
    o.data.shift_y = (d.z / max(horiz, 1e-6)) * o.data.lens / o.data.sensor_width

def dolly(cam, f0, f1, amount=0.06, target=None):
    """Máy TIẾN chậm (amount > 0) hoặc LÙI (amount < 0) theo hướng nhìn, ease in-out. Không xoay, không lắc."""
    p0 = cam.location.copy()
    t = Vector(target) if target is not None else p0 + cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    p1 = p0 + (t - p0) * amount
    key(cam, "location", [(f0, p0), (f1, p1)])
    if target is not None:
        cam.data.dof.focus_distance = (t - p0).length
        cam.data.keyframe_insert("dof.focus_distance", frame=f0)
        cam.data.dof.focus_distance = (t - p1).length
        cam.data.keyframe_insert("dof.focus_distance", frame=f1); _ease_all(cam.data)

# ---------------- keyframe ease ----------------
def _ease_all(idb, ease="AUTO_CLAMPED"):
    ad = idb.animation_data
    if not ad or not ad.action: return
    fcs = ad.action.fcurves if hasattr(ad.action, "fcurves") else []
    if not fcs and hasattr(ad.action, "layers"):           # action phân lớp (4.4+)
        fcs = [fc for L in ad.action.layers for s in L.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = ease
        fc.update()

def key(o, path, kfs, index=-1):
    """kfs = [(frame, value), …] → keyframe Bezier 'easy ease' (tay cầm phẳng ở mỗi khoá: khởi động/dừng mềm)."""
    for f, v in kfs:
        setattr(o, path, v); o.keyframe_insert(path, frame=f, index=index)
    _ease_all(o)

def smoothstep(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

# ---------------- chiếu 2D ----------------
def project(cam, co, scene=None):
    """Toạ độ thế giới → pixel màn hình (gốc trên-trái, như Pillow). Trả (x, y, độ_sâu)."""
    sc = scene or bpy.context.scene; v = world_to_camera_view(sc, cam, Vector(co))
    return [round(v.x * sc.render.resolution_x, 1), round((1 - v.y) * sc.render.resolution_y, 1), round(v.z, 3)]

def bbox_world(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi
