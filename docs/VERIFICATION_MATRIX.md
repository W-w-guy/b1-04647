# 验证矩阵（AC → 断言编号 → 硬阈值 → 复核命令）

| AC | 断言编号 | 硬阈值 | 复核命令 |
|---|---|---|---|
| AC1 | V01 V02 V03 V04 V05 V35 | brief ≥800 字；data 5 输入 + 6 预设；rubric 24 行；reference 3 文件非空；PNG ≥5KB；文本纯 LF | python tools/verify.py |
| AC2 | V06 V07 V08 V09 V10 V11 V12 V13 V14 V15 V16 V17 V18 V19 V20 V21 V21b V22 V23 V38 V39 | http=200；外网 0；console 0；scrollWidth≤375；可交互≤2000ms；F01~F14 逐条 | python tools/verify.py |
| AC3 | V24 V25 V26 V27 V28 V29 V30 | 24 行×5 列；视觉6/功能12/定量6；阈值含数字；是/否；另一正则同数 | python tools/verify.py |
| AC4 | V31 V32 V33 V34 | 4 素材全列；含训练+改写；sha256 逐位；外部链接 0 | python tools/verify.py |
| AC5 | V36 V37 | code/scene/type/24；与相邻单关键词交集=0 | python tools/verify.py |

## 变异与注入（故意改坏 → 必须变红）

| 编号 | 改坏什么 | 预期结果 |
|---|---|---|
| M01 | app.js 末速公式分母翻倍 | V11 必红 |
| M02 | app.js 碰后动量写 0 | V22 必红 |
| M03 | app.js 碰后动能 = 碰前动能 | V14/V23 必红 |
| M04 | app.js 碰撞不计数 | V17 必红 |
| M05 | app.js 恢复系数越界不夹回 | V20 必红 |
| M06 | app.js 质量为 0 不报错 | V21 必红 |
| I01 | 删 rubric.md | V03 必红 |
| I02 | data.json 删 e 字段 | V02 必红 |
| I03 | SOURCES.md 改一位 sha256 | V33 必红 |
| I04 | 删一张线框 PNG | V05 必红 |
| I05 | README.md 写成 CRLF 字节 | V35 必红 |

## 判据有判别力（正向自证）

- V11/V22/V23 的期望值由 data.json 按一维正碰公式独立算出（Python），与浏览器表格单元格比对（两路不同源）
- V21 有反向对照 V21b：质量改回正数后错误必须消失（否则「永远报错」也能过）
- V14/V15 用 e=1 与 e=0 两个端点：徽标不同且结果分别守恒/末速相等，只测一端等于没测
- V39 改 data.json 里 P1 的质量后刷新页面，表格结果必须跟着变（防止数值被写死在 app.js 里）
