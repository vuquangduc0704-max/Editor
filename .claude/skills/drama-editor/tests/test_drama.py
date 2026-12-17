"""Kiểm thử không cần GPU/mạng: đọc kịch bản, storyboard, phụ đề, chặng resume. Chạy: python test_drama.py"""
import json, os, sys, tempfile, unittest, zipfile
from pathlib import Path

T = tempfile.mkdtemp(); os.environ["DRAMA_PROJECTS"] = T; sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import characters, common, drama, script_parser as sp, storyboard, subs

A = """# Im lặng
**Nhân vật:** Hà (nữ, 26 tuổi), Phong (nam, 30 tuổi)
## HOOK
**Hà:** Anh về muộn ba ngày liền rồi!
Phong (mệt mỏi): Anh bận mà em.
## CAO TRÀO
Hà (khóc): Em không cần quà. Em cần **một người ở bên cạnh**, để em kể hôm nay em đã mệt như thế nào, chỉ vậy thôi.
CẢNH 2: NGOẠI - QUÁN CÀ PHÊ - NGÀY
(Phong đặt điện thoại xuống bàn)
## KẾT
Phong (nhẹ nhàng): Anh xin lỗi. Kể anh nghe đi.
Câu hỏi: Lần cuối bạn thật sự lắng nghe là khi nào?
CTA: Gửi clip này cho người bạn thương.
"""


def fake_voice(s):
    o = {}
    for e in (x for c in s["scenes"] for x in c["elements"] if x["type"] != "action"):
        w = e["text"].split(); o[e["id"]] = dict(duration=.3 * len(w), rest=.2, words=[[.3 * i, .3 * i + .28, x] for i, x in enumerate(w)])
    return o


def project(text, pid, **opt):
    p = common.Project(pid); p.make(text, opt); common.dump(p.p("script", "structured_script.json"), sp.parse(text)); characters.build(p)
    common.dump(p.p("assets", "voices", "voice.json"), fake_voice(p.script)); storyboard.build(p); return p


class Parser(unittest.TestCase):
    def test_characters_dialogue_meta(self):
        d = sp.parse(A); els = [e for s in d["scenes"] for e in s["elements"]]; say = [e for e in els if e["type"] == "dialogue"]
        self.assertEqual([c["name"] for c in d["characters"]], ["Hà", "Phong"]); self.assertEqual([c["gender"] for c in d["characters"]], ["female", "male"])
        self.assertEqual([e["text"] for e in say][:2], ["Anh về muộn ba ngày liền rồi!", "Anh bận mà em."]); self.assertEqual(say[2]["keywords"], ["một người ở bên cạnh"])
        self.assertEqual((say[0]["beat"], say[2]["beat"], say[2]["emotion"], say[3]["beat"]), ("hook", "climax", "sad", "ending"))
        self.assertEqual([s["location_key"] for s in d["scenes"]], ["living_room", "cafe"]); self.assertEqual(d["scenes"][1]["int_ext"], "EXT")
        self.assertTrue(d["question"] and d["cta"]); self.assertEqual(d["title"], "Im lặng"); self.assertEqual(d["coverage"]["unmapped"], [])

    def test_prose_becomes_narration(self):
        d = sp.parse("Có những cuộc cãi vã bắt đầu từ im lặng.\nRồi một ngày họ không còn gì để nói."); self.assertEqual({e["type"] for s in d["scenes"] for e in s["elements"]}, {"narration"})

    def test_docx_and_missing(self):
        f = Path(T) / "k.docx"; ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        with zipfile.ZipFile(f, "w") as z: z.writestr("word/document.xml", f"<w:document {ns}><w:body><w:p><w:r><w:t>Lan: Anh ơi.</w:t></w:r></w:p><w:p><w:r><w:t>Minh: Anh nghe.</w:t></w:r></w:p></w:body></w:document>")
        self.assertEqual(sp.read_source(str(f))[0], "Lan: Anh ơi.\nMinh: Anh nghe."); self.assertRaises(FileNotFoundError, sp.read_source, "khong_co.txt")


class Board(unittest.TestCase):
    def setUp(self): self.p = project(A, "t-" + self._testMethodName); self.b = self.p.board

    def test_timeline_contiguous_and_complete(self):
        S = self.b["shots"]; self.assertEqual(S[0]["start"], 0)
        for a, c in zip(S, S[1:]): self.assertAlmostEqual(a["end"], c["start"])
        self.assertEqual(sum(s["frames"] for s in S), round(self.b["total"] * 30)); self.assertEqual(len(self.b["dialogue"]), 4); self.assertTrue(all(.45 < s["end"] - s["start"] < 6.2 for s in S), [round(s["end"] - s["start"], 2) for s in S])
        for a, c in zip(self.b["dialogue"], self.b["dialogue"][1:]): self.assertLessEqual(a["end"], c["start"])

    def test_speaker_mouth_never_frontal(self):
        for s in self.b["shots"]:
            if s["speaker"] in s["subjects"] and s["element"] and s["framing"] not in ("OTS", "TWO", "WIDE"): self.assertIn(s["framing"], ("PROFILE", "BACK", "ECU", "HIDE"), s["id"])

    def test_axis_is_fixed(self): self.assertEqual([c["screen_side"] for c in self.p.bible["characters"]], ["left", "right"])

    def test_subtitles_verbatim(self):
        subs.build(self.p); q = common.load(self.p.p("subtitles", "cues.json")); self.assertTrue(all(len(c["lines"]) <= 2 and max(map(len, c["lines"])) <= 24 for c in q)); self.assertTrue(all(a["end"] <= b["start"] for a, b in zip(q, q[1:])))
        self.assertEqual(" ".join(l for c in q if c["id"] == "D003" for l in c["lines"]), next(e["text"] for s in self.p.script["scenes"] for e in s["elements"] if e["id"] == "D003")); self.assertIn(r"{\c&H4AD8FF&}", self.p.p("subtitles", "subtitles.ass").read_text(encoding="utf-8-sig"))


