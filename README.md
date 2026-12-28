# 小球落地弹跳实验台（刚体碰撞 · 专家 · #04647）

Visual Coding 造题一件：**原始需求 / 输入素材 / 参考成品 / 验收 rubric** 四部分齐全。

- `brief.md` —— 原始需求（R1→R3 三轮演进，14 个功能点 F01~F14）
- `data.json` —— 输入素材：5 个输入的定义 + 6 组预设（a/b/c/d/e）
- `wireframes/` —— 3 张线框 PNG（输入区 / 结果区 / 动画区）
- `reference/` —— 参考成品（index.html + styles.css + app.js，零第三方库）
- `rubric.md` —— 24 条 rubric（视觉 6 / 功能 12 / 定量 6）
- `SOURCES.md` —— 素材来源与授权（覆盖训练并允许改写）
- `tools/verify.py` —— 断言（每条带 [ACn] 锚点）

## 起服务

    cd 包根目录 && python -m http.server 8000
    浏览器打开 http://127.0.0.1:8000/reference/index.html

## 复跑自检

    python tools/verify.py --require-browser
    python -m pytest tests -q
    python tools/mutate.py
    python tools/inject.py
