import json
import os
import py_compile
import re
import subprocess
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "description",
    "version",
    "author",
    "homepage",
    "repository",
    "suggestedPrompts",
}


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def run_cli(rel_path, args=None, stdin_text=None):
    script = os.path.join(REPO_ROOT, rel_path)
    return subprocess.run(
        [sys.executable, script] + (args or []),
        input=stdin_text,
        text=True,
        encoding="utf-8",
        capture_output=True,
    )


class RepoIntegrityTests(unittest.TestCase):
    def test_json_files_and_plugin_manifest(self):
        manifest = read_json(os.path.join(REPO_ROOT, "plugin.json"))
        self.assertEqual(set(manifest.keys()) - ALLOWED_PLUGIN_KEYS, set())
        self.assertEqual(len(manifest.get("suggestedPrompts", [])), 3)

        for dirpath, _, files in os.walk(REPO_ROOT):
            if ".git" in dirpath or "__pycache__" in dirpath:
                continue
            for fn in files:
                p = os.path.join(dirpath, fn)
                if fn.endswith(".json"):
                    with self.subTest(json_file=os.path.relpath(p, REPO_ROOT)):
                        read_json(p)
                elif fn.endswith(".py"):
                    with self.subTest(py_file=os.path.relpath(p, REPO_ROOT)):
                        py_compile.compile(p, doraise=True)

    def test_skills_frontmatter(self):
        skills_dir = os.path.join(REPO_ROOT, "skills")
        dirs = sorted(d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d)))
        self.assertEqual(len(dirs), 13)
        for d in dirs:
            md_path = os.path.join(skills_dir, d, "SKILL.md")
            self.assertTrue(os.path.isfile(md_path), f"Missing SKILL.md in {d}")
            txt = read_text(md_path)
            m = re.match(r"^---\r?\n(.*?)\r?\n---", txt, re.DOTALL)
            self.assertIsNotNone(m, f"Missing YAML frontmatter in {d}")
            fm = m.group(1)
            nm = re.search(r"^name:\s*(\S+)", fm, re.M)
            self.assertIsNotNone(nm, f"Missing name in {d}")
            self.assertEqual(nm.group(1).strip("'" + '"'), d)
            self.assertRegex(fm, r"(?m)^description:\s*\S+")

    def test_rubric_and_slop_lexicon(self):
        rubric_path = None
        for dirpath, _, files in os.walk(os.path.join(REPO_ROOT, "skills")):
            if "rubric.json" in files:
                rubric_path = os.path.join(dirpath, "rubric.json")
                break
        self.assertIsNotNone(rubric_path)
        rubric = read_json(rubric_path)
        self.assertEqual(sum(item["points"] for item in rubric["items"]), 100)

        slop = read_json(os.path.join(REPO_ROOT, "skills", f"yt-human", "slop.json"))
        phrase_keys = {p["find"].lower() for p in slop["phrases"]}
        self.assertIn("di era digital saat ini", phrase_keys)
        self.assertIn("tanpa basa-basi lagi", phrase_keys)
        for s in slop["structures"]:
            re.compile(s["regex"], re.MULTILINE)

class YouTubeCliTests(unittest.TestCase):
    def test_title_and_short_regexes(self):
        titles = read_json(os.path.join(REPO_ROOT, "skills/yt-title/titles.json"))
        self.assertEqual(len(titles["titles"]), 24)
        for item in titles["titles"]:
            re.compile(item["match"], re.IGNORECASE)

        hooks = read_json(os.path.join(REPO_ROOT, "skills/yt-short/hooks.json"))
        self.assertEqual(len(hooks["hooks"]), 26)
        for item in hooks["hooks"]:
            re.compile(item["match"], re.IGNORECASE)

    def test_titlescore_and_hookscore(self):
        rt = run_cli("skills/yt-title/titlescore.py", ["--title", "Rugi Rp 5 Juta Gara-Gara Salah Pilih Kamera Pemula", "--json"])
        self.assertEqual(rt.returncode, 0)
        self.assertEqual(json.loads(rt.stdout)["verdict"], "STRONG")

        rh = run_cli("skills/yt-short/hookscore.py", ["--hook", "Jangan buang Rp 500rb sebelum kamu cek 3 angka ini.", "--json"])
        self.assertEqual(rh.returncode, 0)
        self.assertEqual(json.loads(rh.stdout)["verdict"], "STRONG")

    def test_beats_desc_swipe_and_humanizer(self):
        long_txt = "Rugi Rp 5 juta bikin aku kapok salah beli kamera.\nHari ini kamu lihat 3 angka nyata.\nPertama soal sensor dan ISO."
        rl = run_cli("skills/yt-script/beats.py", ["--mode", "long", "--json"], stdin_text=long_txt)
        self.assertEqual(rl.returncode, 0)
        self.assertEqual(json.loads(rl.stdout)["mode"], "long")

        rs_short = run_cli("skills/yt-script/beats.py", ["--mode", "short", "--target", "12", "--json"], stdin_text=long_txt)
        self.assertEqual(rs_short.returncode, 0)
        self.assertEqual(json.loads(rs_short.stdout)["mode"], "short")

        desc = "Cek daftar 3 kamera pemula tanpa buang Rp 5 juta: https://lynk.id/al_zy\n\n0:00 Masalah kamera pemula\n1:15 Uji low light\n3:40 Biaya lensa total\n\n#kamera #pemula #videografi"
        rdesc = run_cli("skills/yt-desc/description.py", ["--keywords", "kamera pemula", "--json"], stdin_text=desc)
        self.assertIn(rdesc.returncode, (0, 1))
        self.assertIn(json.loads(rdesc.stdout)["verdict"], ("READY", "REVIEW"))

        tsv = "channel\tsubscribers\tmedian\tviews\ttitle\n@c1\t10000\t3000\t120000\tI Replaced Photoshop With Photopea for 30 Days\n@c2\t50000\t40000\t45000\tMy desk setup"
        rsw = run_cli("skills/yt-viral/swipe.py", ["--json"], stdin_text=tsv)
        self.assertEqual(rsw.returncode, 0)
        self.assertEqual(json.loads(rsw.stdout)["n"], 2)

        rhu = run_cli("skills/yt-human/humanize.py", ["--json"], stdin_text="Tanpa basa-basi lagi — hey guys welcome back to my channel!")
        self.assertEqual(rhu.returncode, 0)
        cleaned = json.loads(rhu.stdout)["text"]
        self.assertNotIn("\u2014", cleaned)
        self.assertNotIn("tanpa basa-basi lagi", cleaned.lower())

        rde = run_cli("skills/yt-human/detect.py", ["--json"], stdin_text="Aku rugi Rp 5 juta gara-gara salah beli kamera. Untung masih sempat jual lagi di minggu kedua. Ini 3 angka yang bikin beda.")
        self.assertIn(rde.returncode, (0, 1))
        self.assertGreaterEqual(json.loads(rde.stdout)["human_score"], 60)


if __name__ == "__main__":
    unittest.main()
