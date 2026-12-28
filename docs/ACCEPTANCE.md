# 验收说明（ACCEPTANCE）

订单编号：13658 · 题号 #04647 · 刚体碰撞 · Visual Coding 物理与工程仿真 · 专家

【验收证据（四元组）】

AC1 原文：一道完整的「刚体碰撞·Visual Coding 物理与工程仿真·专家」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。
判定方式：一道完整的「刚体碰撞·Visual Coding 物理与工程仿真·专家」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。 —— 路径一：对交付目录逐项断言 brief.md ≥800 字（含 R1→R3 与 F01~F14 逐条在文中）、data.json 5 个输入定义 + 6 组预设（各含 a/b/c/d/e 且 0≤e≤1）、rubric.md 24 条 Q-01..Q-24、reference/ 3 个文件非空、wireframes/ 3 张 PNG ≥5KB；路径二：把包复制到全新临时目录起服务复读同一批四部分（磁盘清单与起服务后的复读是两条各自独立的依据）。压边界：brief 下限 800 字、预设恰 6 组、输入恰 5 个（键 a/b/c/d/e）、rubric 恰 24 条、单张 PNG 下限 5120 字节、文本文件含 CRLF 的数量上限 0。反向对照：删 rubric.md 必须报 V03 红、data.json 删 e 字段必须报 V02 红——若删了还全绿，说明断言没咬住。反证：注入 I01（删 rubric.md）与 I02（删 e 字段）必须变红。逐对象：brief/data/rubric/reference/wireframes 五类逐个打印字数、组数、字节数。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC1] V01 brief.md 存在且 ≥800 字且含 R1-R3 与全部 F01~F14 | brief.md=1612 字 feats=14/14 缺=[]
[PASS] [AC1] V02 data.json 5 个输入定义 + 6 组预设（各含 a/b/c/d/e） | presets=6 inputs=5 e_set=[0.75, 0.6, 0.0, 1.0, 0.5, 0.9]
[PASS] [AC1] V03 rubric.md 24 条（Q-01..Q-24） | rows=24 first=Q-01 last=Q-24
[PASS] [AC1] V04 参考成品 3 文件存在且非空 | index.html=1741B styles.css=1624B app.js=9834B
[PASS] [AC1] V05 3 张线框 PNG 存在且 ≥5KB | wf_input.png=28588B wf_output.png=12599B wf_anim.png=23356B
[PASS] [AC1] V35 被校验的文本文件全部纯 LF（无 CRLF） | 含 CRLF 文件数=0 []

AC2 原文：参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。
判定方式：参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。 —— 路径一：把包复制到全新临时目录起 http 服务（python3 标准库），Playwright 真开浏览器读 DOM：http=200 且结果区 7 格有值、外网请求 0（只有 127.0.0.1）、console 报错 0、375px 视口 scrollWidth ≤ 375、可交互 ≤2000ms，再按 brief.md 的 F01~F14 逐条真点；路径二：期望值全由 data.json 独立算出（6 组预设按一维正碰公式逐组算末速/动量/动能，或用 h_k = h0·e^(2k) 算逐次反弹高度），与浏览器表格单元格里的数值比对（data.json 与浏览器 DOM 是两条各自独立的依据）。压边界：scrollWidth 上限 375、可交互上限 2000ms、恢复系数填 1.5 必须被夹到 1、质量填 0 必须报错且结果区为「—」（不是 NaN）、播放 1.6 秒内 hitCount ≥ 1。反向对照：质量改回正数必须让错误消失（V21b），否则「永远报错」也能让报错断言全绿；e=1 与 e=0 两个端点必须给出不同徽标与不同结果。反证：变异 M01（末速公式少乘系数）必红 V11、M02（碰后动量写 0）必红 V22、M04（碰撞不计数）必红 V17、M05（越界不夹回）必红 V20。逐对象：6 组预设逐组打印末速/动量/动能与独立计算值。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC2] V06 全新目录 http=200 且结果区 7 个格子有数值 | http=200 outs=7 fresh_dir=yes
[PASS] [AC2] V07 外网请求数 = 0 | requests=4 hosts=['127.0.0.1:55708'] external=0
[PASS] [AC2] V08 console 报错数 = 0 | console_errors=0
[PASS] [AC2] V09 375px 无横向滚动 | scrollWidth=375 <= 375
[PASS] [AC2] V10 首屏可交互 ≤ 2000 ms | interactive_ms=417
[PASS] [AC2] V11 F03 预设表 6 行四处结果与按公式独立计算一致 | rows=6 bad=0 []
[PASS] [AC2] V12 F04 点 P3 行后 5 个输入框被套成 P3 的数值 | inputs=[4000.0, 1.2, 9.8, 6.0, 0.0] expect=['4000', '1.2', '9.8', '6', '0.0']
[PASS] [AC2] V13 F04 高亮行恰 1 行且为 P3 | sel_rows=1 sel_id=P3
[PASS] [AC2] V14 F10 e=1 徽标为完全弹性且动能/高度守恒 | badge=完全弹性弹跳 h0=1.2 h1=1.2
[PASS] [AC2] V15 F11 e=0 徽标为完全非弹性且末速相等/高度为 0 | badge=完全不弹 h1=0.0
[PASS] [AC2] V16 F05 点播放后步数 stepCount > 0 | stepCount=97
[PASS] [AC2] V17 F06 播放 1.6 秒内发生至少 1 次碰撞/弹跳（hitCount ≥ 1） | hitCount=48
[PASS] [AC2] V18 F05 点暂停后步数不再增长 | step_after_pause=100 then=100
[PASS] [AC2] V19 F11 点重置后步数与碰撞计数都归零 | step=0 hit=0
[PASS] [AC2] V20 F09 恢复系数填 1.5 被夹到 1 并回写输入框 | in_e=1.0
[PASS] [AC2] V21 F10 质量填 0 时报错且结果区显示「—」而非 NaN | err=质量必须大于 0 o1=—
[PASS] [AC2] V21b F10 反向对照：质量改回正数后错误消失 | err=''
[PASS] [AC2] V22 F07 反弹高度逐次不增（h1≥h2≥…） | rows=[('P1', 2.0, 1.125, 0.633), ('P2', 1.5, 0.54, 0.194), ('P3', 1.2, 0.0, 0.0)]
[PASS] [AC2] V23 F08 6 组首次反弹高度都不超过初始高度 | rows=[('P1', 2.0, 1.125), ('P2', 1.5, 0.54), ('P3', 1.2, 0.0)]
[PASS] [AC2] V38 F13 十个控件都有 label 且可被 focus | controls=10 ok=10 bad=[]
[PASS] [AC2] V39 F14 改 data.json 里 P1 的初始高度后刷新页面，表格结果跟着变 | before=1.125 after=3.094 (b 2.0→5.5)

