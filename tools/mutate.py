# -*- coding: utf-8 -*-
"""mutate.py — 6 处变异：改坏引擎后 verify 必须变红（临时副本，不动交付树）
用法: python tools/mutate.py
"""
import os, sys, json, shutil, tempfile, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MUT = [
    ("M01", "reference/app.js",
     "    var nv1 = ((a - e * b) * c + (1 + e) * b * d) / tot;",
     "    var nv1 = ((a - e * b) * c + (1 + e) * b * d) / (tot * 2);",
     "甲车末速公式少乘系数 -> V11 必红"),
    ("M02", "reference/app.js",
     "    var p1 = a * nv1 + b * nv2;",
     "    var p1 = 0;",
     "碰后动量直接写 0 -> V22/V11 必红"),
    ("M03", "reference/app.js",
     "    var k1 = 0.5 * a * nv1 * nv1 + 0.5 * b * nv2 * nv2;",
     "    var k1 = k0;",
     "碰后动能直接等于碰前 -> V14/V23 必红"),
    ("M04", "reference/app.js",
     "        state.hits += 1;",
     "        state.hits += 0;",
     "碰撞不计数 -> V17 必红"),
    ("M05", "reference/app.js",
     "    if (e > 1) { e = 1; el(\"in_e\").value = 1; }",
     "    if (e > 1) { }",
     "恢复系数越界不夹回 -> V20 必红"),
    ("M06", "reference/app.js",
     "    if (!isFinite(a) || a <= 0) { err = \"质量必须大于 0\"; }",
     "    if (false) { err = \"质量必须大于 0\"; }",
     "质量为 0 不再报错 -> V21 必红"),
]




MUT_BOUNCE = [
    ("M01", "reference/app.js",
     "      hs.push(k <= kmax ? h0 * Math.pow(e, 2 * k) : null);",
     "      hs.push(k <= kmax ? h0 * Math.pow(e, k) : null);",
     "反弹高度用 e^k 而不是 e^(2k) -> V11 必红"),
    ("M02", "reference/app.js",
     '    if (e >= 1) { return "完全弹性弹跳"; }',
     '    if (e > 99) { return "完全弹性弹跳"; }',
     "e=1 时徽标不再显示完全弹性 -> V14 必红"),
    ("M03", "reference/app.js",
     '    if (e <= 0) { return "完全不弹"; }',
     '    if (e <= -1) { return "完全不弹"; }',
     "e=0 时徽标不再显示完全不弹 -> V15 必红"),
    ("M04", "reference/app.js",
     "          state.vy = -state.vy * e;\n          state.hits += 1;",
     "          state.vy = -state.vy * e;\n          state.hits += 0;",
     "弹跳不计数 -> V17 必红"),
    ("M05", "reference/app.js",
     '    if (e > 1) { e = 1; el("in_e").value = 1; }',
     '    if (e > 1) { }',
     "恢复系数越界不夹回 -> V20 必红"),
    ("M06", "reference/app.js",
     '    if (!isFinite(a) || a <= 0) { err = "质量必须大于 0"; }',
     '    if (false) { err = "质量必须大于 0"; }',
     "质量为 0 不再报错 -> V21 必红"),
]


def run_verify(dst):
    r = subprocess.run([sys.executable, os.path.join(dst, "tools", "verify.py")], cwd=dst,
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    return r.returncode, r.stdout


def main():
    sp = json.load(open(os.path.join(ROOT, "spec.json"), encoding="utf-8"))
    MUTSEL = MUT_BOUNCE if sp.get("scene_key") == "bounce" else MUT
    caught = missed = invalid = 0
    for mid, rel, old, new, desc in MUTSEL:
        tmp = tempfile.mkdtemp(prefix="b1_mut_")
        dst = os.path.join(tmp, "pkg")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "dist", "*.zip", "_*"))
        p = os.path.join(dst, rel)
        src = open(p, encoding="utf-8").read()
        if old not in src:
            invalid += 1
            print("[INVALID] %s 锚点没命中: %s" % (mid, rel), flush=True)
            continue
        src = src.replace(old, new, 1)
        open(p, "w", encoding="utf-8", newline="\n").write(src)
        rc, out = run_verify(dst)
        fails = [l for l in out.splitlines() if l.startswith("[FAIL]")]
        if rc != 0 and fails:
            caught += 1
            print("[CAUGHT ] %s %s | %s | %d 条 FAIL: %s" % (mid, desc, rel, len(fails), fails[0][:120]), flush=True)
        else:
            missed += 1
            print("[MISSED ] %s %s | rc=%s" % (mid, desc, rc), flush=True)
    print("MUTATION 抓到 %d/%d（每条 [CAUGHT] = 故意改坏后 verify 正确地变红；看的是 MISSED 与 INVALID 是否为 0）" % (caught, len(MUTSEL)), flush=True)
    print("CAUGHT %d / MISSED %d / INVALID %d" % (caught, missed, invalid), flush=True)
    return 0 if (caught == len(MUTSEL) and invalid == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