class Resume(unittest.TestCase):
    def test_skip_done_and_rerun_changed(self):
        p = common.Project("t-resume"); p.make(A, {}); ran = []; real = drama.stage
        def st(prj, s): ran.append(s); real(prj, s)
        drama.stage = st
        try:
            self.assertEqual(drama.go(p, "bible"), 0); self.assertEqual(ran, ["script", "bible"]); drama.go(p, "bible"); self.assertEqual(len(ran), 2)
            b = p.bible; b["characters"][0]["age"] = 33; common.dump(p.p("characters", "character_bible.json"), b); drama.go(p, "bible"); self.assertEqual(len(ran), 2); self.assertEqual(p.bible["characters"][0]["age"], 33)      # sửa tay được giữ
            p.p("input", "script.txt").write_text(A.replace("26 tuổi", "41 tuổi"), encoding="utf-8"); drama.go(p, "bible"); self.assertEqual(ran[2:], ["script", "bible"])
            def boom(prj, s): raise RuntimeError("x")
            drama.stage = boom; p.p(drama.OUT["bible"]).unlink(); self.assertEqual(drama.go(p, "bible"), 1); self.assertEqual(p.state()["stages"]["bible"]["status"], "failed"); drama.stage = st; self.assertEqual(drama.go(p, "bible"), 0)
        finally: drama.stage = real

    def test_series_reuses_character(self):
        p = project(A, "t-s1", series="Nhà Mình"); b = p.bible; b["characters"][0]["appearance"]["hair"] = "short red hair"; common.dump(p.p("characters", "character_bible.json"), b); characters.save_series(p)
        self.assertEqual(project(A, "t-s2", series="Nhà Mình").bible["characters"][0]["appearance"]["hair"], "short red hair")


