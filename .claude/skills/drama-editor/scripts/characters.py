"""Character Bible: ngoại hình cố định (tiếng Anh, đưa thẳng vào prompt), giọng, cử chỉ. Dùng lại giữa các tập qua --series."""
import re, shutil
from common import dump, load, projects_root, sha, slug

LOOK = {
    "female": [("oval face, soft natural makeup", "shoulder-length straight black hair", "slim build", "cream knit cardigan over a white t-shirt", "thin silver necklace"),
               ("round face, light freckles", "black bob haircut with bangs", "petite build", "sage green linen blouse", "small round glasses"),
               ("heart-shaped face, defined brows", "long wavy dark brown hair", "slender build", "dark navy office dress", "pearl earrings")],
    "male": [("square jaw, clean-shaven", "short neat black hair", "medium build", "grey henley t-shirt", "black wristwatch"),
             ("long face, light stubble", "textured crop black hair", "lean build", "olive overshirt over a white tee", "no accessories"),
             ("broad face, clean-shaven", "side-parted black hair", "sturdy build", "light blue office shirt", "thin metal glasses")]}
VOICE = {"female": "vi-VN-HoaiMyNeural", "male": "vi-VN-NamMinhNeural"}
PITCH = [0.0, -1.3, 1.3]          # Edge chỉ có 1 nam + 1 nữ → nhân vật cùng giới lệch cao độ cho khác người


def tag(c):
    """Câu tả ngắn gọn dùng trong prompt ảnh."""
    a = c["appearance"]
    return f"{c['age']} year old Vietnamese {'woman' if c['gender'] == 'female' else 'man'} wearing {a['outfit']}, {a['hair']}, {a['face']}"


def build(prj):
    s = prj.script; series = prj.opt.get("series"); root = projects_root() / "_series" / slug(series) if series else None
    known = {c["name"].lower(): c for c in (load(root / "character_bible.json", {"characters": []})["characters"] if root else [])}
    out = []; n = {"female": 0, "male": 0}
    for c in s["characters"]:
        g = c["gender"]; k = n[g]; n[g] += 1
        if c["name"].lower() in known:
            o = {**known[c["name"].lower()], "id": c["id"], "reused_from_series": series}
            if o.get("reference"):
                f = root / o["reference"]
                if f.exists(): shutil.copy(f, prj.p("characters", f"{c['id']}_ref.png")); o["reference"] = f"characters/{c['id']}_ref.png"; o["reference_locked"] = True
            out.append(o); continue
        f = LOOK[g][k % 3]; m = re.search(r"(\d{2})\s*tuổi", c["description"])
        lines = [e for sc in s["scenes"] for e in sc["elements"] if e["character_id"] == c["id"]]
        out.append(dict(id=c["id"], name=c["name"], gender=g, gender_source=c["gender_source"], age=int(m.group(1)) if m else (27 if g == "female" else 29),
                        age_source="script" if m else "default", description_vi=c["description"],
                        appearance=dict(zip(("face", "hair", "body", "outfit", "accessory"), f)), appearance_source="default",
                        personality="", gestures="", emotional_range=sorted({e["emotion"] for e in lines}),
                        voice=dict(engine="edge-tts", name=VOICE[g], pitch=PITCH[k % 3], clone=False), seed=int(sha(prj.opt.get("series") or prj.id, c["name"]), 16) % 2 ** 31,
                        reference=None))
    names = [s["id"] for s in s["characters"]]
    for i, c in enumerate(out): c["screen_side"] = "left" if i % 2 == 0 else "right"      # trục 180° giữ cố định cả phim
    dump(prj.p("characters", "character_bible.json"), dict(
        characters=out, narrator=dict(id="NARRATOR", voice=dict(engine="edge-tts", name=VOICE["female"], pitch=-0.4, clone=False)),
        note="Nhất quán nhờ ảnh tham chiếu + IP-Adapter + chọn ảnh theo độ giống khuôn mặt; seed một mình KHÔNG bảo đảm giống nhau."))


def save_series(prj):
    """Sau khi có ảnh tham chiếu: cất nhân vật vào kho series cho tập sau."""
    if not prj.opt.get("series"): return
    root = projects_root() / "_series" / slug(prj.opt["series"]); root.mkdir(parents=True, exist_ok=True)
    old = load(root / "character_bible.json", {"characters": []})["characters"]; new = []
    for c in prj.bible["characters"]:
        c = dict(c); f = prj.p("characters", f"{c['id']}_ref.png")
        if f.exists(): c["reference"] = slug(c["name"]) + "_ref.png"; shutil.copy(f, root / c["reference"])
        new.append(c)
    have = {c["name"].lower() for c in new}
    dump(root / "character_bible.json", dict(characters=[c for c in old if c["name"].lower() not in have] + new))
