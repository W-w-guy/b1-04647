# -*- coding: utf-8 -*-
"""inject.py — 5 处注入：把交付物本身改坏，verify 必须变红（临时副本，不动交付树）
用法: python tools/inject.py
"""
import os, sys, json, shutil, tempfile, subprocess, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _drop_field(d):
    p = os.path.join(d, "data.json")
    x = json.load(open(p, encoding="utf-8"))
    x["presets"][0].pop("e", None)
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(x, ensure_ascii=False, indent=1) + "\n")


def _tamper_sha(d):
    p = os.path.join(d, "SOURCES.md")
    s = open(p, encoding="utf-8").read()
    s2 = re.sub(r"[0-9a-f]{64}", lambda m: ("0" if m.group(0)[0] != "0" else "1") + m.group(0)[1:], s, count=1)
    open(p, "w", encoding="utf-8", newline="\n").write(s2)


def _crlf_bytes(d):
    p = os.path.join(d, "README.md")
    b = open(p, "rb").read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    open(p, "wb").write(b)


INJ = [
    ("I01", "删掉 rubric.md", lambda d: os.remove(os.path.join(d, "rubric.md")), "V03/V24 必红"),
    ("I02", "data.json 删一个字段", _drop_field, "V02 必红"),
    ("I03", "SOURCES.md 改一位 sha", _tamper_sha, "V33 必红"),
    ("I04", "删掉 wireframes/wf_input.png", (lambda d: os.remove(os.path.join(d, "wireframes", "wf_input.png"))), "V05 必红"),
    ("I05", "把 README.md 写成 CRLF 字节", _crlf_bytes, "V35(纯 LF) 必红"),
]


def main():
    caught = 0
    invalid = 0
    for iid, desc, fn, expect in INJ:
        tmp = tempfile.mkdtemp(prefix="b1_inj_")
        dst = os.path.join(tmp, "pkg")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "dist", "*.zip", "_*"))
        fn(dst)
        r = subprocess.run([sys.executable, os.path.join(dst, "tools", "verify.py")], cwd=dst,
                           capture_output=True, text=True, encoding="utf-8", timeout=600)
        fails = [l for l in r.stdout.splitlines() if l.startswith("[FAIL]")]
        if r.returncode != 0 and fails:
            caught += 1
            print("[CAUGHT ] %s %s | %s | %d 条 FAIL" % (iid, desc, expect, len(fails)), flush=True)
        else:
            print("[MISSED ] %s %s | rc=%s" % (iid, desc, r.returncode), flush=True)
    print("INJECT 抓到 %d/%d（每条 [CAUGHT] = 交付物改坏后 verify 正确地变红）" % (caught, len(INJ)), flush=True)
    print("INJECT SUMMARY  抓到 %d/%d，未抓 %d，失效 %d" % (caught, len(INJ), len(INJ) - caught, invalid), flush=True)
    return 0 if (caught == len(INJ) and invalid == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
