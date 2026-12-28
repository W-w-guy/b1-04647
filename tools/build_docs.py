# -*- coding: utf-8 -*-
"""build_docs.py — 从 verify 日志生成 docs/ACCEPTANCE.md / VERIFICATION_MATRIX.md / DATA_PROVENANCE.md"""
import os, sys, json, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ACS = [
    ("AC1", "一道完整的「刚体碰撞·Visual Coding 物理与工程仿真·专家」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。",
     "路径一：对交付目录逐项断言 brief.md ≥800 字（含 R1→R3 与 F01~F14 逐条在文中）、data.json 5 个输入定义 + 6 组预设（各含 a/b/c/d/e 且 0≤e≤1）、rubric.md 24 条 Q-01..Q-24、reference/ 3 个文件非空、wireframes/ 3 张 PNG ≥5KB；路径二：把包复制到全新临时目录起服务复读同一批四部分（磁盘清单与起服务后的复读是两条各自独立的依据）。"
     "压边界：brief 下限 800 字、预设恰 6 组、输入恰 5 个（键 a/b/c/d/e）、rubric 恰 24 条、单张 PNG 下限 5120 字节、文本文件含 CRLF 的数量上限 0。"
     "反向对照：删 rubric.md 必须报 V03 红、data.json 删 e 字段必须报 V02 红——若删了还全绿，说明断言没咬住。"
     "反证：注入 I01（删 rubric.md）与 I02（删 e 字段）必须变红。逐对象：brief/data/rubric/reference/wireframes 五类逐个打印字数、组数、字节数。"),
    ("AC2", "参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。",
     "路径一：把包复制到全新临时目录起 http 服务（python3 标准库），Playwright 真开浏览器读 DOM：http=200 且结果区 7 格有值、外网请求 0（只有 127.0.0.1）、console 报错 0、375px 视口 scrollWidth ≤ 375、可交互 ≤2000ms，再按 brief.md 的 F01~F14 逐条真点；路径二：期望值全由 data.json 独立算出（6 组预设按一维正碰公式逐组算末速/动量/动能，或用 h_k = h0·e^(2k) 算逐次反弹高度），与浏览器表格单元格里的数值比对（data.json 与浏览器 DOM 是两条各自独立的依据）。"
     "压边界：scrollWidth 上限 375、可交互上限 2000ms、恢复系数填 1.5 必须被夹到 1、质量填 0 必须报错且结果区为「—」（不是 NaN）、播放 1.6 秒内 hitCount ≥ 1。"
     "反向对照：质量改回正数必须让错误消失（V21b），否则「永远报错」也能让报错断言全绿；e=1 与 e=0 两个端点必须给出不同徽标与不同结果。"
     "反证：变异 M01（末速公式少乘系数）必红 V11、M02（碰后动量写 0）必红 V22、M04（碰撞不计数）必红 V17、M05（越界不夹回）必红 V20。逐对象：6 组预设逐组打印末速/动量/动能与独立计算值。"),
    ("AC3", "rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。",
     "路径一：解析 rubric.md 表格 24 行 × 5 列（编号/类型/阈值/判定方法/是否）；路径二：与包内独立的手写期望常量 docs/EXPECTED_RUBRIC.json（行数 24 与 视觉6/功能12/定量6 的字面量，不由 rubric.md 生成）逐条比对——一条从 rubric.md 解析得到，一条由手写常量给出，是两条各自独立的依据。"
     "压边界：行数恰 24、类型分布恰 视觉 6 / 功能 12 / 定量 6、是否列只允许「是」或「否」、阈值列每条必须含数字。"
     "反向对照：把某条的是否列写成「或许」必须报 V27 红；把阈值列的数字删掉必须报 V28 红——否则「恒判是」也能过。"
     "反证：注入 I01（删 rubric.md）必须报 V03/V24 红。逐对象：24 条 Q-01..Q-24 逐行打印类型与阈值。"),
    ("AC4", "附素材来源与授权说明（覆盖训练并允许改写）。",
     "路径一：SOURCES.md 逐条列 4 个素材（data.json + 3 张线框 PNG），每条含「训练」与「改写」两词，对 4 个文件重算 sha256 与文档里记的逐位比对；路径二：正则扫 SOURCES.md/brief.md/README.md/BUILD.md 的外链，除 127.0.0.1 本机地址外必须为 0（文档声明与磁盘文件哈希是两条各自独立的依据）。"
     "压边界：素材恰为 4 个、授权两词在文档里各出现 ≥4 次、sha256 恰 64 位十六进制逐位相等、外部链接上限 0。"
     "反向对照：改掉一位 sha 必须报 V33 红；加一条外链必须报 V34 红。反证：注入 I03（SOURCES.md 改一位 sha）必须报 V33 红。"
     "逐对象：4 个素材逐个打印文件名与哈希比对结果。"),
    ("AC5", "属指定场景与题型，不与其他单重复。",
     "路径一：metadata.json 断言 code=%(code)s（五位前导零原样）、scene=phys、type=Visual Coding 物理与工程仿真、rubric_count=24；路径二：本单关键词集合与 neighbors.json 里其余同场景单的关键词集合求交集，必须为空（metadata.json 与 neighbors.json 是两条各自独立的依据）。"
     "压边界：code 必须五位且前导零不能丢、keywords ≥3 个、交集上限 0。"
     "反向对照：把 scene 改成别的词必须报 V36 红；把关键词写成与邻单相同必须报 V37 红。"
     "逐对象：场景 / 题型 / 题号 / 关键词交集 四项逐个打印。"),
]


