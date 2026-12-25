# 三维重建 · 从激光几何到混合训练

**[阅读教材 PDF](output/pdf/三维重建与混合建图.pdf)**　·　[连续推导与算例](src/continuity.txt)　·　[章节讲解](src/lessons.txt)　·　[基础正文](src/course.txt)　·　[推导与实验](src/seminar.txt)　·　[论文方法中译](src/methods_zh.txt)　·　[五篇论文伴读](output/pdf/三维重建_五篇论文精读与中文译文.pdf)

一本面向有 SLAM 经验读者的中文教材。公开版 281 页，13 章，68 节，94 道手推题。点击目录可进入各章，点击题目和解答可双向跳转。各章从具体观测或反例开始，讲解方法的来由、计算、结果和失效条件，章末配公开数据实训。

## 每章解决什么问题

| 页码 | 问题 | 检验方法 |
| --- | --- | --- |
| 5–14 | 墙点在下一帧还看得见吗？ | 比较重投影、量程与有符号深度差 |
| 15–28 | 单目照片如何产生可信深度？ | 从重复匹配到多视方差，核对 Middlebury、COLMAP |
| 29–40 | 多次测距怎样合成一张表面？ | 比较遮挡、截断带与留出覆盖率 |
| 41–51 | 为什么配准收敛后还能沿墙滑动？ | 分析法向和运动零空间，复算投影 ICP |
| 52–62 | 相邻像素能否连成面？ | 对照深度跳变、侧视网格和其他相机的穿越证据 |
| 63–71 | 为什么纹理可以吸收位姿错误？ | 用双线性采样和颜色拟合分开两类误差 |
| 72–83 | 颜色能否确定表面？ | 比较 NeRF、NeuS 的射线权重与零交叉 |
| 84–119 | 什么情况下需要拆分高斯？ | 核对中心和尺度梯度，再训练 3DGS |
| 120–134 | 如何把渲染深度变成可测量的网格？ | 检查 2DGS 交点、深度选择与 DTU 双向距离 |
| 135–145 | 多个高斯怎样共享几何？ | 对比网格绑定、SDF 约束和外推表现 |
| 146–168 | 如何让扶手与背景分别学习颜色？ | 计算透射率，实测留出遮挡，比较 18 组 CUDA 结果 |
| 169–189 | 渲染结果能否修正轨迹？ | 检查相机更新、激光约束和 Lightning-LM 离线地图 |
| 190–212 | 预训练模型的相机和点图能否进入 SLAM？ | 检查 π³、VGGT、VGGT-Ω 的换序、尺度和初值 |
| 213–221 | 符号、原始论文与数据 | 按引文编号查阅 |
| 222–257 | 主流论文与方法中译 | 从第 222 页跳转 |
| 258–281 | 手推参考答案 | 按章顺序排列 |

## 第 8 章的高斯复制实验

第 84–119 页沿一条渲染路径展开 11 节。透视投影、协方差与合成、并行光栅化、反传、增密、抗混叠和非线性相机均可从 PDF 书签定位。[连续正文排版](src/flow.py)按章节分配段落，正文固定字号。段落跨页时，标题、公式和图注按语义组织。

第 117 页的 [Redwood 对照实验](output/pdf/clone_lab.py) 固定几何、排序和墙色，测量 1564 条射线。直接复制、峰值减半和保持中心透射率，分别有 22、5、8 条射线改变遮挡判定。逐射线保持透射率时变化为零。翻转数衡量操作引起的变化，不能直接当作错误数。该对照为 CPU 实测，完整 DTU 训练留作独立实训。

~~~sh
python -m pip install numpy Pillow
python output/pdf/clone_lab.py
~~~

## 复算第 11 章

从第 5 页的 (520,197) 出发，先在第 12 页判断该点被谁挡住。第 52 页说明为什么不能把两层直接连成三角面。第 146–151 页讲清颜色合成和一次参数更新。第 163–168 页检验不给目标深度时的预测。

```sh
python -m pip install numpy Pillow
python output/pdf/chair.py
```

