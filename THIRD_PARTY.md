# 第三方来源、修改和再发布

项目原创的网页、镜头编排、互动逻辑、程序化树木、粒子造型和构建脚本采用 [Apache-2.0](LICENSE)。下列资源保留各自的许可。完整著作权与授权文本随源码附带，单文件贺卡也在「设置 → 这棵树的小巧思 → 离线阅读全部许可证」内提供副本。

## 随贺卡交付的资源

| 资源 | 作者与授权 | 在贺卡中怎样使用 |
| --- | --- | --- |
| Santa，LOD 1，v1 | tevy，[作者页面](https://tevy.dev/models/santa)，[源 GLB](https://tevy.dev/models/santa/v1/lod1.glb)，[CC0 1.0](licenses/CC0-1.0.txt) | 网格、骨架及颜色和法线贴图。加入坐姿、姿态调整和抛种子的动作，转换贴图并将顶点和姿势打包到网页。原件在 `src/convoy/models/santa.glb`。 |
| Reindeer，LOD 1，v1 | tevy，[作者页面](https://tevy.dev/models/reindeer)，[源 GLB](https://tevy.dev/models/reindeer/v1/lod1.glb)，[CC0 1.0](licenses/CC0-1.0.txt) | 调整角色外形，添加眼部和挽具，为鹿队设计飞行步态。原始模型、骨架与贴图在 `src/convoy/models/reindeer.glb`。两份 GLB 的 `asset.copyright` 都注明 CC0。 |
| MediaPipe Tasks Vision，`0.10.22-rc.20250304` | Google / MediaPipe 作者，[固定版本分发包](https://registry.npmjs.org/@mediapipe/tasks-vision/-/tasks-vision-0.10.22-rc.20250304.tgz)，[上游代码](https://github.com/google-ai-edge/mediapipe)，[附带许可证](hand-tracking/LICENSE.txt) | 浏览器端识别运行时。将 JS 与带 SIMD / 不带 SIMD 的两组官方 WASM 加载器和二进制包装为可从本地读取的三个脚本，去掉开发用的 source map 指向。原始加载器和 WASM 字节均保留。MediaPipe 采用 Apache-2.0，运行时还有下文的第三方声明。 |
| MediaPipe Gesture Recognizer，float16，版本 1 | Google，[官方模型目录](https://ai.google.dev/edge/mediapipe/solutions/vision/gesture_recognizer#models)，[模型卡及 Apache-2.0 声明](https://huggingface.co/litert-community/MediaPipe-GestureRecognizer)，[官方权重](https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/1/gesture_recognizer.task) | 原样以 Base64 嵌在 `hand-tracking/vision.js`。原包包含手掌检测、手部关键点、手势嵌入和手势分类模型。项目选取张掌和握拳两类动作，编写判断与交互。 |
| Hash without Sine | David Hoskins，2014，[原作](https://www.shadertoy.com/view/4djSRW)，[带作者与 MIT 声明的函数出处](https://github.com/patriciogonzalezvivo/lygia/blob/main/generative/random.glsl)，[MIT 全文](licenses/David-Hoskins-MIT.txt) | 雪面和银河中部分生成伪随机数的着色器函数使用了这一写法。整个银河的构图、分层、云尘着色与星点组合由本项目实现。 |

### 运行时的其他许可

MediaPipe 交付的是上游预编译包。随包的 Apache 和 Lucent 声明见 [hand-tracking/LICENSE.txt](hand-tracking/LICENSE.txt)。为再次分发该二进制，另附以下上游组件或相关运行库的许可。这些说明也适用于嵌入 HTML 的同一份二进制。

| 组件或组件组 | 授权文本及对应上游 |
| --- | --- |
| TensorFlow Lite、Abseil、FlatBuffers、gemmlowp、ruy、OpenCV | [TensorFlow](licenses/TensorFlow.txt)、[Abseil](licenses/Abseil.txt)、[FlatBuffers](licenses/FlatBuffers.txt)、[gemmlowp](licenses/Gemmlowp.txt)、[ruy](licenses/Ruy.txt)、[OpenCV](licenses/OpenCV.txt)。上游依赖清单见 [MediaPipe WORKSPACE](https://github.com/google-ai-edge/mediapipe/blob/v0.10.22/WORKSPACE)。 |
| Protocol Buffers、XNNPACK 与相关工具库 | [Protobuf](licenses/Protobuf.txt)、[XNNPACK](licenses/XNNPACK.txt)、[pthreadpool](licenses/PThreadPool.txt)、[cpuinfo](licenses/CPUInfo.txt)、[FP16](licenses/FP16.txt)、[FXdiv](licenses/FXdiv.txt)。上游见 [Protocol Buffers](https://github.com/protocolbuffers/protobuf) 和 [XNNPACK](https://github.com/google/XNNPACK)。 |
| Eigen | [MPL-2.0](licenses/Eigen-MPL-2.0.txt)。该库随运行时以编译形式提供，此项目未修改其文件。[TensorFlow 的构建清单](https://github.com/tensorflow/tensorflow/blob/5329ec8dd396487982ef3e743f98c0195af39a6b/third_party/eigen3/workspace.bzl) 指定了可免费下载的 [Eigen 源码快照](https://gitlab.com/libeigen/eigen/-/tree/33d0937c6bdf5ec999939fb17f2a553183d14a74)，另附[上游分文件许可说明](licenses/Eigen-notices.txt)。MPL 的源码与修改义务适用于其覆盖的文件。 |
| Emscripten 与 C/C++ 运行库 | [Emscripten](licenses/Emscripten.txt)、[LLVM libc++](licenses/LLVM-libcxx.txt)、[musl](licenses/Musl.txt)。另见 [Emscripten 上游](https://github.com/emscripten-core/emscripten)。 |

### 下载与校验

以下为上游原件的 SHA-256。浏览器版对部分资源使用了编码或转换，表内指解码后的原始对象。

| 原件 | SHA-256 |
| --- | --- |
| Santa GLB | `1fc8fed311e13e6617b52a6e3f3a8d499fa1ab9049c0d6c47b8146c11ce3c6f9` |
| Reindeer GLB | `81530c28c8328400d00a6a9a870eee2645c040b603d99c10610841af93e37f8c` |
| Tasks Vision npm tarball | `22394f64b4ad92d1e97a586ea08002d73735a390b726af40beac9bb3b0cc6563` |
| Gesture Recognizer .task | `97952348cf6a6a4915c2ea1496b4b37ebabc50cbbf80571435643c455f2b0482` |
| SIMD WASM | `f00ec4731faa23b3e714d00e88d4d10e2df5c0a427d3a2b4ae6e3526fdd14ef7` |
| 无 SIMD 的 WASM | `3821ea9b1f7fb8c549ef2a064ef5c85750bf375c545a49fd6eea0df44a95f1f4` |

## 重新烘焙时用到的工具

浏览器运行成品时无需安装这些开发依赖。仅在从原始 GLB 重新生成角色时，构建脚本才会使用 [meshoptimizer 0.22（MIT）](https://github.com/zeux/meshoptimizer/blob/v0.22/LICENSE.md)、[Three.js r180（MIT）](https://github.com/mrdoob/three.js/blob/r180/LICENSE) 分发的 [Basis Universal 解码器（Apache-2.0）](https://github.com/BinomialLLC/basis_universal/blob/master/LICENSE)、[NumPy](https://numpy.org/doc/stable/license.html)、[SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) 与 [Pillow](https://pillow.readthedocs.io/en/stable/about.html#license)。它们的安装包不随本仓库或贺卡交付。

## 设计与公式参考

- 雪地淡出的抖动参考 Jorge Jimenez 的 Interleaved Gradient Noise 数学方法。[作者讲解](https://www.iryoku.com/next-generation-post-processing-in-call-of-duty-advanced-warfare/)
- 松树的出土和子叶展开参考美国林务局《Loblolly Pine》第二章图 2-15 中的火炬松幼苗。项目通过几何与时间曲线表现这些阶段。[美国林务局原书](https://research.fs.usda.gov/treesearch/734)
- 公开版的 D「星涟」用五个不同倾角的椭圆轨道和七个星团重新构成。项目不分发私人参考视频、截图或音乐。

## 怎样再发布

可以公开源码、修改、再分发并用于商业项目。分发自己的版本时，请附上适用的许可证、上游声明及 NOTICE，在改过的文件上标明修改；若分发修改过的 MPL 覆盖文件，还需按 MPL 提供相应源码。请保留角色和模型各自的来源记录。单文件构建脚本会把上述许可嵌进成品。