AC3 原文：rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。
判定方式：rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。 —— 路径一：解析 rubric.md 表格 24 行 × 5 列（编号/类型/阈值/判定方法/是否）；路径二：与包内独立的手写期望常量 docs/EXPECTED_RUBRIC.json（行数 24 与 视觉6/功能12/定量6 的字面量，不由 rubric.md 生成）逐条比对——一条从 rubric.md 解析得到，一条由手写常量给出，是两条各自独立的依据。压边界：行数恰 24、类型分布恰 视觉 6 / 功能 12 / 定量 6、是否列只允许「是」或「否」、阈值列每条必须含数字。反向对照：把某条的是否列写成「或许」必须报 V27 红；把阈值列的数字删掉必须报 V28 红——否则「恒判是」也能过。反证：注入 I01（删 rubric.md）必须报 V03/V24 红。逐对象：24 条 Q-01..Q-24 逐行打印类型与阈值。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC3] V24 rubric 24 行 × 5 列可解析 | rows=24 cols=[5]
[PASS] [AC3] V25 类型分布恰为 视觉6 / 功能12 / 定量6 | counts={'视觉': 6, '功能': 12, '定量': 6} expect={'视觉': 6, '功能': 12, '定量': 6}
[PASS] [AC3] V26 阈值列全部非空 | empty=0
[PASS] [AC3] V27 是否列只允许 是 或 否 | values=['是']
[PASS] [AC3] V28 阈值列每条含数字 | no_digit=0
[PASS] [AC3] V29 另一段正则独立重数恰为 24 条且与解析一致 | regex_rows=24 first=['Q-01'] last=['Q-24']
[PASS] [AC3] V30 判定方法列全部非空 | empty=0

AC4 原文：附素材来源与授权说明（覆盖训练并允许改写）。
判定方式：附素材来源与授权说明（覆盖训练并允许改写）。 —— 路径一：SOURCES.md 逐条列 4 个素材（data.json + 3 张线框 PNG），每条含「训练」与「改写」两词，对 4 个文件重算 sha256 与文档里记的逐位比对；路径二：正则扫 SOURCES.md/brief.md/README.md/BUILD.md 的外链，除 127.0.0.1 本机地址外必须为 0（文档声明与磁盘文件哈希是两条各自独立的依据）。压边界：素材恰为 4 个、授权两词在文档里各出现 ≥4 次、sha256 恰 64 位十六进制逐位相等、外部链接上限 0。反向对照：改掉一位 sha 必须报 V33 红；加一条外链必须报 V34 红。反证：注入 I03（SOURCES.md 改一位 sha）必须报 V33 红。逐对象：4 个素材逐个打印文件名与哈希比对结果。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC4] V31 SOURCES.md 列全 4 个素材 | rel=['data.json', 'wireframes/wf_anim.png', 'wireframes/wf_input.png', 'wireframes/wf_output.png']
[PASS] [AC4] V32 每条素材含 训练 与 改写 两词 | 训练=5 改写=5
[PASS] [AC4] V33 sha256 与盘上文件逐位一致 | checked=4 bad=[]
[PASS] [AC4] V34 无外链 / 第三方素材 | links=2 external=0

AC5 原文：属指定场景与题型，不与其他单重复。
判定方式：属指定场景与题型，不与其他单重复。 —— 路径一：metadata.json 断言 code=04647（五位前导零原样）、scene=phys、type=Visual Coding 物理与工程仿真、rubric_count=24；路径二：本单关键词集合与 neighbors.json 里其余同场景单的关键词集合求交集，必须为空（metadata.json 与 neighbors.json 是两条各自独立的依据）。压边界：code 必须五位且前导零不能丢、keywords ≥3 个、交集上限 0。反向对照：把 scene 改成别的词必须报 V36 红；把关键词写成与邻单相同必须报 V37 红。逐对象：场景 / 题型 / 题号 / 关键词交集 四项逐个打印。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC5] V36 metadata：code/scene/type/rubric_count=24 | code=04647 scene=phys type=Visual Coding 物理与工程仿真 rubric_count=24
[PASS] [AC5] V37 与相邻同场景单的关键词交集 = 0 | mine=6 inter={}

