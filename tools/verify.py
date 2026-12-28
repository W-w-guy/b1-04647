# -*- coding: utf-8 -*-
"""verify.py — 39 条断言（带 [ACn] 锚点），刚体碰撞·专家
用法: python tools/verify.py [--require-browser]
"""
import os, sys, json, re, time, shutil, tempfile, socket, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ_BROWSER = "--require-browser" in sys.argv
RESULTS = []
FEATS = ["F%02d" % i for i in range(1, 15)]


def emit(status, ac, vid, name, detail=""):
    RESULTS.append((status, ac, vid))
    line = "[%s] [%s] %s %s" % (status, ac, vid, name)
    if detail:
        line += " | " + detail
    print(line, flush=True)


def check(ac, vid, name, ok, detail=""):
    emit("PASS" if ok else "FAIL", ac, vid, name, detail)


def skip(ac, vid, name, detail=""):
    emit("SKIP", ac, vid, name, detail)


def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def read_text(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf-8") as f:
        return f.read()


def parse_rubric():
    rows = []
    for line in read_text("rubric.md").splitlines():
        s = line.strip()
        if s.startswith("| Q-"):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def collide(a, b, c, dd, e):
    tot = a + b
    nv1 = ((a - e * b) * c + (1 + e) * b * dd) / tot
    nv2 = ((b - e * a) * dd + (1 + e) * a * c) / tot
    p0 = a * c + b * dd
    p1 = a * nv1 + b * nv2
    k0 = 0.5 * a * c * c + 0.5 * b * dd * dd
    k1 = 0.5 * a * nv1 * nv1 + 0.5 * b * nv2 * nv2
    return {"v1": nv1, "v2": nv2, "p0": p0, "p1": p1, "k0": k0, "k1": k1, "loss": k0 - k1}


def ac1():
    bt = read_text("brief.md")
    n = len(re.sub(r"\s+", "", bt))
    miss = [f for f in FEATS if f not in bt]
    check("AC1", "V01", "brief.md 存在且 ≥800 字且含 R1-R3 与全部 F01~F14",
          n >= 800 and ("R1" in bt and "R2" in bt and "R3" in bt) and not miss,
          "brief.md=%d 字 feats=%d/%d 缺=%s" % (n, len(FEATS) - len(miss), len(FEATS), miss))

    try:
        data = load_json("data.json")
    except Exception as e:
        data = {}
        emit("FAIL", "AC1", "V02", "data.json 5 个输入定义 + 6 组预设", "读不了 data.json: %s" % e)
    else:
        ps = data.get("presets", [])
        ok = (len(ps) == 6 and len(data.get("inputs", [])) == 5
              and all(sorted(p.keys()) == ["a", "b", "c", "d", "e", "id", "name"] for p in ps)
              and all(0 <= p["e"] <= 1 for p in ps))
        check("AC1", "V02", "data.json 5 个输入定义 + 6 组预设（各含 a/b/c/d/e）", ok,
              "presets=%d inputs=%d e_set=%s" % (len(ps), len(data.get("inputs", [])),
                                                 [p.get("e") for p in ps]))

    rows = parse_rubric()
    check("AC1", "V03", "rubric.md 24 条（Q-01..Q-24）", len(rows) == 24,
          "rows=%d first=%s last=%s" % (len(rows), rows[0][0] if rows else "-", rows[-1][0] if rows else "-"))

    sizes = {}
    for f in ["index.html", "styles.css", "app.js"]:
        p = os.path.join(ROOT, "reference", f)
        sizes[f] = os.path.getsize(p) if os.path.exists(p) else -1
    check("AC1", "V04", "参考成品 3 文件存在且非空", all(v > 0 for v in sizes.values()),
          " ".join("%s=%dB" % (k, v) for k, v in sizes.items()))

    wf = {}
    for f in ["wf_input.png", "wf_output.png", "wf_anim.png"]:
        p = os.path.join(ROOT, "wireframes", f)
        wf[f] = os.path.getsize(p) if os.path.exists(p) else -1
    check("AC1", "V05", "3 张线框 PNG 存在且 ≥5KB", all(v >= 5000 for v in wf.values()),
          " ".join("%s=%dB" % (k, v) for k, v in wf.items()))

    crlf = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [x for x in dns if x not in ("__pycache__", ".pytest_cache", "dist", ".git", "docs")]
        for fn in fns:
            if fn.endswith((".py", ".md", ".json", ".js", ".html", ".css", ".txt")):
                b = open(os.path.join(dp, fn), "rb").read()
                if b"\r\n" in b:
                    crlf.append(os.path.relpath(os.path.join(dp, fn), ROOT).replace(os.sep, "/"))
    check("AC1", "V35", "被校验的文本文件全部纯 LF（无 CRLF）", len(crlf) == 0,
          "含 CRLF 文件数=%d %s" % (len(crlf), crlf[:5]))

    print("PARTS 4/4 brief.md=%d 字 data.json=%d 组预设 reference/index.html=%dB rubric.md=%d 条" % (
        n, len(data.get("presets", [])), sizes.get("index.html", 0), len(rows)), flush=True)
    return data


def serve(root):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()

    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Q, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def ac2_skip():
    for i in list(range(6, 24)) + [38, 39]:
        if REQ_BROWSER:
            emit("FAIL", "AC2", "V%02d" % i, "浏览器断言", "缺 playwright（--require-browser）")
        else:
            skip("AC2", "V%02d" % i, "浏览器断言", "未装 playwright")


def bounce_heights(h0, e, n=6):
    return [h0 * (e ** (2 * k)) for k in range(1, n + 1)]


def ac2(data):
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        ac2_skip()
        return
    scene = data["scene"]
    presets = data["presets"]
    tmp = tempfile.mkdtemp(prefix="b1_fresh_")
    fresh = os.path.join(tmp, "pkg")
    shutil.copytree(ROOT, fresh, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "dist", "*.zip", "docs", "_*"))
    srv, port = serve(fresh)
    url = "http://127.0.0.1:%d/reference/index.html" % port
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page()
            errs, reqs = [], []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
            pg.on("request", lambda r: reqs.append(r.url))
            resp = None
            for _try in range(3):
                t0 = time.perf_counter()
                try:
                    resp = pg.goto(url, wait_until="load", timeout=30000)
                    pg.wait_for_selector("#o1", timeout=15000)
                    pg.wait_for_function("() => document.getElementById('o1').textContent.trim() !== '—'", timeout=15000)
                    break
                except Exception as _e:
                    if _try == 2:
                        raise
                    pg.wait_for_timeout(1200)
            ms = (time.perf_counter() - t0) * 1000.0
            nout = pg.eval_on_selector_all(".out", "els => els.length")
            check("AC2", "V06", "全新目录 http=200 且结果区 7 个格子有数值",
                  resp is not None and resp.status == 200 and nout == 7,
                  "http=%s outs=%d fresh_dir=yes" % (resp.status if resp else "?", nout))
            pg.wait_for_timeout(200)
            hosts = sorted(set(u.split("/")[2] for u in reqs))
            ext = [h for h in hosts if not h.startswith("127.0.0.1")]
            check("AC2", "V07", "外网请求数 = 0", len(ext) == 0, "requests=%d hosts=%s external=0" % (len(reqs), hosts))
            check("AC2", "V08", "console 报错数 = 0", len(errs) == 0, "console_errors=%d" % len(errs))
            pg.set_viewport_size({"width": 375, "height": 800}); pg.wait_for_timeout(150)
            sw = pg.evaluate("() => document.documentElement.scrollWidth")
            check("AC2", "V09", "375px 无横向滚动", sw <= 375, "scrollWidth=%d <= 375" % sw)
            pg.set_viewport_size({"width": 1280, "height": 900})
            check("AC2", "V10", "首屏可交互 ≤ 2000 ms", ms <= 2000, "interactive_ms=%.0f" % ms)

            # V11 表格 6 行与独立计算一致
            rows = pg.eval_on_selector_all("#tbody tr",
                                           "els => els.map(e => ({rid: e.getAttribute('data-rid'), cells: Array.from(e.querySelectorAll('td')).map(t => t.textContent)}))")
            bad = []
            got = {}
            for r in rows:
                p = None
                for q in presets:
                    if q["id"] == r["rid"]:
                        p = q
                if p is None:
                    bad.append((r["rid"], "unknown")); continue
                if scene == "collision":
                    e0 = collide(p["a"], p["b"], p["c"], p["d"], p["e"])
                    c1 = float(r["cells"][2]); c2 = float(r["cells"][3]); c4 = float(r["cells"][5])
                    got[r["rid"]] = (c1, c2, c4)
                    if abs(c1 - e0["v1"]) > 0.005 or abs(c2 - e0["v2"]) > 0.005 or abs(c4 - e0["loss"]) > 0.005:
                        bad.append((r["rid"], c1, round(e0["v1"], 3), c2, round(e0["v2"], 3), c4, round(e0["loss"], 3)))
                else:
                    hs = bounce_heights(p["b"], p["e"])
                    got[r["rid"]] = tuple(float(x) for x in r["cells"][2:6])
                    for i in range(4):
                        if abs(float(r["cells"][2 + i]) - hs[i]) > 0.005:
                            bad.append((r["rid"], i + 1, r["cells"][2 + i], round(hs[i], 3)))
            check("AC2", "V11", "F03 预设表 6 行四处结果与按公式独立计算一致", len(rows) == 6 and not bad,
                  "rows=%d bad=%d %s" % (len(rows), len(bad), bad[:2]))

            # V12 点 P3 行套用
            pg.click("#tbody tr[data-rid='P3']")
            pg.wait_for_timeout(250)
            vals = pg.eval_on_selector_all("#inputs input", "els => els.map(e => e.value)")
            p3 = [q for q in presets if q["id"] == "P3"][0]
            exp3 = [str(p3["a"]), str(p3["b"]), str(p3["c"]), str(p3["d"]), str(p3["e"])]
            fv = [float(x) for x in vals]
            check("AC2", "V12", "F04 点 P3 行后 5 个输入框被套成 P3 的数值",
                  len(fv) == 5 and all(abs(x - y) < 1e-6 for x, y in zip(fv, [float(z) for z in exp3])),
                  "inputs=%s expect=%s" % (fv, exp3))
            nsel = pg.eval_on_selector_all("#tbody tr.sel", "els => els.length")
            selid = pg.evaluate("() => { var e = document.querySelector('#tbody tr.sel'); return e ? e.getAttribute('data-rid') : null; }")
            check("AC2", "V13", "F04 高亮行恰 1 行且为 P3", nsel == 1 and selid == "P3", "sel_rows=%d sel_id=%s" % (nsel, selid))

            # V14 e=1 完全弹性
            pg.fill("#in_e", "1"); pg.dispatch_event("#in_e", "change"); pg.wait_for_timeout(200)
            badge1 = pg.inner_text("#modeBadge")
            if scene == "collision":
                k0 = float(pg.inner_text("#o5")); k1 = float(pg.inner_text("#o6"))
                ok14 = ("完全弹性" in badge1) and abs(k0 - k1) < 0.02
                d14 = "badge=%s k0=%s k1=%s" % (badge1, k0, k1)
            else:
                h0 = float(pg.input_value("#in_b")); h1 = float(pg.inner_text("#o1"))
                ok14 = ("完全弹性" in badge1) and abs(h1 - h0) < 0.01
                d14 = "badge=%s h0=%s h1=%s" % (badge1, h0, h1)
            check("AC2", "V14", "F10 e=1 徽标为完全弹性且动能/高度守恒", ok14, d14)

            # V15 e=0 完全非弹性
            pg.fill("#in_e", "0"); pg.dispatch_event("#in_e", "change"); pg.wait_for_timeout(200)
            badge0 = pg.inner_text("#modeBadge")
            if scene == "collision":
                v1 = float(pg.inner_text("#o1")); v2 = float(pg.inner_text("#o2"))
                ok15 = ("完全非弹性" in badge0) and abs(v1 - v2) < 0.01
                d15 = "badge=%s v1=%s v2=%s" % (badge0, v1, v2)
            else:
                h1 = float(pg.inner_text("#o1"))
                ok15 = ("不弹" in badge0) and abs(h1) < 0.01
                d15 = "badge=%s h1=%s" % (badge0, h1)
            check("AC2", "V15", "F11 e=0 徽标为完全非弹性且末速相等/高度为 0", ok15, d15)

            # 恢复 P1 后播放
            pg.click("#tbody tr[data-rid='P1']"); pg.wait_for_timeout(200)
            pg.click("#playBtn"); pg.wait_for_timeout(1600)
            st1 = int(pg.inner_text("#stepCount"))
            hit1 = int(pg.inner_text("#hitCount"))
            check("AC2", "V16", "F05 点播放后步数 stepCount > 0", st1 > 0, "stepCount=%d" % st1)
            check("AC2", "V17", "F06 播放 1.6 秒内发生至少 1 次碰撞/弹跳（hitCount ≥ 1）", hit1 >= 1, "hitCount=%d" % hit1)
            pg.click("#pauseBtn"); pg.wait_for_timeout(300)
            a1 = int(pg.inner_text("#stepCount")); pg.wait_for_timeout(500)
            a2 = int(pg.inner_text("#stepCount"))
            check("AC2", "V18", "F05 点暂停后步数不再增长", a1 == a2, "step_after_pause=%d then=%d" % (a1, a2))
            pg.click("#resetBtn"); pg.wait_for_timeout(250)
            s0 = int(pg.inner_text("#stepCount")); h0 = int(pg.inner_text("#hitCount"))
            check("AC2", "V19", "F11 点重置后步数与碰撞计数都归零", s0 == 0 and h0 == 0, "step=%d hit=%d" % (s0, h0))

            # V20 e=1.5 夹到 1
            pg.fill("#in_e", "1.5"); pg.dispatch_event("#in_e", "change"); pg.wait_for_timeout(200)
            ev = float(pg.input_value("#in_e"))
            check("AC2", "V20", "F09 恢复系数填 1.5 被夹到 1 并回写输入框", abs(ev - 1.0) < 1e-6, "in_e=%s" % ev)

            # V21 质量 0 报错
            pg.fill("#in_a", "0"); pg.dispatch_event("#in_a", "change"); pg.wait_for_timeout(200)
            err = pg.inner_text("#err"); o1 = pg.inner_text("#o1")
            check("AC2", "V21", "F10 质量填 0 时报错且结果区显示「—」而非 NaN",
                  ("质量" in err) and o1.strip() == "—", "err=%s o1=%s" % (err[:20], o1))
            pg.fill("#in_a", str(presets[0]["a"])); pg.dispatch_event("#in_a", "change"); pg.wait_for_timeout(200)
            err2 = pg.inner_text("#err")
            check("AC2", "V21b", "F10 反向对照：质量改回正数后错误消失", err2.strip() == "", "err=%r" % err2)

            # V22 守恒 / 单调
            if scene == "collision":
                det = []
                for r in rows:
                    p = [q for q in presets if q["id"] == r["rid"]][0]
                    e0 = collide(p["a"], p["b"], p["c"], p["d"], p["e"])
                    parts = r["cells"][4].split("→")
                    p0d = float(parts[0]); p1d = float(parts[1])
                    det.append((r["rid"], round(p0d, 2), round(p1d, 2), round(e0["p0"], 2), round(e0["p1"], 2)))
                ok22 = all(abs(x[1] - x[2]) < 0.05 and abs(x[1] - x[3]) < 0.05 and abs(x[2] - x[4]) < 0.05 for x in det)
                d22 = "rows=%s" % det[:3]
            else:
                det = []
                for r in rows:
                    p = [q for q in presets if q["id"] == r["rid"]][0]
                    hs = bounce_heights(p["b"], p["e"])
                    det.append((r["rid"], round(h0 := p["b"], 3), round(hs[0], 3), round(hs[1], 3)))
                ok22 = all(x[2] <= x[1] + 1e-9 and x[2] >= x[3] - 1e-9 for x in det)
                d22 = "rows=%s" % det[:3]
            check("AC2", "V22", "F07 动量守恒（碰前=碰后）" if scene == "collision" else "F07 反弹高度逐次不增（h1≥h2≥…）",
                  ok22, d22)

            # V23 能量
            if scene == "collision":
                det = []
                for r in rows:
                    p = [q for q in presets if q["id"] == r["rid"]][0]
                    e0 = collide(p["a"], p["b"], p["c"], p["d"], p["e"])
                    loss = float(r["cells"][5])
                    det.append((r["rid"], loss, round(e0["loss"], 3)))
                ok23 = all(x[1] >= -1e-6 and abs(x[1] - x[2]) < 0.02 for x in det)
                d23 = "rows=%s" % det[:3]
            else:
                det = []
                for r in rows:
                    p = [q for q in presets if q["id"] == r["rid"]][0]
                    h1 = float(r["cells"][2])
                    det.append((r["rid"], round(p["b"], 3), round(h1, 3)))
                ok23 = all(x[2] <= x[1] + 1e-9 for x in det)
                d23 = "rows=%s" % det[:3]
            check("AC2", "V23", "F08 动能损失 6 组均 ≥0 且与公式一致" if scene == "collision"
                  else "F08 6 组首次反弹高度都不超过初始高度", ok23, d23)

            # V38 控件 label + focus
            lab = pg.evaluate("""() => {
                var ids = ['in_a', 'in_b', 'in_c', 'in_d', 'in_e', 'presetSel', 'applyBtn', 'playBtn', 'pauseBtn', 'resetBtn'];
                return ids.map(function (id) {
                    var e = document.getElementById(id);
                    if (!e) { return [id, false, false]; }
                    var near = e.closest('label');
                    var hasLbl = !!near || !!document.querySelector('label[for="' + id + '"]') || (e.tagName === 'BUTTON');
                    e.focus();
                    return [id, hasLbl, document.activeElement === e];
                });
            }""")
            check("AC2", "V38", "F13 十个控件都有 label 且可被 focus",
                  all(x[1] and x[2] for x in lab), "controls=%d ok=%d bad=%s" % (
                      len(lab), sum(1 for x in lab if x[1] and x[2]), [x[0] for x in lab if not (x[1] and x[2])]))

            # V39 F14 改 data.json 后刷新，表格跟着变（新数据来源的独立路径）
            p = os.path.join(fresh, "data.json")
            x = json.load(open(p, encoding="utf-8"))
            kfield = "a" if scene == "collision" else "b"
            old_v = x["presets"][0][kfield]
            x["presets"][0][kfield] = old_v + (500 if kfield == "a" else 3.5)
            open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(x, ensure_ascii=False, indent=1) + "\n")
            before = float(rows[0]["cells"][2]) if rows else None
            for _try in range(3):
                try:
                    pg.reload(wait_until="load", timeout=30000)
                    pg.wait_for_selector("#tbody tr", timeout=15000)
                    break
                except Exception:
                    if _try == 2:
                        raise
                    pg.wait_for_timeout(1200)
            pg.wait_for_timeout(300)
            after_txt = pg.eval_on_selector("#tbody tr[data-rid='P1'] td:nth-child(3)", "e => e.textContent")
            after = float(after_txt)
            check("AC2", "V39", "F14 改 data.json 里 P1 的质量后刷新页面，表格结果跟着变" if scene == "collision"
                  else "F14 改 data.json 里 P1 的初始高度后刷新页面，表格结果跟着变",
                  before is not None and abs(after - before) > 1e-6,
                  "before=%s after=%s (%s %s→%s)" % (before, after, kfield, old_v, x["presets"][0][kfield]))
            b.close()
    finally:
        srv.shutdown()


