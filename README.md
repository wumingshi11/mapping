# 三维重建 · 从激光几何到混合训练

**[按章阅读 Markdown](output/markdown/README.md)**　·　[从 Markdown 生成 A4 PDF](#从-markdown-生成-a4-pdf)　·　[扩展推导与实测](src/workshop.txt)　·　[连续推导与算例](src/continuity.txt)　·　[章节讲解](src/lessons.txt)　·　[基础正文](src/course.txt)　·　[推导与实验](src/seminar.txt)　·　[论文方法中译](src/methods_zh.txt)　·　[五篇论文伴读](output/pdf/三维重建_五篇论文精读与中文译文.pdf)

一本面向有 SLAM 经验读者的中文教材。以 Markdown 为原稿，按 A4 竖版排印。14 章、76 节，另有 19 讲论文精讲与实训。正文 120 道手推题与精讲 78 道推算题共 198 道，答案附在各章和各讲末尾。点击目录可进入各章，点击题目和解答可双向跳转。各章从具体观测或反例开始，讲解方法的来由、计算、结果和失效条件，章末配公开数据实训。

## 按章节阅读 Markdown

[总目录](output/markdown/README.md) 收录 14 章正文和 19 讲论文精讲，每章、每讲各有一个 Markdown 文件。章首列出小节与配套论文，章末附手推题解答，点击题号旁的链接可返回原题。插图在各文档旁的 [assets 目录](output/markdown/assets) 中，离线阅读时保留目录结构。

从 [五帧 RGB-D 实例](output/markdown/guide.md) 开始学习，或直接进入 [第 11 章 网格与高斯联合训练](output/markdown/chapters/11-网格与高斯联合训练.md)、[Hybrid Mesh-Gaussian 精讲](output/markdown/papers/09-mesh-gaussian.md) 和 [混合渲染论文对读](output/markdown/reading/07.md)。[符号、参考文献与公开数据](output/markdown/references.md) 可以单独查阅。

## 按发展脉络阅读

从[表面重建、渲染与定位](output/markdown/guide.md#history)进入全书。第 13 章梳理[从多视图匹配到联合预测](output/markdown/chapters/13-前馈几何.md#history13)的演变。第 14 章沿[联合滤波、关键帧与学习型 SLAM](output/markdown/chapters/14-SLAM.md#history14)讲到[两代 VGGT-SLAM 的子图拼接](output/markdown/chapters/14-SLAM.md#submap-history)。

## 每章解决什么问题

| 页码 | 问题 | 检验方法 |
| --- | --- | --- |
| 5–15 | 墙点在下一帧还看得见吗？ | 比较重投影、量程与有符号深度差 |
| 16–31 | 单目照片如何产生可信深度？ | 从重复匹配到多视方差，核对 Middlebury、COLMAP |
| 32–47 | 多次测距怎样合成一张表面？ | 比较遮挡、截断带与留出覆盖率 |
| 48–59 | 为什么配准收敛后还能沿墙滑动？ | 分析法向和运动零空间，复算投影 ICP |
| 60–71 | 相邻像素能否连成面？ | 对照深度跳变、侧视网格和其他相机的穿越证据 |
| 72–81 | 为什么纹理可以吸收位姿错误？ | 用双线性采样和颜色拟合分开两类误差 |
| 82–94 | 颜色能否确定表面？ | 比较 NeRF、NeuS 的射线权重与零交叉 |
| 95–131 | 什么情况下需要拆分高斯？ | 核对中心和尺度梯度，再训练 3DGS |
| 132–153 | 如何把渲染深度变成可测量的网格？ | 检查 2DGS 交点、深度选择与 DTU 双向距离 |
| 154–167 | 多个高斯怎样共享几何？ | 对比网格绑定、SDF 约束和外推表现 |
| 168–199 | 如何让扶手与背景分别学习颜色？ | 计算透射率，实测留出遮挡，比较 18 组 CUDA 结果 |
| 200–225 | 渲染结果能否修正轨迹？ | 检查相机更新、激光约束和 Lightning-LM 离线地图 |
| [第 13 章　前馈几何](output/markdown/chapters/13-前馈几何.md) | 前馈预测恢复了哪些几何量？ | 检验点图、换序、尺度与 3DGS 初值 |
| [第 14 章　SLAM](output/markdown/chapters/14-SLAM.md) | 相对观测如何改变历史轨迹与地图？ | 跟踪、稠密 BA、回环与失跟恢复 |
| 256–264 | 符号、原始论文与数据 | 按引文编号查阅 |
| 265–428 | 论文精讲与实训 | 从第 265 页跳转到 19 讲与配套正文 |
| 429–464 | 论文对读、方法中译与节译 | 第 429 页为独立索引 |
| 465–513 | 参考答案 | 465–494 页为正文解答，495–513 页为论文精讲解答 |

## 从教材过渡到原论文

已有 SLAM 和可微渲染基础时，可以从第 265 页开始。每讲开头给原文与正文入口。读到实验表时，先遮住讲解，写清两行之间变了哪些条件、该指标不能说明什么，再读本书分析。题号以 P 开头的推算题可往返跳转到书末答案。

| 页码 | 论文与工程 | 读完后应能独立检查 |
| --- | --- | --- |
| 266–295 | COLMAP、MVSNet、KinectFusion、BundleFusion、Screened Poisson、NeRF、NeuS | 重建的深度、零交叉和可见面何时不同 |
| 296–319 | 3DGS、2DGS、PGSR | 区分屏幕梯度和世界梯度，检查深度读数与回投门限 |
| 320–348 | SuGaR、OMeGa、GS-SDF、Hybrid Mesh-Gaussian、GStex | 按颜色、透射率、几何拆开网格与高斯的梯度 |
| 349–374 | MonoGS、Gaussian-SLAM、Gaussian-LIC、LIC2、Lightning-LM | 定位退化方向、判断地图反馈和图集是否有用 |
| 375–407 | DUSt3R、MASt3R-SLAM、VGGT、π³、Pi3X、VGGT-Ω | 检查相机、尺度、换序、基准权重与评测条件 |
| 408–428 | DA3、MapAnything、Pi3X 与混合建图综合实训 | 用未参与拟合的点分开检验投影、三维距离和遮挡 |

[精讲原稿](src/papers)按问题组织。论文数值、随书实测、说明机制的算例与 GPU 复现任务分别说明。各讲是作者讲解，译文范围见第 429 页。

### 新增七组 CPU 实验

运行环境为 Python 3.10 及以上、NumPy 和 Pillow。数据使用仓库中已有的 Redwood 样例。命令从仓库根目录执行，带 `--save` 会把同名记录写到当前目录。重新生成书中曲线时可先在空目录核对，再将对应 JSON 放进 `src`。旧版的 [五项对照](#五项可复算的对照) 也仍然保留。

| 程序与记录 | 可复核的结果 |
| --- | --- |
| [plane_sweep.py](output/pdf/plane_sweep.py) · [记录](src/plane_runs.json) | 3236 个参考窗口，25 层深度。2 px 往返门限留下的 71 对深度冲突中，70 对来自深度边缘 |
| [study_lab.py](output/pdf/study_lab.py) · [记录](src/study_runs.json) | 在同一组扰动中比较筛选、抗差和两者同时启用。解析模型的薄片、曲率、耦合和注意力开销另绘图 |
| [mask_lab.py](output/pdf/mask_lab.py) · [记录](src/mask_runs.json) | 3 种图集分辨率、10 种监督设置。48 格基准的留出 PSNR 为 33.245 dB |
| [bridge_lab.py](output/pdf/bridge_lab.py) · [记录](src/bridge_runs.json) | 239373 点的六列位姿差分，模拟时差和外参混淆，678 个尺度锚点与 15981 个留出点 |
| [atlas_probe.py](output/pdf/atlas_probe.py) · [记录](src/atlas_runs.json) | 透视正确与线性 UV 插值、投影开孔与四层贴图压力测试，含第 369–370 页灰度图数据 |
| [window_lab.py](output/pdf/window_lab.py) · [记录](src/window_runs.json) | 16659 个实测点的方向扰动，五帧注意力换序，600 个图块的精确分块检查 |
| [capstone_lab.py](output/pdf/capstone_lab.py) · [记录](src/capstone_runs.json) | 固定相机，共 17 个前景比例。联合重训在 +2% 时留出 PSNR 为 33.763 dB，高于原始测深位置的 33.245 dB |

~~~sh
python output/pdf/plane_sweep.py --save
python output/pdf/study_lab.py --save
python output/pdf/mask_lab.py --save
python output/pdf/bridge_lab.py --save
python output/pdf/atlas_probe.py --save
python output/pdf/window_lab.py --save
python output/pdf/capstone_lab.py --save
~~~

综合实训用实测深度构造可控的点图误差，实际训练纹理和透明度。增加固定偏差后的画质变化只说明该裁剪和该模型的行为。前馈大模型、整套 SLAM 与原论文全量训练另列为 GPU 项目。

## 五项可复算的对照

这些实验使用仓库自带的 Redwood 五帧样例。可先看同一个扶手遮挡处的深度，再看它怎样影响墙面纹理和相机更新。每项都有[程序运行记录](src/measurements.txt)。以下是本书的局部实验，论文结果另按原表标注。

| 起始页 | 程序 | 可以检验的结果 |
| --- | --- | --- |
| 44 | [TSDF 体融合](output/pdf/volume_lab.py) | 对比 9 组配置。5 mm 体素、20 mm 截断时，有效射线中 99 条误差超过 100 mm，74 条在边缘 |
| 147 | [局部盘面](output/pdf/disc_lab.py) | 对比 12 种配置和读数。密盘组从过半层交点改用期望深度，大于 100 mm 的误差从 54 个增至 106 个 |
| 194 | [网格贴图与高斯联合训练](output/pdf/atlas_lab.py) | 12 组各训练 160 步。48×48 贴图的留出 PSNR 从固定前景时的 32.684 增至联合更新的 33.245 dB |
| 220 | [光度配准](output/pdf/track_lab.py) | 固定 242431 个点，扫描 49 个位置。实际目标深度仅用于建立这次诊断的可见集合 |
| 249 | [点图对齐](output/pdf/pointmap_lab.py) | 只在左区定标。右区沿源射线放大 10% 时，三维误差中位数 197.16 mm，投影差中位数 1.20 px |

在项目根目录运行。点图与配准实验使用人为注入的偏差，盘面实验冻结几何，均不需要预训练权重。

~~~sh
python -m pip install numpy Pillow
python output/pdf/volume_lab.py
python output/pdf/disc_lab.py
python output/pdf/atlas_lab.py
python output/pdf/track_lab.py
python output/pdf/pointmap_lab.py
~~~

排版直接读取[随书数值](src/regions.json)。如需从头生成误差图，先在根目录创建 `tmp/pdfs`，进入该目录运行以下命令。前两项会写入或更新 `volumes.npz` 和 `discs.npz`，最后一项重新拟合图集并更新图中数值。

~~~sh
python ../../output/pdf/volume_lab.py --save
python ../../output/pdf/disc_lab.py --save
python ../../src/rebuild_regions.py
~~~

## 第 8 章的高斯复制实验

第 95–131 页沿一条渲染路径展开 11 节。透视投影、协方差与合成、并行光栅化、反传、增密、抗混叠和非线性相机均可从 PDF 书签定位。[连续正文排版](src/flow.py)按章节分配段落，正文固定字号。段落跨页时，标题、公式和图注按语义组织。

第 129 页的 [Redwood 对照实验](output/pdf/clone_lab.py) 固定几何、排序和墙色，测量 1564 条射线。直接复制、峰值减半和保持中心透射率，分别有 22、5、8 条射线改变遮挡判定。逐射线保持透射率时变化为零。翻转数衡量操作引起的变化，不能直接当作错误数。该对照为 CPU 实测，完整 DTU 训练留作独立实训。

~~~sh
python -m pip install numpy Pillow
python output/pdf/clone_lab.py
~~~

## 复算第 11 章

从第 5 页的 (520,197) 出发，先在第 13 页判断该点被谁挡住。第 60 页说明为什么不能把两层直接连成三角面。第 168–175 页讲清颜色合成和一次参数更新。第 189–194 页检验不给目标深度时的预测。

```sh
python -m pip install numpy Pillow
python output/pdf/chair.py
```

第 189–192 页的 [CPU 实验](output/pdf/chair.py) 把第 2 帧的灰度与深度改为缺失值重新训练，检查预测是否不变。第 192–194 页的 [GPU 实验](output/pdf/chair_gpu.py) 用 [CUDA](output/pdf/chair.cu) 进行多层反向传播。以下为 RTX 4090、CUDA 11.8、G++ 11 下的命令，其他设备需匹配相应架构和编译器。

```sh
cd output/pdf
nvcc -ccbin g++-11 -O2 -arch=sm_89 -Xcompiler -fPIC --shared chair.cu -o chair.so.cuda
python3 chair_gpu.py
```

[GPU 实测记录](src/chair_gpu.txt) 逐行给出步数、模式、辅助项系数、训练均方误差、三项留出 PSNR 和遮挡 IoU。模式 0 同时学习纹素和不透明度，1 只学习纹素，2 只学习不透明度。PSNR 依次对应全体参考点、可见墙面、前景遮挡。实验用 1564 个参考点及固定的投影几何，各条参考射线独立优化，未包含整场景增密和网格提取。

## 在 CPU 上复算

在项目根目录使用 Python 3.10 或更新版本运行。

```sh
python -m pip install numpy Pillow
python output/pdf/redwood.py
python output/pdf/research_lab.py
python output/pdf/view_order.py --self-test
python output/pdf/advanced_lab.py --json run01.json
```

- [贯穿实训](output/pdf/advanced_lab.py) 读取仓库内的五帧 Redwood 数据，覆盖遮挡融合、投影 ICP、纹理拟合与受控高斯梯度测试。[本书运行结果](src/results.json) 用于重绘图 4.2 和图 11.4。第 2 帧在配准时用作目标，在融合和纹理实验中分别留出深度和灰度。程序拒绝覆盖已有记录，再次运行请更换文件名或省略 `--json run01.json`。
- [Redwood 实训](output/pdf/redwood.py) 读取同目录的 [Open3D 公开样例压缩包](https://github.com/isl-org/open3d_downloads/releases/download/20220301-data/SampleRedwoodRGBDImages.zip)，无需解压。第 11 章的首项实训使用留出帧深度标注遮挡。后续实训由模型预测遮挡，留出深度只用于评分。
- [几何与梯度检查](output/pdf/research_lab.py) 复算单平面退化、真实深度配合设定不透明度的合成示例，以及三组有限差分。redwood.py 和 research_lab.py 均可将压缩包路径作为第一个参数。
- [换序实验](output/pdf/view_order.py) 的自检使用合成位姿，覆盖 10 种顺序、45 对相机、整体相似变换和局部漂移。自检不下载权重。

## 第 13、14 章五帧实训

运行 [geometry_slam_lab.py](output/pdf/geometry_slam_lab.py) 复算第 13.6 节的点图误差和第 14.8 节的跨帧约束，使用随书 Redwood 样例和 CPU。第 14 章的五帧参考位姿只用于评分，首尾重叠实验只验证平移图优化。

## 第 13 章 GPU 实训

第 253 页使用 [DTU 数据入口](https://github.com/hbb1/2d-gaussian-splatting) 中的 scan105。固定光照，按文件名排序，取从 0 开始的第 0、4、8、12、16、20、24、28、32、36 张。依次复制到项目根目录的 `views`，文件名从 `00` 到 `09`，保留原扩展名。

分别按 [π³](https://github.com/yyfz/Pi3)、[VGGT](https://github.com/facebookresearch/vggt)、[VGGT-Ω](https://github.com/facebookresearch/vggt-omega) 的官方说明准备 CUDA 环境，让对应包可导入。在各自的环境中执行相应的一行。Ω 的基准实验按[官方复现说明](https://github.com/facebookresearch/vggt-omega/blob/main/reproduction.md)使用重训的 1B、416 版本，请先申请权重并将路径替换为实际位置。

```sh
python output/pdf/view_order.py --model pi3 --images views --output pi3.npz
python output/pdf/view_order.py --model vggt --images views --output vggt.npz
python output/pdf/view_order.py --model omega --images views --output omega.npz --checkpoint vggt_omega_1b_416_reproduce.pt
```

先恢复原图像顺序，再计算相对位姿、归一化平移。对除原序外的九轮分别统计 `rot95_deg` 和 `trans95` 的中位数、最大值，用 `baseline_ratio` 检查整体尺度漂移。换序稳定性和绝对精度需要分别评价。第 254 页再用训练图初始化 3DGS，比较 SfM 与预测点图，并单独评估束调整的收益。

本版已运行 CPU 样例、自检和第 11 章 CUDA 实验。第 13 章 GPU 大模型推理与完整训练留作实训，论文表格中的数字来自原文。

## 论文附录

从目录进入第 429 页的阅读索引，各行可以点击。正文对应页的右下角可以跳到专题，专题页脚可返回阅读索引。

- **第 430–443 页**按研究问题对读主流论文，覆盖多视图立体、体融合、Poisson 网格、神经距离场、三维与二维高斯、平面、混合训练、激光融合和前馈重建。
- **第 437–438 页**重点比较 SuGaR、OMeGa 和 [Hybrid Mesh-Gaussian](https://arxiv.org/abs/2506.06988v1)。结合第 449–450 页的公式与实验解读，再回第 185 页分析缺少的消融组合。
- **第 444–450 页**聚焦五篇建图与混合训练论文。**第 451–459 页**收录 Gaussian-SLAM 的非官方正文与附录节译。

中文译文与独立导读分开标识。新增 [NeuS](https://arxiv.org/abs/2106.10689v3)、[3DGS](https://arxiv.org/abs/2308.04079v1)、[2DGS](https://arxiv.org/abs/2403.17888v3)、[GStex](https://arxiv.org/abs/2409.12954v3) 和 [π³](https://arxiv.org/abs/2507.13347v3) 的摘要节译及方法节译（第 460–464 页），原作者、来源、节选及改动说明见对应页。上述译文依据原作 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可提供。

## 论文伴读与排版

伴读前半册对读 Gaussian-SLAM、MonoGS、Gaussian-LIC、Gaussian-LIC2 和 Hybrid Mesh-Gaussian。第 9–17 页为 [Yugay 等，Gaussian-SLAM v2](https://arxiv.org/abs/2312.10070v2) 的非官方中文节译，压缩了部分段落、图表和附录，译文沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可。

[教材排版程序](src/build_pdf.py) 和 [伴读排版程序](src/build_reader.py) 使用 Windows 字体目录中的微软雅黑、Cambria、Arial 和 Consolas。字体文件未随仓库分发。原稿编号只标记内容顺序。正文按章连续排版，重建目录、章节书签、论文链接和习题往返链接。专题中的数学公式由 Matplotlib 输出为矢量图形，公式源码见专题正文。

```sh
python -m pip install reportlab Pillow matplotlib numpy pypdf
python src/build_reader.py
```


### 从 Markdown 生成 A4 PDF

第 13、14 章已在 Markdown 中拆分，现有 PDF 和排版模板保留拆分前的内容。当前请直接校对 Markdown。章节链接、公式块、插图、习题和答案可在仓库根目录检查。

~~~sh
python -m pip install Pillow markdown-it-py
python src/check_markdown.py
~~~

默认检查 `output/markdown`。若使用单独的教材目录，可将它的绝对路径写入仓库根目录的 `book-root.txt`。
