<a id="top"></a>

# 符号、参考文献与公开数据

[← 第 19 讲](papers/19-capstone.md)　·　[教材目录](README.md)　·　[稠密重建与网格 →](reading/01.md)

[符号和文献](#p256)　·　[公开数据](#p264)

- [常用符号、单位与误差换算](#p256)
- [基础表示与表面提取](#p257)
- [多传感器系统、混合训练与实现](#p258)
- [传统稠密重建与神经渲染](#p259)
- [从体融合到抗混叠高斯](#p260)
- [连续时间、直接法与高斯 SLAM](#p261)
- [前馈几何与相机估计](#p262)
- [从公式走到实现，哪些位置需要对读](#p263)
- [公开数据与复算指南](#p264)

[配套实验程序与 Redwood 样例](../pdf)

<a id="p256"></a>

## 常用符号、单位与误差换算

将此页和实验日志放在一起。变量下标中的 c、w、b、l 分别表示相机、世界、IMU 与激光雷达。

| 符号 | 含义 | 约定 |
| --- | --- | --- |
| T_ab | 把 b 系点送入 a 系的刚体变换 | 列向量左乘 |
| K、f | 相机内参与焦距 | 去畸变图，像素单位 |
| z、ρ | 光轴坐标、单位射线上的长度 | 米，沿正方向 |
| μ、Σ | 高斯中心及空间协方差 | 米、平方米 |
| aᵢ、Tᵢ、wᵢ | 有效不透明度、透射率、合成贡献 | 无量纲，wᵢ = Tᵢ aᵢ |
| T(u,v) | 纹理采样函数 | 与透射率按上下文区分 |
| f(x)、τ | 有符号距离、截断半宽 | 米，归一化后需还原 |
| F、W | TSDF 融合值及累计权重 | 未知位置 W = 0 |
| CD、NC | 双向距离、法向一致性 | 按论文约定核对方向与单位 |

<a id="quantities"></a>

### 同一个数字，在哪一步改变了含义？

| 对象 | 计算或存储约定 | 什么时候会用错 |
| --- | --- | --- |
| 主点与图像中心 | 主点 $(c_x,c_y)$ 由标定给出。整数像素中心约定下，图像中心为 $((W-1)/2,(H-1)/2)$ | 对偏心标定图做裁剪后，把新图中心直接当成主点 |
| 光轴深度 z 与量程 ρ | 对同一光心、同一像素，$\rho=z\lVert K^{-1}p\rVert$，p 为末分量为 1 的齐次像素 | 激光原点不同，须先做外参变换。渲染得到的多层均值还可能落在空处 |
| SDF、TSDF 与占据值 | 欧氏 SDF 的绝对值表示到表面的距离。投影 TSDF 还含视角、截断与归一化。占据值需另定阈值 | 把饱和的 TSDF 当作可通行净空，或把未知体素当成表面 |
| 协方差与信息矩阵 | 测量协方差描述噪声，空间高斯协方差描述形状，局部信息矩阵描述目标对状态的约束 | 点云沿法向很薄，不能据此推断相机沿墙平移很准 |
| 透射率与合成权重 | $T_i$ 是抵达第 i 层之前剩余的比例，$w_i=T_i a_i$ 是这一层分到的比例 | 将基础不透明度直接当作每层权重，或给被挡住的纹理完整梯度 |
| 相机位姿与点图尺度 | 预测点和相机平移须在同一尺度。仅凭像素重投影，二者可一起乘任意正数 | 经过逐帧尺度对齐的低误差不能证明整条路线有正确的米制尺度 |

先看变量所处的等式，再根据下标认符号。例如第 6 章的 $w_i$ 是齐次裁剪坐标的末分量，第 8 章的 $w_i$ 是合成权重。两者不能替换。

### PSNR 差异有多大？

```text
PSNR = 10 log₁₀ (MAX² / MSE)        MSE₂ / MSE₁ = 10^(−ΔPSNR / 10)
```

相同动态范围与相同像素集合下，增加 3.01 dB 约等于 MSE 减半。每帧计算 PSNR 再平均，与汇总全体像素 MSE 再取对数不相等。论文若只报告平均 dB，换算得到的是相应误差比的几何平均。

### 外观与几何分别检查

SSIM 对局部亮度、对比度和结构敏感。LPIPS 比较深度网络特征 [〔19〕](#ref-19)，通常越小越好。记录输入范围、主干网络、裁剪和缩放。深度误差报告有效像素占比，网格 CD 写明是否平方、是否双向平均以及长度单位。

> **符号冲突**
>
> 式中的 Σ 作求和号时带求和索引，作协方差时为矩阵。训练中用真实度量坐标，若归一化场景，要同步变换尺度、深度、距离截断与法向限幅。

<a id="p257"></a>

## 基础表示与表面提取

点击每条文献跳转至原文。年份按所列版本或会议标注。建议带着正文里的问题阅读。

<a id="ref-1"></a>

**〔1〕** [Kerbl 等 · 3D Gaussian Splatting for Real-Time Radiance Field Rendering · 2023](https://arxiv.org/abs/2308.04079)

> 看各向异性协方差、基于图块的渲染与自适应密度控制。对照第 8 章的三层合成。

<a id="ref-2"></a>

**〔2〕** [Huang 等 · 2D Gaussian Splatting for Geometrically Accurate Radiance Fields · 2024](https://arxiv.org/abs/2403.17888)

> 重点读逐像素求交、深度畸变、法向一致性与表 3 的 DTU 评测。

<a id="ref-3"></a>

**〔3〕** [Guédon、Lepetit · SuGaR：表面对齐、网格提取与绑定精修 · CVPR 2024](https://arxiv.org/abs/2311.12775)

<a id="ref-4"></a>

**〔4〕** [Lin 等 · ImMesh：激光定位与增量三角网格重建 · 2023 预印本](https://arxiv.org/abs/2301.05206)

<a id="ref-5"></a>

**〔5〕** [Laine 等 · Modular Primitives for High-Performance Differentiable Rendering · 2020](https://arxiv.org/abs/2011.03277)

<a id="ref-6"></a>

**〔6〕** [Curless、Levoy · A Volumetric Method for Building Complex Models from Range Images · 1996](https://graphics.stanford.edu/papers/volrange/)

<a id="ref-7"></a>

**〔7〕** [Oleynikova 等 · Voxblox：从 TSDF 增量构造用于规划的 ESDF · 2017](https://arxiv.org/abs/1611.03631)

<a id="ref-8"></a>

**〔8〕** [Wang 等 · NeuS：用体渲染学习连续隐式表面 · NeurIPS 2021](https://arxiv.org/abs/2106.10689)

<a id="ref-9"></a>

**〔9〕** [Jiang 等 · LI-GS：融合 LiDAR 的大范围高精度高斯重建 · 2024](https://arxiv.org/abs/2409.12899)

### 两条精读路线

重建优先：先看 [〔4〕](#ref-4)[〔6〕](#ref-6) 的表面建模，再对照 [〔2〕](#ref-2)[〔3〕](#ref-3) 的提面误差。优化优先：从 [〔1〕](#ref-1)[〔5〕](#ref-5) 的颜色与可见性出发，接 [〔8〕](#ref-8)[〔10〕](#ref-10) 的几何约束。两个方向最后都回到第 11 章的梯度推导。

<a id="p258"></a>

## 多传感器系统、混合训练与实现

[〔10〕](#ref-10) 至 [〔15〕](#ref-15) 为论文，[〔16〕](#ref-16) 至 [〔18〕](#ref-18) 为工程和数据入口。仓库内容随版本变化，复现时保存提交号。

<a id="ref-10"></a>

**〔10〕** [Liu 等 · GS-SDF：LiDAR、神经距离场与高斯盘 · IROS 2025](https://arxiv.org/abs/2503.10170)

> 重点看公式 6、7 以及表 I、II。将 Replica 模拟外推与真实序列的插值比较分开。

<a id="ref-11"></a>

**〔11〕** [Cao 等 · OMeGa：显式网格与高斯联合优化 · WACV 2026，书中表格据预印本](https://arxiv.org/abs/2509.24308)

<a id="ref-12"></a>

**〔12〕** [Lang 等 · Gaussian-LIC：连续时间里程计与在线高斯地图 · ICRA 2025](https://arxiv.org/abs/2404.06926)

<a id="ref-13"></a>

**〔13〕** [Lang 等 · Gaussian-LIC2：LiDAR–Inertial–Camera Gaussian Splatting SLAM · v2](https://arxiv.org/abs/2507.04004v2)

<a id="ref-14"></a>

**〔14〕** [B. Huang 等 · Hybrid Mesh-Gaussian Representation for Efficient Indoor Scene Reconstruction](https://arxiv.org/abs/2506.06988v1)

> IJCAI 2025。表 1 是主要对比，表 2 使用理想几何，表 3、4 分别检查网格处理和辅助项。

<a id="ref-15"></a>

**〔15〕** [Campos 等 · ORB-SLAM3: An Accurate Open-Source Library for Visual, Visual-Inertial and Multi-Map SLAM](https://arxiv.org/abs/2007.11898)

<a id="ref-16"></a>

**〔16〕** [高翔 · Lightning-LM，中文说明、离线结果与配置](https://github.com/gaoxiang12/lightning-lm/blob/master/README_CN.md)

<a id="ref-16a"></a>

**〔16a〕** [PlanarAtlas 接口 · 纹理、透明度与可见性更新](https://github.com/gaoxiang12/lightning-lm/blob/master/src/core/gs3d/planar_atlas.h)

<a id="ref-17"></a>

**〔17〕** [HKU MARS · FAST-LIVO2 代码与数据入口](https://github.com/hku-mars/FAST-LIVO2)

<a id="ref-18"></a>

**〔18〕** [Open3D · RGB-D integration，TSDF 融合与网格提取](https://www.open3d.org/docs/latest/tutorial/pipelines/rgbd_integration.html)

<a id="ref-19"></a>

**〔19〕** [Zhang 等 · The Unreasonable Effectiveness of Deep Features as a Perceptual Metric · 2018](https://arxiv.org/abs/1801.03924)

<a id="p259"></a>

## 传统稠密重建与神经渲染

早期的几何估计和后续神经渲染使用了很多共同假设。按下面的顺序核对原文、数据与软件。

<a id="ref-24"></a>

**〔24〕** [Hirschmüller · Stereo Processing by Semiglobal Matching and Mutual Information · 2008](https://www.cvlibs.net/projects/autonomous_vision_survey/literature/Hirschmueller2008PAMI.pdf)

<a id="ref-25"></a>

**〔25〕** [Middlebury 2014 · 完整双目图像、视差真值及 calib.txt 的约定](https://vision.middlebury.edu/stereo/data/scenes2014/)

<a id="ref-25a"></a>

**〔25a〕** [OpenCV · StereoSGBM 参数及实现与原始 SGM 的差别](https://docs.opencv.org/4.x/d2/d85/classcv_1_1StereoSGBM.html)

<a id="ref-26"></a>

**〔26〕** [COLMAP · South Building 数据下载](https://colmap.github.io/datasets.html)

<a id="ref-26a"></a>

**〔26a〕** [COLMAP · 稀疏重建、去畸变、稠密重建与融合命令](https://colmap.github.io/cli.html)

<a id="ref-27"></a>

**〔27〕** [Schönberger 等 · Pixelwise View Selection for Unstructured Multi-View Stereo · 2016](https://demuc.de/papers/schoenberger2016mvs.pdf)

<a id="ref-28"></a>

**〔28〕** [Yao 等 · MVSNet：多视图深度估计与代价体 · ECCV 2018](https://arxiv.org/abs/1804.02505)

<a id="ref-29"></a>

**〔29〕** [COLMAP · SfM、MVS、表面提取与相机模型](https://colmap.github.io/tutorial.html)

<a id="ref-30"></a>

**〔30〕** [Newcombe 等 · KinectFusion：实时稠密表面建图与跟踪 · ISMAR 2011](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ismar2011.pdf)

<a id="ref-31"></a>

**〔31〕** [Kazhdan 等 · PoissonRecon 与 Screened Poisson，实现及 2006、2013 原文入口](https://www.cs.jhu.edu/~misha/Code/PoissonRecon/Version18.74/)

<a id="ref-32"></a>

**〔32〕** [Mildenhall 等 · NeRF：用神经辐射场进行视图合成 · ECCV 2020](https://arxiv.org/abs/2003.08934)

<a id="ref-32a"></a>

**〔32a〕** [NeRF 原版实现 · LLFF Fern 示例与论文配置的区别](https://github.com/bmild/nerf)

<a id="ref-33"></a>

**〔33〕** [Müller 等 · Instant Neural Graphics Primitives with a Multiresolution Hash Encoding · 2022](https://arxiv.org/abs/2201.05989)

> 第 2 章用 [〔25〕](#ref-25)[〔26〕](#ref-26)，第 7 章用 [〔32a〕](#ref-32a)。数据集附带的协议、拍摄范围与授权各不相同，按发布方条款使用。

<a id="p260"></a>

## 从体融合到抗混叠高斯

优先读与本章实训直接相关的方法。引用的表号按链接版本，会议版和预印本可能采用不同编号。

<a id="ref-34"></a>

**〔34〕** [Whelan 等 · ElasticFusion: Dense SLAM Without A Pose Graph · RSS 2015](https://www.roboticsproceedings.org/rss11/p01.html)

<a id="ref-35"></a>

**〔35〕** [Dai 等 · BundleFusion：全局一致的在线表面重积分 · 2017](https://graphics.stanford.edu/projects/bundlefusion/)

<a id="ref-36"></a>

**〔36〕** [Munkberg 等 · Extracting Triangular 3D Models, Materials, and Lighting From Images · CVPR 2022](https://arxiv.org/abs/2111.12503v1)

<a id="ref-37"></a>

**〔37〕** [Li 等 · Neuralangelo: High-Fidelity Neural Surface Reconstruction · CVPR 2023](https://arxiv.org/abs/2306.03092v1)

> 对照 [〔8〕](#ref-8)。先算差分的空间响应，再读掩码消融。统一数据掩码后，才能比较深度或距离误差。

<a id="ref-38"></a>

**〔38〕** [Yu 等 · Mip-Splatting: Alias-free 3D Gaussian Splatting · CVPR 2024](https://arxiv.org/abs/2311.16493v1)

<a id="ref-39"></a>

**〔39〕** [Wu 等 · 3DGUT: Enabling Distorted Cameras and Secondary Rays in Gaussian Splatting · CVPR 2025](https://arxiv.org/abs/2412.12507v1)

<a id="ref-40"></a>

**〔40〕** [Lu 等 · Scaffold-GS: Structured 3D Gaussians for View-Adaptive Rendering · CVPR 2024](https://arxiv.org/abs/2312.00109v1)

<a id="ref-41"></a>

**〔41〕** [Zhang 等 · RaDe-GS: Rasterizing Depth in Gaussian Splatting · 2024 稿](https://arxiv.org/abs/2406.01467v1)

<a id="ref-42"></a>

**〔42〕** [Yu 等 · Gaussian Opacity Fields · SIGGRAPH Asia 2024，书中按第一版公式讨论](https://arxiv.org/abs/2404.10772v1)

<a id="ref-43"></a>

**〔43〕** [Chen 等 · PGSR: Planar-based Gaussian Splatting for Efficient and High-Fidelity Surface Reconstruction](https://arxiv.org/abs/2406.06521v1)

<a id="ref-44"></a>

**〔44〕** [Rong 等 · GStex: Per-Primitive Texturing of 2D Gaussian Splatting · WACV 2025](https://arxiv.org/abs/2409.12954v1)

### 研读顺序

沿 [〔1〕](#ref-1) → [〔38〕](#ref-38) → [〔39〕](#ref-39) 解决投影与尺度。沿 [〔2〕](#ref-2) → [〔43〕](#ref-43) → [〔42〕](#ref-42) 检查深度和表面。最后把 [〔3〕](#ref-3)[〔44〕](#ref-44) 与 [〔14〕](#ref-14) 摆在一起，画出每个像素到几何和颜色的两条计算路径。

<a id="p261"></a>

## 连续时间、直接法与高斯 SLAM

第 12 章侧重系统实现。把输入、输出、优化变量、参与定位的地图类型写在同一张表里。

<a id="ref-45"></a>

**〔45〕** [Xu 等 · FAST-LIO2: Fast Direct LiDAR-Inertial Odometry](https://arxiv.org/abs/2107.06829)

<a id="ref-46"></a>

**〔46〕** [Lin、Zhang · R3LIVE：激光惯性视觉紧耦合估计与彩色建图](https://arxiv.org/abs/2109.07982)

<a id="ref-55"></a>

**〔55〕** [Zheng 等 · FAST-LIVO2: Fast, Direct LiDAR-Inertial-Visual Odometry](https://arxiv.org/abs/2408.14035v1)

> 先读顺序更新与统一体素地图，再核对表 III。公开数据和实现另见 [〔17〕](#ref-17)。

<a id="ref-56"></a>

**〔56〕** [Keetha 等 · SplaTAM: Splat, Track &amp; Map 3D Gaussians for Dense RGB-D SLAM · CVPR 2024](https://arxiv.org/abs/2312.02126v1)

<a id="ref-57"></a>

**〔57〕** [Matsuki 等 · Gaussian Splatting SLAM（MonoGS）· CVPR 2024](https://arxiv.org/abs/2312.06741)

<a id="ref-58"></a>

**〔58〕** [Yugay 等 · Gaussian-SLAM: Photo-realistic Dense SLAM with Gaussian Splatting](https://arxiv.org/abs/2312.10070v2)

> 同名相近的两篇工作采用不同的地图维护策略。配套伴读册 A1–A9 提供 [〔58〕](#ref-58) 的中文节译，另有 [〔57〕](#ref-57) 的对照分析。

<a id="ref-59"></a>

**〔59〕** [GS-LIVO: Real-Time LiDAR, Inertial, and Visual Multi-sensor Fused Odometry with Gaussian Mapping](https://arxiv.org/abs/2501.08672v1)

<a id="ref-13b"></a>

**〔13b〕** [Lang 等 · Gaussian-LIC2 · 2026 年 8 月修订稿 v3](https://arxiv.org/abs/2507.04004v3)

<a id="ref-13c"></a>

**〔13c〕** [Gaussian-LIC 与 Gaussian-LIC2　项目代码及数据说明](https://github.com/APRIL-ZJU/Gaussian-LIC)

### 四次读完一套系统

第一遍固定轨迹，只看地图初始化。第二遍固定地图，只跟踪一小段。第三遍看估计误差怎样回到地图，区分配准所得位姿与每个像素的独立约束。最后读退化、速度与失败案例。遇到表中失败符号，单独统计，不能从平均误差中悄悄删除。

> **版本索引**
>
> [〔13〕](#ref-13) 保留 v2 的精修计时对照。[〔13b〕](#ref-13b) 用于相机因子、盲区补偿和深度监督消融。用到两版的数字时，在图题内保留版本和表号。

<a id="p262"></a>

## 前馈几何与相机估计

第 13 章。读完每篇给同一对照片画一次坐标系，把输入顺序和尺度的处理方式写清楚。

<a id="ref-47"></a>

**〔47〕** [Wang 等 · DUSt3R: Geometric 3D Vision Made Easy · CVPR 2024](https://arxiv.org/abs/2312.14132v1)

<a id="ref-48"></a>

**〔48〕** [Leroy 等 · Grounding Image Matching in 3D with MASt3R · ECCV 2024](https://arxiv.org/abs/2406.09756)

<a id="ref-49"></a>

**〔49〕** [Murai 等 · MASt3R-SLAM: Real-Time Dense SLAM with 3D Reconstruction Priors · CVPR 2025](https://arxiv.org/abs/2412.12392v1)

<a id="ref-49a"></a>

**〔49a〕** [Teed 与 Deng · DROID-SLAM · NeurIPS 2021](https://proceedings.neurips.cc/paper_files/paper/2021/file/89fcd07f20b6785b92134bd6c1d0fa42-Paper.pdf)

> [第 14.3 节](chapters/14-SLAM.md#s14.3)对照式 (4) 的修正对应和稠密束调整，检查逆深度块可逐点消元的条件。

<a id="ref-50"></a>

**〔50〕** [Wang 等 · VGGT: Visual Geometry Grounded Transformer · CVPR 2025](https://arxiv.org/abs/2503.11651v1)

<a id="ref-50a"></a>

**〔50a〕** [VGGT 官方实现、推理与 COLMAP 接口](https://github.com/facebookresearch/vggt)

<a id="ref-51"></a>

**〔51〕** [π³: Permutation-Equivariant Visual Geometry Learning · ICLR 2026，v3](https://arxiv.org/abs/2507.13347v3)

<a id="ref-51a"></a>

**〔51a〕** [π³ 与 Pi3X　官方实现，Pi3X 的条件输入见 example_mm.py](https://github.com/yyfz/Pi3)

<a id="ref-52"></a>

**〔52〕** [Wang 等 · VGGT-Ω · CVPR 2026，表 1、2 采用 2026 年 10 月更新的 v2](https://arxiv.org/abs/2605.15195v2)

<a id="ref-52a"></a>

**〔52a〕** [官方重训与评测说明　基准权重使用 1B、416 像素预算版本](https://github.com/facebookresearch/vggt-omega/blob/main/reproduction.md)

<a id="ref-53"></a>

**〔53〕** [Depth Anything 3: Recovering the Visual Space from Any Views · 表 6](https://arxiv.org/abs/2511.10647v1)

<a id="ref-54"></a>

**〔54〕** [MapAnything: Universal Feed-Forward Metric 3D Reconstruction · 表 4](https://arxiv.org/abs/2509.13414v1)

> **复现注意**
>
> VGGT-Ω 作者复查后提示，原权重存在训练数据与评测集潜在重叠的风险，影响未确定。复现实验请使用重新核查数据后训练的权重。512 版用于一般场景展示，416 版用于基准比较。按 [〔52a〕](#ref-52a) 分开记录。

<a id="p263"></a>

## 从公式走到实现，哪些位置需要对读

[〔60〕](#ref-60) 与 [〔62〕](#ref-62) 是工程资料。其余条目为论文。建议把复现实验所用仓库的提交号记在实验日志里。

<a id="ref-60"></a>

**〔60〕** [Ceres Solver · Solving Non-linear Least Squares · Schur Complement Solver](https://ceres-solver.org/nnls_solving.html)

> 第 2 章。对照矩阵块与消元顺序，解释点间先验或共享变量为何改变稀疏结构。

<a id="ref-61"></a>

**〔61〕** [Ye 等 · AbsGS: Recovering Fine Details for 3D Gaussian Splatting · 2024](https://arxiv.org/abs/2404.10484v1)

> 第 8 章。对比表 1 中作者复跑的 3D-GS\*、表 2 的两个阈值。区分梯度更新与增密统计。

<a id="ref-62"></a>

**〔62〕** [2DGS · diff-surfel-rasterization · cuda_rasterizer/forward.cu](https://github.com/hbb1/diff-surfel-rasterization/blob/main/cuda_rasterizer/forward.cu)

> 第 9 章。对照 [〔2〕](#ref-2) 式 (13)、附录式 (17) 与辅助输出分支。依次查找 depth、m、M1、M2、distortion。主分支会更新，复现时请锁定版本。

<a id="ref-63"></a>

**〔63〕** [Engel、Koltun、Cremers · Direct Sparse Odometry](https://arxiv.org/abs/1607.02565)

> 第 12 章。先在响应已校正时手推亮度残差，再读原文中曝光时间、响应函数和渐晕的处理。

<a id="ref-64"></a>

**〔64〕** [Dao 等 · FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](https://arxiv.org/abs/2205.14135)

> 第 13 章。用两块分数推导局部最大值、指数和、加权向量如何合并。注意归一化分子和分母须同时换基。

<a id="ref-65"></a>

**〔65〕** [Dao · FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning](https://arxiv.org/abs/2307.08691)

> 第 13 章。分清分块算法、并行工作分配和修改注意力连接关系三种途径。VGGT-Ω 的资源测量条件见 [〔52〕](#ref-52)。

<a id="history-references"></a>

### 发展脉络补充文献

以下按正文讨论顺序编号。论文年份采用所列会议、期刊或预印本的年份。同一论文若先后有两个年份，章中会标明所用版本。

<a id="ref-66"></a>

**〔66〕** [Schönberger、Frahm · Structure-from-Motion Revisited · CVPR 2016](https://openaccess.thecvf.com/content_cvpr_2016/papers/Schonberger_Structure-From-Motion_Revisited_CVPR_2016_paper.pdf)

> 配合 [〔27〕](#ref-27) 区分相机注册和已知相机后的深度估计。看一幅未注册照片时，先查哪一步没有产生后端需要的观测。

<a id="ref-67"></a>

**〔67〕** [Sun 等 · LoFTR · CVPR 2021](https://openaccess.thecvf.com/content/CVPR2021/papers/Sun_LoFTR_Detector-Free_Local_Feature_Matching_With_Transformers_CVPR_2021_paper.pdf)

> 对照 [〔28〕](#ref-28)、[〔47〕](#ref-47)。写出匹配坐标、深度和点图三个输出各自还缺什么，才能恢复同一空间点。

<a id="ref-68"></a>

**〔68〕** [Davison 等 · MonoSLAM · TPAMI 2007](https://pubmed.ncbi.nlm.nih.gov/17431302/)

<a id="ref-69"></a>

**〔69〕** [Klein、Murray · Parallel Tracking and Mapping for Small AR Workspaces · ISMAR 2007](https://www.robots.ox.ac.uk/~lav/Papers/klein_murray_ismar2007/)

> 两篇同年工作一起读。前者沿状态协方差追踪路标之间的联系，后者看关键帧保留了哪些能重新线性化的观测。

<a id="ref-70"></a>

**〔70〕** [Mur-Artal 等 · ORB-SLAM · 2015](https://arxiv.org/abs/1502.00956)

<a id="ref-71"></a>

**〔71〕** [Mur-Artal、Tardós · ORB-SLAM2 · 2017](https://arxiv.org/abs/1610.06475)

<a id="ref-72"></a>

**〔72〕** [Qin、Li、Shen · VINS-Mono · 2017 年预印本](https://arxiv.org/abs/1708.03852)

> 对照 [〔15〕](#ref-15) 的多地图系统。一边看哪些观测提供了尺度，另一边看回环与重定位用了哪些历史数据。

<a id="ref-73"></a>

**〔73〕** [Maggio、Lim、Carlone · VGGT-SLAM · 2025](https://arxiv.org/abs/2505.12549)

<a id="ref-74"></a>

**〔74〕** [VGGT-SLAM 2.0 · 2026 年预印本 v1](https://arxiv.org/html/2601.19887v1)

> [第 14.6 节](chapters/14-SLAM.md#submap-history)对照两篇工作的图节点与边，再复算第二篇表 I 的轨迹误差。区分同一张照片跨窗口的尺度差与真实相机运动。

> **配套数值**
>
> 仓库 src/results.json 保存本版的原始 CPU 计算结果。advanced_lab.py 的 checks 用人工构造的参数另做数值校验。GPU 论文实验与课程要求均已另行标注。

<a id="p264"></a>

## 公开数据与复算指南

点击条目可打开数据或实现。训练前按相应项目和数据集条款获取文件。随书提供 Redwood 五帧样例，其余数据按链接获取。

<a id="ref-20"></a>

**〔20〕** [Open3D · SampleRedwoodRGBDImages.zip · 第 1、3–6、11、13、14 章](https://github.com/isl-org/open3d_downloads/releases/download/20220301-data/SampleRedwoodRGBDImages.zip)

> 下载后保留原名，与配套 redwood.py 放在同一目录。使用 Python 3、NumPy 和 Pillow 即可复算实测表，另做第 3 章需安装 Open3D。

<a id="ref-21"></a>

**〔21〕** [2DGS · DTU+COLMAP、真值入口、几何评估脚本与逐场景分数 · 第 8、9、13 章](https://github.com/hbb1/2d-gaussian-splatting)

> 读取 README 的 DTU+COLMAP 和 Evaluation 部分。处理版图像与官方点云分别下载，第 9 章课程副本只改扫描列表。

<a id="ref-22"></a>

**〔22〕** [3DGS · 原始实现、环境、训练和测试 · 第 8 章](https://github.com/graphdeco-inria/gaussian-splatting)

<a id="ref-23"></a>

**〔23〕** [GS-SDF · 第 4 节数据准备，第 5 节运行，第 6 节独立渲染 · 第 10 章](https://github.com/hku-mars/GS-SDF)

> Replica 使用项目链接的处理版、裁剪网格和外推评测包。第 12 章用 [〔17〕](#ref-17) 第 1.4 节的 FAST-LIVO2-Dataset，构建、权重、评测见 [〔16〕](#ref-16)。

### 每次实验最少保存这些信息

| 类别 | 实验记录 |
| --- | --- |
| 数据 | 序列、文件清单、预处理和裁剪，训练与测试 ID |
| 设备 | 显卡、驱动、峰值显存、系统和编译器 |
| 软件 | 仓库提交号、子模块、配置、随机种子 |
| 结果 | 逐帧数据、计时边界、有效样本量、失败截图 |

> **怎样使用门槛**
>
> 本书实测值可直接复算。论文和仓库的数值用于理解相应协议。标有“课程目标”的分数是练习标准，硬件、版本或裁剪变化都可能改变结果。没有达到目标时，保留原始日志和最小反例。

---

[返回开头](#top)　·　[← 第 19 讲](papers/19-capstone.md)　·　[教材目录](README.md)　·　[稠密重建与网格 →](reading/01.md)