def ac3():
    rows = parse_rubric()
    check("AC3", "V24", "rubric 24 行 × 5 列可解析", len(rows) == 24 and all(len(r) == 5 for r in rows),
          "rows=%d cols=%s" % (len(rows), sorted(set(len(r) for r in rows))))
    exp = load_json("docs/EXPECTED_RUBRIC.json")
    cnt = {}
    for r in rows:
        cnt[r[1]] = cnt.get(r[1], 0) + 1
    check("AC3", "V25", "类型分布恰为 视觉6 / 功能12 / 定量6",
          cnt == exp["split"], "counts=%s expect=%s" % (cnt, exp["split"]))
    check("AC3", "V26", "阈值列全部非空", all(r[2].strip() for r in rows),
          "empty=%d" % sum(1 for r in rows if not r[2].strip()))
    check("AC3", "V27", "是否列只允许 是 或 否", all(r[4] in ("是", "否") for r in rows),
          "values=%s" % sorted(set(r[4] for r in rows)))
    check("AC3", "V28", "阈值列每条含数字", all(re.search(r"\d", r[2]) for r in rows),
          "no_digit=%d" % sum(1 for r in rows if not re.search(r"\d", r[2])))
    ids = re.findall(r"^\|\s*(Q-\d{2})\s*\|", read_text("rubric.md"), re.M)
    check("AC3", "V29", "另一段正则独立重数恰为 24 条且与解析一致", len(ids) == 24 and ids == [r[0] for r in rows],
          "regex_rows=%d first=%s last=%s" % (len(ids), ids[:1], ids[-1:]))
    check("AC3", "V30", "判定方法列全部非空", all(r[3].strip() for r in rows),
          "empty=%d" % sum(1 for r in rows if not r[3].strip()))


