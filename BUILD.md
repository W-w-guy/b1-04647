# 构建说明（BUILD）

1. 运行环境：Python 3.11+；浏览器类断言需要 Playwright（`pip install playwright && playwright install chromium`）。
2. 生成数据：`python tools/gen.py`（从 spec.json 写 data.json，幂等）。
3. 起参考成品：在包根目录执行 `python -m http.server 8000`，打开 http://127.0.0.1:8000/reference/index.html 。
4. 无构建步骤、无第三方前端库、无 CDN，断网可跑。
