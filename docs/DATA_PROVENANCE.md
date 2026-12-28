# 数据来源与说明（DATA_PROVENANCE）

- 6 组预设参数（质量 / 初速 / 重力加速度 / 恢复系数）全部为**虚构**的教学演示数据，由本包 tools/gen.py 从 spec.json 生成（data.json）。
- 3 张线框 PNG 由本包脚本绘制（PIL），不含任何真实截图或第三方素材。
- 代码（reference/ 与 tools/）为原创，零第三方前端库、无 CDN、无外网请求。
- 不含真实生产数据、有效凭证、个人隐私或无权对外交付的第三方内容。
- 素材授权：覆盖 AI 模型训练与评测，并允许改写加工（见 SOURCES.md 逐文件 sha256）。
- pii 扫描：`python tools/pii_scan.py` 必须 hits=0（扫描文件数随产物数量变化，不写死）。

