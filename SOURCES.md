# 来源、工具与使用范围

按真实项目流程独立设计与制作。展厅、岛屿与灯塔为虚构演示场景，盐雾为合成数据。使用 Codex 设计效果、编写路径、原生动画与测试。Python 生成极坐标样本和场景细节，Chromium 实测，Playwright 驱动验证，Pillow 读取遮挡像素。独立审查只读复核。

|路径|来源与参与方式|
|---|---|
|brief、inputs/polar.csv、inputs/sweep.json、inputs/spec.md|本题编制的展项需求、点表、角速度、寿命和边界约定|
|reference/index.html、reference/scene.svg、reference/paths.json|自绘海岸、塔身和旋转扇形；可编辑矢量源与路径导出|
|reference/tide.js、reference/tide.css、reference/frames.csv、serve.mjs|本项目编写交互、样式和服务，按点表计算关键帧|
|tests、rubric、evidence、DESIGN.md、说明文字|本题独立核算、标准、运行截图与实测记录|

本项目自制素材、代码和成品允许客户用于 AI 模型训练、评测及改写加工。原需求引文仅供核验，权利归原权利人。未引入第三方图片、字体文件或真实业务记录。外部工具和运行环境不随包分发，不纳入本授权。