def read(p):
    if os.path.exists(p):
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    return ""


def lines_for(log, ac):
    return [l for l in log.splitlines() if l.startswith("[PASS] [%s]" % ac) or l.startswith("[FAIL] [%s]" % ac)]


def main():
    sp = json.load(open(os.path.join(ROOT, "spec.json"), encoding="utf-8"))
    win = read(os.path.join(ROOT, "docs", "verify_win.log"))
    ubu = read(os.path.join(ROOT, "docs", "verify_ubuntu.log"))
    src = win or ubu
    out = ["# 验收说明（ACCEPTANCE）", "",
           "订单编号：%(pid)s · 题号 #%(code)s · 刚体碰撞 · Visual Coding 物理与工程仿真 · 专家" % sp, "",
           "【验收证据（四元组）】", ""]
    missing = []
    for ac, ac_txt, how in ACS:
        txt = ac_txt % sp
        how2 = how % sp
        ls = lines_for(src, ac)
        out.append("%s 原文：%s" % (ac, txt))
        out.append("判定方式：%s —— %s" % (txt, how2))
        out.append("复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点")
        out.append("实际输出原文：")
        if ls:
            out.extend(ls)
        else:
            missing.append(ac)
        out.append("")
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "ACCEPTANCE.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")

    mx = ["# 验证矩阵（AC → 断言编号 → 硬阈值 → 复核命令）", "",
          "| AC | 断言编号 | 硬阈值 | 复核命令 |", "|---|---|---|---|",
          "| AC1 | V01 V02 V03 V04 V05 V35 | brief ≥800 字；data 5 输入 + 6 预设；rubric 24 行；reference 3 文件非空；PNG ≥5KB；文本纯 LF | python tools/verify.py |",
          "| AC2 | V06 V07 V08 V09 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V21b V22 V23 V38 V39 | http=200；外网 0；console 0；scrollWidth≤375；可交互≤2000ms；F01~F14 逐条 | python tools/verify.py |",
          "| AC3 | V24 V25 V26 V27 V28 V29 V30 | 24 行×5 列；视觉6/功能12/定量6；阈值含数字；是/否；另一正则同数 | python tools/verify.py |",
          "| AC4 | V31 V32 V33 V34 | 4 素材全列；含训练+改写；sha256 逐位；外部链接 0 | python tools/verify.py |",
          "| AC5 | V36 V37 | code/scene/type/24；与相邻单关键词交集=0 | python tools/verify.py |",
          "", "## 变异与注入（故意改坏 → 必须变红）", "",
          "| 编号 | 改坏什么 | 预期结果 |", "|---|---|---|",
          "| M01 | app.js 末速公式分母翻倍 | V11 必红 |",
          "| M02 | app.js 碰后动量写 0 | V22 必红 |",
          "| M03 | app.js 碰后动能 = 碰前动能 | V14/V23 必红 |",
          "| M04 | app.js 碰撞不计数 | V17 必红 |",
          "| M05 | app.js 恢复系数越界不夹回 | V20 必红 |",
          "| M06 | app.js 质量为 0 不报错 | V21 必红 |",
          "| I01 | 删 rubric.md | V03 必红 |", "| I02 | data.json 删 e 字段 | V02 必红 |",
          "| I03 | SOURCES.md 改一位 sha256 | V33 必红 |", "| I04 | 删一张线框 PNG | V05 必红 |",
          "| I05 | README.md 写成 CRLF 字节 | V35 必红 |",
          "", "## 判据有判别力（正向自证）", "",
          "- V11/V22/V23 的期望值由 data.json 按一维正碰公式独立算出（Python），与浏览器表格单元格比对（两路不同源）",
          "- V21 有反向对照 V21b：质量改回正数后错误必须消失（否则「永远报错」也能过）",
          "- V14/V15 用 e=1 与 e=0 两个端点：徽标不同且结果分别守恒/末速相等，只测一端等于没测",
          "- V39 改 data.json 里 P1 的质量后刷新页面，表格结果必须跟着变（防止数值被写死在 app.js 里）",
          ]
    with open(os.path.join(ROOT, "docs", "VERIFICATION_MATRIX.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(mx) + "\n")

    prov = ["# 数据来源与说明（DATA_PROVENANCE）", "",
            "- 6 组预设参数（质量 / 初速 / 重力加速度 / 恢复系数）全部为**虚构**的教学演示数据，由本包 tools/gen.py 从 spec.json 生成（data.json）。",
            "- 3 张线框 PNG 由本包脚本绘制（PIL），不含任何真实截图或第三方素材。",
            "- 代码（reference/ 与 tools/）为原创，零第三方前端库、无 CDN、无外网请求。",
            "- 不含真实生产数据、有效凭证、个人隐私或无权对外交付的第三方内容。",
            "- 素材授权：覆盖 AI 模型训练与评测，并允许改写加工（见 SOURCES.md 逐文件 sha256）。",
            "- pii 扫描：`python tools/pii_scan.py` 必须 hits=0（扫描文件数随产物数量变化，不写死）。", ""]
    with open(os.path.join(ROOT, "docs", "DATA_PROVENANCE.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(prov) + "\n")
    print("build_docs ok missing=%s" % missing)
    return 0


if __name__ == "__main__":
    sys.exit(main())