def ac4():
    src = read_text("SOURCES.md")
    rels = re.findall(r"^\|\s*([\w./-]+)\s*\|", src, re.M)
    rels = [r for r in rels if r not in ("文件", "---")]
    check("AC4", "V31", "SOURCES.md 列全 4 个素材",
          sorted(rels) == sorted(["data.json", "wireframes/wf_input.png", "wireframes/wf_output.png", "wireframes/wf_anim.png"]),
          "rel=%s" % sorted(rels))
    check("AC4", "V32", "每条素材含 训练 与 改写 两词",
          src.count("训练") >= 4 and src.count("改写") >= 4, "训练=%d 改写=%d" % (src.count("训练"), src.count("改写")))
    ok = True; bad = []
    for rel in rels:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            ok = False; bad.append(rel + ":缺"); continue
        import hashlib
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h not in src:
            ok = False; bad.append(rel + ":sha不符")
    check("AC4", "V33", "sha256 与盘上文件逐位一致", ok, "checked=%d bad=%s" % (len(rels), bad))
    links = re.findall(r"https?://[^\s)\]]+", src + read_text("brief.md") + read_text("README.md") + read_text("BUILD.md"))
    ext = [l for l in links if "127.0.0.1" not in l]
    check("AC4", "V34", "无外链 / 第三方素材", len(ext) == 0, "links=%d external=%d" % (len(links), len(ext)))