class Motion(unittest.TestCase):
    def test_nhieu_kich_ban_trong_mot_file(self):
        import script_parser as sp
        t = "Kịch bản 1: Đi đâu?\nChủ đề\nNiềm tin\nCảnh 1 – Hook (0–5s)\nNữ: “Anh đi đâu?”\nCảnh 2 – Cao trào (5–9s)\nNam: “Đi làm.”\nNữ: “Lại đi làm.”\nThông điệp cuối clip:\nHãy nói.\nCTA: Bạn thì sao?\n\nKịch bản 2: Khác\nCảnh 1 – Hook\nNam: “Ừ.”\n"
        E = sp.split_episodes(t); self.assertEqual(len(E), 2); d = sp.parse(E[0]); e = [x for s in d["scenes"] for x in s["elements"]]
        self.assertEqual((d["title"], d["theme"], d["message"], d["cta"]), ("Đi đâu?", "Niềm tin", "Hãy nói.", "Bạn thì sao?")); self.assertEqual([x["text"] for x in e], ["Anh đi đâu?", "Đi làm.", "Lại đi làm."])
        self.assertEqual([x["beat"] for x in e], ["hook", "escalation", "climax"]); self.assertEqual(d["coverage"]["unmapped"], [])

    def test_moc_theo_chu(self):
        import motion_story as ms
        w = [[0, .3, "Em"], [.3, .6, "nhắn"], [.6, .9, "từ"], [.9, 1.2, "trưa,"]]
        self.assertAlmostEqual(ms.when("@từ trưa-0.2", w, 10, 12), 10.4); self.assertEqual(ms.when("@end", w, 10, 12), 12)
        with self.assertRaises(ValueError): ms.when("@không có", w, 10, 12)

    def test_nhip_dao_dien(self):
        import storyboard as sb
        p = project(A, "t-nhip"); ids = [e["id"] for s in p.script["scenes"] for e in s["elements"] if e["type"] != "action"]; vo = {i: dict(duration=2.0, rest=.3) for i in ids}; k = ids[1]
        at = lambda r: {o["id"]: o for o in r}
        lay = lambda pace: at(next(x for x in (lambda q: q if isinstance(q, tuple) else (q,))(sb.schedule(p.script, vo, pace)) if isinstance(x, list)))
        a, b = lay(None), lay({k: {"after": 5.0}}); nx = ids[2]; self.assertAlmostEqual(b[k]["s"], a[k]["s"]); self.assertGreater(b[nx]["s"] - a[nx]["s"], 3)

    def test_chen_lang_vao_giong(self):
        import numpy as np, voice, tempfile
        from scipy.io import wavfile
        f = str(Path(tempfile.mkdtemp()) / "a.wav"); x = np.ones(24000, np.int16) * 5000; x[11000:13000] = 0; wavfile.write(f, 24000, x)
        w = voice.breathe(f, [[0, .45, "Em"], [.55, 1.0, "chờ"]], [["chờ", 1.0]]); self.assertEqual(len(wavfile.read(f)[1]), 48000); self.assertAlmostEqual(w[1][0], 1.55, 1); self.assertEqual([q[2] for q in w], ["Em", "chờ"])

    def test_rut_lang_thua(self):
        import numpy as np, voice, tempfile
        from scipy.io import wavfile
        f = str(Path(tempfile.mkdtemp()) / "a.wav"); x = np.ones(48000 * 3, np.int16) * 5000; x[48000:96000] = 0; wavfile.write(f, 48000, x); voice.tighten(f); self.assertAlmostEqual(len(wavfile.read(f)[1]) / 48000, 2.16, 1)

    def test_thu_muc_du_an(self):
        import os
        from unittest import mock
        with mock.patch.dict(os.environ):
            os.environ.pop("DRAMA_PROJECTS", None)
            with mock.patch.dict(common.CFG, projects="Q:/khong-co"): self.assertEqual(common.projects_root(), common.REPO / "projects" / "drama")      # máy không có ổ đó → về repo

    def test_phu_de_ngat_o_dau_phay(self):
        import subs
        C = subs.chunks([[0, 0, q] for q in "Anh bận không trả lời em, nhưng vẫn đăng story à?".split()], 28, 2, True); self.assertTrue(C[0][-1][2].endswith(","))

    def test_loi_trong_ngoac_kep(self):
        """“…” sau "Nữ nhẹ nhàng lên tiếng:" là lời thoại; tin nhắn trên điện thoại thì không. "Thông điệp cuối video" vào thẻ kết."""
        s = sp.parse("Nhân vật: Nam, Nữ\nCảnh 1\nNam: Chào em.\nNữ: Chào anh.\nNữ nhẹ nhàng lên tiếng:\n“Thôi, đừng đùa nữa.”\nĐiện thoại hiện tin nhắn của bạn trai:\n“Chúc em một ngày tốt.”\nThông điệp cuối video: Hãy lắng nghe.")
        e = [x for q in s["scenes"] for x in q["elements"]]; k = {x["text"].strip("“”"): x["type"] for x in e}; self.assertEqual(k["Thôi, đừng đùa nữa."], "dialogue"); self.assertEqual(k["Chúc em một ngày tốt."], "action"); self.assertIn("lắng nghe", s["message"])

    def test_khong_xe_tu_ghep(self):
        import ngat_chu as nc
        for q in ("Anh cần thời gian để suy nghĩ.", "thời gian và kế hoạch cưới nhé.", "Em sẽ không dùng chuyện chia tay để thử lòng anh nữa."):
            L = nc.xuong_dong(q.split(), len, 30); self.assertEqual(" ".join(L), q); [self.assertEqual(nc.dinh(a.split()[-1], b.split()[0]), 0, L) for a, b in zip(L, L[1:])]

    def test_canh_doi_ve_duoc(self):
        """Mọi cảnh trong mẫu tập 1–10 đều có hàm vẽ; vài cảnh chính vẽ thật ra hình, không trống."""
        import numpy as np, skia, canh, canh_dien, canh_doi, canh_song, ve
        for f in (Path(__file__).parent.parent / "samples").glob("motion_tap*.json"):
            for q in json.loads(f.read_text(encoding="utf-8"))["shots"].values(): [self.assertIn(h.get("kind", "card"), canh.KINDS) for h in q]
        class X: look = {"F": ve.LOOK["female"], "M": ve.LOOK["male"]}; side = {"F": -1, "M": 1}; pair = ("F", "M"); place = "living_room"; mouth = staticmethod(lambda w, t: (0, 0))
        a = np.zeros((1920, 1080, 4), np.uint8); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(1080, 1920), a); c = s.getCanvas()
        for k, p in (("table2", dict(place="street", hold=.1)), ("noodle", dict(who="M")), ("monster", dict(who="M")), ("line", dict(me="M", love="F")), ("sitdown", dict(who="F", comes="M")), ("graded", dict(who="F", other="M", a=.2, b=.5)), ("leavedoor", dict(shut=[1, 2])), ("banquet", dict(prize=.2, crack=.8)), ("carin", dict(touch=.2)), ("tablephone", dict(mode="push")), ("lift", dict(who="F"))):
            c.save(); c.clear(0xFF000000); canh.KINDS[k](c, 1.5, 3, p, X()); c.restoreToCount(1); s.flushAndSubmit(); self.assertGreater(a[:, :, :3].std(), 10, k)


if __name__ == "__main__": unittest.main()