第 163–166 页的 [CPU 实验](output/pdf/chair.py) 把第 2 帧的灰度与深度改为缺失值重新训练，检查预测是否不变。第 166–168 页的 [GPU 实验](output/pdf/chair_gpu.py) 用 [CUDA](output/pdf/chair.cu) 进行多层反向传播。以下为 RTX 4090、CUDA 11.8、G++ 11 下的命令，其他设备需匹配相应架构和编译器。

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
- [Redwood 实训](output/pdf/redwood.py) 读取同目录的 [Open3D 公开样例压缩包](https://github.com/isl-org/open3d_downloads/releases/download/20220301-data/SampleRedwoodRGBDImages.zip)，无需解压。第 11 章使用留出帧深度标注遮挡，结果限定于已知遮挡条件下的局部合成。
- [几何与梯度检查](output/pdf/research_lab.py) 复算单平面退化、真实深度配合设定不透明度的合成示例，以及三组有限差分。两个程序均可将压缩包路径作为第一个参数。
- [换序实验](output/pdf/view_order.py) 的自检使用合成位姿，覆盖 10 种顺序、45 对相机、整体相似变换和局部漂移。自检不下载权重。

## 第 13 章 GPU 实训

第 210 页使用 [DTU 数据入口](https://github.com/hbb1/2d-gaussian-splatting) 中的 scan105。固定光照，按文件名排序，取从 0 开始的第 0、4、8、12、16、20、24、28、32、36 张。依次复制到项目根目录的 `views`，文件名从 `00` 到 `09`，保留原扩展名。

分别按 [π³](https://github.com/yyfz/Pi3)、[VGGT](https://github.com/facebookresearch/vggt)、[VGGT-Ω](https://github.com/facebookresearch/vggt-omega) 的官方说明准备 CUDA 环境，让对应包可导入。在各自的环境中执行相应的一行。Ω 的基准实验按[官方复现说明](https://github.com/facebookresearch/vggt-omega/blob/main/reproduction.md)使用重训的 1B、416 版本，请先申请权重并将路径替换为实际位置。

```sh
python output/pdf/view_order.py --model pi3 --images views --output pi3.npz
python output/pdf/view_order.py --model vggt --images views --output vggt.npz
python output/pdf/view_order.py --model omega --images views --output omega.npz --checkpoint vggt_omega_1b_416_reproduce.pt
```

先恢复原图像顺序，再计算相对位姿、归一化平移。对除原序外的九轮分别统计 `rot95_deg` 和 `trans95` 的中位数、最大值，用 `baseline_ratio` 检查整体尺度漂移。换序稳定性和绝对精度需要分别评价。第 211 页再用训练图初始化 3DGS，比较 SfM 与预测点图，并单独评估束调整的收益。

本版已运行 CPU 样例、自检和第 11 章 CUDA 实验。第 13 章 GPU 大模型推理与完整训练留作实训，论文表格中的数字来自原文。

## 论文附录

从目录进入第 222 页的阅读索引，各行可以点击。正文对应页的右下角可以跳到专题，专题页脚可返回阅读索引。

- **第 223–236 页**按研究问题对读主流论文，覆盖多视图立体、体融合、Poisson 网格、神经距离场、三维与二维高斯、平面、混合训练、激光融合和前馈重建。
- **第 230–231 页**重点比较 SuGaR、OMeGa 和 [Hybrid Mesh-Gaussian](https://arxiv.org/abs/2506.06988v1)。结合第 242–243 页的公式与实验解读，再回第 160 页分析缺少的消融组合。
- **第 237–243 页**聚焦五篇建图与混合训练论文。**第 244–252 页**收录 Gaussian-SLAM 的非官方正文与附录节译。

中文译文与独立导读分开标识。新增 [NeuS](https://arxiv.org/abs/2106.10689v3)、[3DGS](https://arxiv.org/abs/2308.04079v1)、[2DGS](https://arxiv.org/abs/2403.17888v3)、[GStex](https://arxiv.org/abs/2409.12954v3) 和 [π³](https://arxiv.org/abs/2507.13347v3) 的摘要节译及方法节译（第 253–257 页），原作者、来源、节选及改动说明见对应页。上述译文依据原作 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可提供。

## 论文伴读与排版

伴读前半册对读 Gaussian-SLAM、MonoGS、Gaussian-LIC、Gaussian-LIC2 和 Hybrid Mesh-Gaussian。第 9–17 页为 [Yugay 等，Gaussian-SLAM v2](https://arxiv.org/abs/2312.10070v2) 的非官方中文节译，压缩了部分段落、图表和附录，译文沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可。

[教材排版程序](src/build_pdf.py) 和 [伴读排版程序](src/build_reader.py) 使用 Windows 字体目录中的微软雅黑、Cambria、Arial 和 Consolas。字体文件未随仓库分发。原稿编号只标记内容顺序。正文按章连续排版，重建目录、章节书签、论文链接和习题往返链接。专题中的数学公式由 Matplotlib 输出为矢量图形，公式源码见专题正文。

```sh
python -m pip install reportlab Pillow matplotlib numpy
python src/build_pdf.py
python src/build_reader.py
```