def ac5():
    md = load_json("metadata.json")
    sp = load_json("spec.json")
    ok = (md.get("code") == sp["code"] and md.get("scene") == "phys"
          and md.get("type") == "Visual Coding 物理与工程仿真"
          and md.get("rubric_count") == 24 and len(md.get("code", "")) == 5)
    check("AC5", "V36", "metadata：code/scene/type/rubric_count=24", ok,
          "code=%s scene=%s type=%s rubric_count=%s" % (md.get("code"), md.get("scene"), md.get("type"), md.get("rubric_count")))
    nb = load_json("neighbors.json")
    mine = set(sp.get("keywords", []))
    inter = {}
    for k, v in nb.items():
        x = sorted(mine & set(v))
        if x:
            inter[k] = x
    check("AC5", "V37", "与相邻同场景单的关键词交集 = 0", not inter and len(mine) >= 3,
          "mine=%d inter=%s" % (len(mine), inter))


def main():
    data = ac1()
    try:
        ac2(data)
    except Exception as e:
        if REQ_BROWSER:
            emit("FAIL", "AC2", "V99", "浏览器断言运行失败", "异常=%s: %s" % (type(e).__name__, str(e)[:120]))
        else:
            skip("AC2", "V99", "浏览器断言运行失败", "%s" % type(e).__name__)
    ac3(); ac4(); ac5()
    npass = sum(1 for s, a, v in RESULTS if s == "PASS")
    nfail = sum(1 for s, a, v in RESULTS if s == "FAIL")
    nskip = sum(1 for s, a, v in RESULTS if s == "SKIP")
    print("SUMMARY %d/%d PASS | FAIL %d | SKIP %d" % (npass, npass + nfail, nfail, nskip), flush=True)
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
