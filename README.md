# 雾岬灯塔 · 盐雾光点与回放

【需求】Visual Coding 创意编程任务（Visual Coding SVG 与动画）：给定参考图、自然语言需求、文档或数据，用代码交付可运行、可交互、可渲染的网页作品。
【本单场景】粒子效果；难度：中等。
【每题须含四部分】1. 原始需求（像真实委托，可含多轮演进）；2. 输入素材（参考图/设计稿/数据/文档）；3. 参考成品（可运行完整代码 + 构建说明）；4. 验收 rubric（鼓励相关专业从业者设计）。
【来源】真实委托脱敏，或由设计师、前端工程师等从业者按真实项目制作。难度须来自真实复杂度，不靠堆长度。

【权利与合规】素材、代码、成品来源可追溯，授权覆盖 AI 模型训练与评测并允许改写加工；不得含真实生产数据、有效凭证、个人隐私或无权对外交付的第三方内容；开源或购买素材须附来源与许可证。

## 验收原文

1. 一道完整的「粒子效果·Visual Coding SVG 与动画·中等」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。
2. 参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。
3. rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。
4. 附素材来源与授权说明（覆盖训练并允许改写）。
5. 属指定场景与题型，不与其他单重复。

## 逐项核验

1. brief/task.md R1–R4 从演示员的暂停讲解与观众回拖出发。将 brief、inputs 单独交给答题人即可。reference 为完整网页与可编辑附件，rubric/checklist.md 是独立判定表。
2. 初始 0° 朝右、90 个亮点。播放后拖到进度中点，2.00 秒显示 180°、120 个亮点。停留 650 ms 后数量及全部亮度不变。回到 1.00 秒为 90°、114 个亮点。可点刻度精确定位，以 ±0.01 s 逐帧步进。复位回 0，循环时跨过 4 秒连续播放，取消循环到终点停止，再播从 0 开始。单帧禁用播放，取消后恢复。截图见 evidence/dawn.png、evidence/half.png、evidence/quarter.png、evidence/reduced.png、evidence/mobile.png。
3. 15 帧 × 345 粒，按输入事件时刻与插值独立核验。位置误差小于 0.001 设计像素，亮度最大误差约 0.000000519，限值 0.00001。0 号粒子从灭到全亮，塔身采样 RGB 均为 (223,89,69)。2 秒目标错设为 181° 时判失败。见 evidence/frames.json 和 evidence/run.log。
4. 详见 SOURCES.md 及下表，含素材、成品、代码和改写范围。
5. 本题以旋转扇区的进入事件驱动盐雾，区别于仅沿路径移动或每帧随机喷发的粒子题。难点在跨圈余辉、寿命插值、倒拖重算、前景遮挡和减弱动效模式共享同一时钟。

按真实项目流程独立设计与制作。展厅、岛屿与灯塔为虚构演示场景，盐雾为合成数据。使用 Codex 设计效果、编写路径、原生动画与测试。Python 生成极坐标样本和场景细节，Chromium 实测，Playwright 驱动验证，Pillow 读取遮挡像素。独立审查只读复核。

|路径|来源与参与方式|
|---|---|
|brief、inputs/polar.csv、inputs/sweep.json、inputs/spec.md|本题编制的展项需求、点表、角速度、寿命和边界约定|
|reference/index.html、reference/scene.svg、reference/paths.json|自绘海岸、塔身和旋转扇形；可编辑矢量源与路径导出|
|reference/tide.js、reference/tide.css、reference/frames.csv、serve.mjs|本项目编写交互、样式和服务，按点表计算关键帧|
|tests、rubric、evidence、DESIGN.md、说明文字|本题独立核算、标准、运行截图与实测记录|

本项目自制素材、代码和成品允许客户用于 AI 模型训练、评测及改写加工。原需求引文仅供核验，权利归原权利人。未引入第三方图片、字体文件或真实业务记录。外部工具和运行环境不随包分发，不纳入本授权。

## 构建与复核

解压后在项目根目录用 Node.js 22 执行 `node serve.mjs`。无构建步骤，无须安装 npm 包。打开终端打印的回环地址，按 Ctrl+C 停止。也可双击 reference/index.html。仅需本机 Chromium 与系统字体，不使用远程资源。服务只开放成品，学员只领 brief 与 inputs 两个目录。文件使用 UTF-8。

复测工具与网页运行分离。测试机另有 Python 3.13.3、Playwright 1.59.0、Pillow 12.3.0 及 Chromium。根目录运行 python -B tests/verify.py ../result，末尾可加本机 Chromium 可执行文件路径。输出目录须为新路径，请勿用 -O 禁用断言。脚本启动服务，禁止非回环请求、禁用缓存，加载后切到离线状态，检查交互、异常、窄屏、文件直开与服务退出。重新打开页面回到初始状态。证据见 evidence/run.log。字体栅格化会随系统变化，请在同机同缩放重渲场景。


## 复测记录

循环跨圈后取消循环，当前圈继续前进，到 4 秒停止。点表与参数为自包含快照，修改输入后需同步更新参考代码和关键帧。 原始测试见 evidence/run.log，复测见 evidence/verified.log。命令为 python -B tests/verify.py ../observed，测试机另指定本地 Chromium 可执行路径。

```text
2026-12-29T09:25:08+08:00 Windows 10.0.19045 Python 3.13.3 Playwright 1.59.0 Pillow 12.3.0
node -v v22.23.1
node serve.mjs
listening /reference/index.html
Chromium 161.0.8219.4
resources [['index.html', 200, 'text/html; charset=utf-8'], ['tide.css', 200, 'text/css; charset=utf-8'], ['tide.js', 200, 'text/javascript; charset=utf-8']]
offline True
paths 77 initial [0, 0.0, 90]
frozen 650ms [200, 180.0, 120]
wrong target 181°
NEGATIVE rejected (assertion failure)
reverse [100, 90.0, 114]
drop0 covered (223, 89, 69)
frames / dots 15 345 maxOpacityError 5.185185187051022e-07 maxPositionError 4.43961293735052e-13
loop off during second lap 8 31 暂停
frozen 650ms [1, 0.9, 91]
wrap, stop, replay, reset, single-step, resume control PASS
mobile controls PASS
console & exceptions [] nonlocal requests []
server exit 0 
2026-12-29T09:25:22+08:00 PASS
exit=0
```
