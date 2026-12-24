# 三维重建 · 从激光几何到混合训练

**[阅读研究生研习版 PDF](output/pdf/三维重建_研究生研习版.pdf)**　·　[五篇论文精读与中文译文](output/pdf/三维重建_五篇论文精读与中文译文.pdf)　·　[教材正文](src/course.txt)　·　[伴读正文](src/reader.txt)

这本中文教材面向有 SLAM 基础的读者。全书 114 页，13 章，配有公开数据集实训和 65 道手推题。点击题目可查看书末解答，再从解答返回原题。新版增补 26 篇研究论文（文献编号 34–59），将论文原表、教学目标和本地实测值分开标注。

## 怎样读

| 页码 | 研究问题 | 代表方法 |
| --- | --- | --- |
| 3–14 | 如何从图像恢复深度，基线和匹配代价怎样影响精度？ | 双目、SGM、COLMAP、MVSNet |
| 15–25 | 怎样融合深度？同一面墙上的点再多，哪些运动仍然不可观？ | TSDF、KinectFusion、ElasticFusion、BundleFusion、平面配准 |
| 26–39 | 怎样得到连续表面、网格、UV 和可训练纹理？ | Poisson、nvdiffrec、NeRF、NeuS、Neuralangelo |
| 40–56 | 渲染得清楚时，深度为什么仍可能错？ | 3DGS、Mip-Splatting、Scaffold-GS、3DGUT、2DGS、RaDe-GS、PGSR |
| 57–71 | 网格、平面、SDF 和高斯如何分工，损失更新哪些变量？ | SuGaR、GOF、GS-SDF、GStex、混合训练 |
| 72–83 | 哪些观测能约束轨迹，回环后地图怎样更新？ | FAST-LIO2、R3LIVE、FAST-LIVO2、MonoGS、Gaussian-LIC/LIC2、GS-LIVO |
| 84–95 | 如何从一组照片预测相机和几何，再接入激光与高斯建图？ | DUSt3R、MASt3R、MASt3R-SLAM、VGGT、π³、VGGT-Ω、DA3、MapAnything、Pi3X |
| 96–114 | 如何复算实验、核对原文、检查推导？ | 符号与文献、数据入口、手推参考答案 |

已经熟悉 SLAM 和高斯可微渲染的读者，可以先读第 13 章。先推导 π³ 的排列等变性和共享尺度（88–89 页），再对照 VGGT-Ω 的注意力计算与评测（90–91 页）。做完换序实验后，回到第 12 章，判断网络输出适合做地图初值、位姿先验还是度量观测。

## 在 CPU 上复算

在项目根目录使用 Python 3.10 或更新版本运行。

```sh
python -m pip install numpy Pillow
python output/pdf/redwood.py
python output/pdf/research_lab.py
python output/pdf/view_order.py --self-test
```

- [Redwood 实训](output/pdf/redwood.py) 读取同目录的 [Open3D 公开样例压缩包](https://github.com/isl-org/open3d_downloads/releases/download/20220301-data/SampleRedwoodRGBDImages.zip)，无需解压。第 11 章使用留出帧深度标注遮挡，结果限定于已知遮挡条件下的局部合成。
- [几何与梯度检查](output/pdf/research_lab.py) 复算单平面退化、真实深度配合设定不透明度的合成示例，以及三组有限差分。两个程序均可将压缩包路径作为第一个参数。
- [换序实验](output/pdf/view_order.py) 的自检使用合成位姿，覆盖 10 种顺序、45 对相机、整体相似变换和局部漂移。自检不下载权重。

## 第 13 章 GPU 实训

第 94 页使用 [DTU 数据入口](https://github.com/hbb1/2d-gaussian-splatting) 中的 scan105。固定光照，按文件名排序，取从 0 开始的第 0、4、8、12、16、20、24、28、32、36 张。依次复制到项目根目录的 `views`，文件名从 `00` 到 `09`，保留原扩展名。

分别按 [π³](https://github.com/yyfz/Pi3)、[VGGT](https://github.com/facebookresearch/vggt)、[VGGT-Ω](https://github.com/facebookresearch/vggt-omega) 的官方说明准备 CUDA 环境，让对应包可导入。在各自的环境中执行相应的一行。Ω 的基准实验按[官方复现说明](https://github.com/facebookresearch/vggt-omega/blob/main/reproduction.md)使用重训的 1B、416 版本，请先申请权重并将路径替换为实际位置。

```sh
python output/pdf/view_order.py --model pi3 --images views --output pi3.npz
python output/pdf/view_order.py --model vggt --images views --output vggt.npz
python output/pdf/view_order.py --model omega --images views --output omega.npz --checkpoint vggt_omega_1b_416_reproduce.pt
```

先恢复原图像顺序，再计算相对位姿、归一化平移。对除原序外的九轮分别统计 `rot95_deg` 和 `trans95` 的中位数、最大值，用 `baseline_ratio` 检查整体尺度漂移。换序稳定性和绝对精度需要分别评价。第 95 页再用训练图初始化 3DGS，比较 SfM 与预测点图，并单独评估束调整的收益。

本版已运行 CPU 样例和自检。GPU 模型推理与完整训练留作实训，论文表格中的数字来自原文。

## 论文伴读与排版

伴读前半册对读 Gaussian-SLAM、MonoGS、Gaussian-LIC、Gaussian-LIC2 和 Hybrid Mesh-Gaussian。第 9–17 页为 [Yugay 等，Gaussian-SLAM v2](https://arxiv.org/abs/2312.10070v2) 的非官方中文节译，压缩了部分段落、图表和附录，译文沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可。

[教材排版程序](src/build_pdf.py) 和 [伴读排版程序](src/build_reader.py) 使用 Windows 字体目录中的微软雅黑、Cambria、Arial 和 Consolas。字体文件未随仓库分发。

```sh
python -m pip install reportlab Pillow
python src/build_pdf.py
python src/build_reader.py
```

[存档版 PDF（79 页）](output/pdf/三维重建_从激光几何到混合训练.pdf) 供查阅旧页码。当前正文和实训以研习版为准。
