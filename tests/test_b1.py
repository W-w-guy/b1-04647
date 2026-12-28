# -*- coding: utf-8 -*-
"""pytest — 交付件自检（读包内文件，不 import 引擎）"""
import os, sys, json, re, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATS = ["F%02d" % i for i in range(1, 15)]


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def jd(rel):
    return json.loads(rd(rel))


def sp():
    return jd("spec.json")


def test_brief_three_rounds_and_features():
    t = rd("brief.md")
    assert "R1" in t and "R2" in t and "R3" in t
    for f in FEATS:
        assert f in t, "缺功能点 %s" % f
    assert len(re.sub(r"\s+", "", t)) >= 800


def test_data_schema():
    s = sp(); d = jd("data.json")
    assert d["scene"] == s["scene_key"]
    assert len(d["presets"]) == 6
    assert len(d["inputs"]) == 5
    assert [x["key"] for x in d["inputs"]] == ["a", "b", "c", "d", "e"]
    for p in d["presets"]:
        assert sorted(p) == ["a", "b", "c", "d", "e", "id", "name"], p
        assert 0 <= p["e"] <= 1, p
    # 6 组预设要覆盖 弹性 / 非弹性 / 完全非弹性 三种
    es = [p["e"] for p in d["presets"]]
    assert any(e == 1 for e in es) and any(e == 0 for e in es) and any(0 < e < 1 for e in es)


def test_rubric():
    rows = []
    for line in rd("rubric.md").splitlines():
        t = line.strip()
        if t.startswith("| Q-"):
            rows.append([c.strip() for c in t.strip("|").split("|")])
    assert len(rows) == 24
    kinds = {}
    for r in rows:
        kinds[r[1]] = kinds.get(r[1], 0) + 1
    assert kinds == {"视觉": 6, "功能": 12, "定量": 6}
    for r in rows:
        assert r[4] in ("是", "否"), r
        assert re.search(r"\d", r[2]), r
        assert r[3].strip(), r


def test_reference_files_present():
    for f in ["index.html", "styles.css", "app.js"]:
        assert os.path.getsize(os.path.join(ROOT, "reference", f)) > 0, f


def test_wireframes_present():
    for f in ["wf_input.png", "wf_output.png", "wf_anim.png"]:
        assert os.path.getsize(os.path.join(ROOT, "wireframes", f)) >= 5000, f


def test_sources_sha_matches_disk():
    src = rd("SOURCES.md")
    rels = [r for r in re.findall(r"^\|\s*([\w./-]+)\s*\|", src, re.M) if r not in ("文件", "---")]
    assert sorted(rels) == sorted(["data.json", "wireframes/wf_input.png", "wireframes/wf_output.png", "wireframes/wf_anim.png"])
    for rel in rels:
        h = hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()
        assert h in src, rel
    assert src.count("训练") >= 4 and src.count("改写") >= 4


def test_no_crlf_in_checked_text_files():
    bad = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [x for x in dns if x not in ("__pycache__", ".pytest_cache", "dist", ".git", "docs")]
        for fn in fns:
            if fn.endswith((".py", ".md", ".json", ".js", ".html", ".css", ".txt")):
                b = open(os.path.join(dp, fn), "rb").read()
                if b"\r\n" in b:
                    bad.append(fn)
    assert bad == [], bad


def test_metadata_and_neighbors():
    md = jd("metadata.json"); s = sp(); nb = jd("neighbors.json")
    assert md["code"] == s["code"] and len(md["code"]) == 5
    assert md["scene"] == "phys" and md["type"] == "Visual Coding 物理与工程仿真" and md["rubric_count"] == 24
    assert len(s["keywords"]) >= 3
    for k, v in nb.items():
        assert not (set(s["keywords"]) & set(v)), (k, set(s["keywords"]) & set(v))


def test_gen_is_idempotent():
    import subprocess
    p = os.path.join(ROOT, "data.json")
    before = hashlib.sha256(open(p, "rb").read()).hexdigest()
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gen.py")], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    after = hashlib.sha256(open(p, "rb").read()).hexdigest()
    assert before == after, "gen.py 重跑后 data.json 字节变了"


def test_pack_skips_private_and_docs_in_sums():
    pk = rd("tools/pack.py")
    assert '"docs"' in pk and 'startswith("_")' in pk
    assert "SHA256SUMS" in pk
