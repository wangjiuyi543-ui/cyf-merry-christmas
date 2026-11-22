# 银河圣诞树 · Starlit Christmas Tree

一张可以握在手里玩的 3D 圣诞贺卡。抬头看驯鹿雪橇穿过银河，跟着一粒松树种子落到雪地，等它发芽、长大，再去树上找三份小礼物。星光落到树尖后，你还可以把整棵树化成一团粒子，用手掌把它们重新聚拢。

## 打开贺卡

- **单文件版**　从 [GitHub Releases](https://github.com/wangjiuyi543-ui/starlit-christmas-tree/releases) 下载 `starlit-christmas-tree.html`，在电脑上用 Edge 或 Chrome 打开。单文件包含画面、角色和手势模型，可离线使用。
- **源码版**　下载并解压整个仓库后打开 `index.html`。请把旁边的 `hand-tracking/` 一起保留。也可以在仓库目录运行 `python -m http.server 8000 --bind 127.0.0.1`，然后访问 [本机预览](http://localhost:8000)。
- **交互**　拖动旋转，滚轮缩放，点击礼物读祝福。进入粒子模式后，张开手掌让粒子散开，握拳让它们聚合。没有摄像头或没有授权时，可以直接用画面上的按钮。左下角的星星可以调雪量、选粒子颜色和开关帧率面板。

摄像头在你点「用手控制」并授权后启动。视频帧和手势推理都在浏览器本机处理。通过网络部署时请使用 HTTPS，自己在电脑上预览可用 localhost。使用摄像头需要浏览器权限和可用的摄像头。设备与浏览器会影响实际帧率。

## 画面怎样生成

网页用 JavaScript 和 WebGL 实时绘制。树枝与松针用程序生成，银河用多尺度噪声与星点绘制。雪橇、缰绳和动作由项目编排，圣诞老人和驯鹿使用经过调整的开源角色模型。

粒子云有 **27,376 颗**粒子。每颗粒子有自己的散开位置和各个树形中的归宿。一次从中心向外扩张的球壳依次改变它们的颜色。四款造型是 A「星尘缎带」、B「极光帷幕」、C「冬夜星图」和 D「星涟」。公开版的 D 由五道倾斜星环与七个星团构成。

## 修改和构建

已提交的 `index.html` 可以直接运行。编辑贺卡文字、镜头、树木与雪景可从这个文件开始。

| 要改的内容 | 文件或命令 |
| --- | --- |
| 粒子造型、聚散轨迹、光点外观 | `src/particles/`，改后在仓库根目录运行 `python tools/rebuild_particles.py`，需要 Node.js |
| 雪橇队角色、姿势与挽具 | 原始 GLB 与转换代码见 `src/convoy/` |
| 生成可直接转发的 HTML | 在仓库根目录运行 `python tools/build_single.py`，生成 `dist/starlit-christmas-tree.html`，含离线许可证 |
| 手势识别运行时与训练权重 | `hand-tracking/`，来源、版本、包装方式和校验值见第三方说明 |

如需重新烘焙角色，先在 `src/convoy/` 运行 `npm ci --ignore-scripts`、`npm run unpack`。在自己的 Python 环境安装 `numpy scipy pillow`，再运行 `python bake.py`，角色数据会重新写入项目的 `index.html`。

要复核发行包里的第三方文件，可联网运行 `python tools/verify_upstream.py`。它会下载固定版本的上游原件，检查 SHA-256，并把嵌入网页的手势权重、WASM 和加载器解码后逐一比对。

## 许可与致谢

项目原创代码以 **Apache License 2.0** 公开。圣诞老人和驯鹿来自 **tevy（CC0 1.0）**，手势识别使用 **Google MediaPipe** 的程序和模型。发布副本时请一并保留许可文本、版权声明、第三方说明，并标明自己的修改。详见 [项目许可证](LICENSE)、[NOTICE](NOTICE) 和 [第三方来源与逐项许可](THIRD_PARTY.md)。
