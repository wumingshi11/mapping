# 三维重建 · 从激光几何到混合训练

公开版　·　[A4 教材 PDF](../pdf/三维重建与混合建图.pdf#page=1)　·　[导读与五帧实例](guide.md)　·　[符号与文献](references.md)　·　[实训数据](references.md#p264)

每章独立成文。先读章首目录，做完手推题后点击「查看推导」，再从答案返回原题。数字页码对应本版 PDF，文献编号链接到书末来源。

随书命令从仓库根目录执行，单独给出工作目录的实验按文中说明运行。数学块可在 GitHub 或支持 LaTeX 的 Markdown 阅读器中查看。

## 正文

| 章节 | 小节 | PDF 页码 | 手推题 |
| --- | --- | --- | --- |
| [第 1 章　相机观测与误差](chapters/01-相机观测与误差.md) | 3 | [5–15](../pdf/三维重建与混合建图.pdf#page=5) | [5](chapters/01-相机观测与误差.md#answers) |
| [第 2 章　稠密重建与束调整](chapters/02-稠密重建与束调整.md) | 4 | [16–31](../pdf/三维重建与混合建图.pdf#page=16) | [7](chapters/02-稠密重建与束调整.md#answers) |
| [第 3 章　距离场融合](chapters/03-距离场融合.md) | 4 | [32–47](../pdf/三维重建与混合建图.pdf#page=32) | [7](chapters/03-距离场融合.md#answers) |
| [第 4 章　平面与配准](chapters/04-平面与配准.md) | 4 | [48–59](../pdf/三维重建与混合建图.pdf#page=48) | [6](chapters/04-平面与配准.md#answers) |
| [第 5 章　网格与拓扑](chapters/05-网格与拓扑.md) | 4 | [60–71](../pdf/三维重建与混合建图.pdf#page=60) | [7](chapters/05-网格与拓扑.md#answers) |
| [第 6 章　可微纹理](chapters/06-可微纹理.md) | 4 | [72–81](../pdf/三维重建与混合建图.pdf#page=72) | [6](chapters/06-可微纹理.md#answers) |
| [第 7 章　辐射场与有符号距离](chapters/07-辐射场与有符号距离.md) | 4 | [82–94](../pdf/三维重建与混合建图.pdf#page=82) | [7](chapters/07-辐射场与有符号距离.md#answers) |
| [第 8 章　三维高斯泼溅](chapters/08-三维高斯泼溅.md) | 11 | [95–131](../pdf/三维重建与混合建图.pdf#page=95) | [11](chapters/08-三维高斯泼溅.md#answers) |
| [第 9 章　表面高斯](chapters/09-表面高斯.md) | 6 | [132–153](../pdf/三维重建与混合建图.pdf#page=132) | [11](chapters/09-表面高斯.md#answers) |
| [第 10 章　共享几何](chapters/10-共享几何.md) | 4 | [154–167](../pdf/三维重建与混合建图.pdf#page=154) | [7](chapters/10-共享几何.md#answers) |
| [第 11 章　网格与高斯联合训练](chapters/11-网格与高斯联合训练.md) | 8 | [168–199](../pdf/三维重建与混合建图.pdf#page=168) | [11](chapters/11-网格与高斯联合训练.md#answers) |
| [第 12 章　多传感器融合建图](chapters/12-多传感器融合建图.md) | 6 | [200–225](../pdf/三维重建与混合建图.pdf#page=200) | [12](chapters/12-多传感器融合建图.md#answers) |
| [第 13 章　前馈几何与 SLAM](chapters/13-前馈几何与-SLAM.md) | 6 | [226–255](../pdf/三维重建与混合建图.pdf#page=226) | [14](chapters/13-前馈几何与-SLAM.md#answers) |

## 论文精讲与实训

| 精讲 | 对应正文 | PDF 页码 |
| --- | --- | --- |
| [第 1 讲　COLMAP 与 MVSNet　相机多了，深度就准吗](papers/01-mvs.md) | [2.3　多视图匹配代价、深度采样与 MVSNet](chapters/02-稠密重建与束调整.md#p26) | [266–274](../pdf/三维重建与混合建图.pdf#page=266) |
| [第 2 讲　KinectFusion 与 BundleFusion　一次回环要改多少体素](papers/02-fusion.md) | [3.4　实训　用留出帧评估深度误差与覆盖率](chapters/03-距离场融合.md#p44) | [275–280](../pdf/三维重建与混合建图.pdf#page=275) |
| [第 3 讲　Screened Poisson　门洞为什么被封上了](papers/03-poisson.md) | [5.2　Poisson 表面重建与等值面求导](chapters/05-网格与拓扑.md#p64) | [281–287](../pdf/三维重建与混合建图.pdf#page=281) |
| [第 4 讲　NeRF 与 NeuS　从像素亮度追到零水平集](papers/04-nerf-neus.md) | [7.2　从密度到 SDF　终止概率与表面定位偏差](chapters/07-辐射场与有符号距离.md#p88) | [288–295](../pdf/三维重建与混合建图.pdf#page=288) |
| [第 5 讲　3DGS　增密时先求和还是先取模](papers/05-3dgs.md) | [8.4　透射率、颜色合成与图块光栅化](chapters/08-三维高斯泼溅.md#p106) | [296–303](../pdf/三维重建与混合建图.pdf#page=296) |
| [第 6 讲　2DGS　沿扫描线区分倾斜盘的四种深度](papers/06-2dgs.md) | [9.1　2DGS 的射线求交与盘面坐标](chapters/09-表面高斯.md#p133) | [304–311](../pdf/三维重建与混合建图.pdf#page=304) |
| [第 7 讲　PGSR　从平面参数到跨视图光度监督](papers/07-pgsr.md) | [9.5　高斯峰值、盘面交点与 PGSR 平面深度](chapters/09-表面高斯.md#p150) | [312–319](../pdf/三维重建与混合建图.pdf#page=312) |
| [第 8 讲　SuGaR、OMeGa 与 GS-SDF　表面如何约束高斯](papers/08-surface-gs.md) | [10.1　网格绑定与隐式场约束的梯度路径](chapters/10-共享几何.md#p155) | [320–328](../pdf/三维重建与混合建图.pdf#page=320) |
| [第 9 讲　Hybrid Mesh-Gaussian　谁应该解释扶手后的颜色](papers/09-mesh-gaussian.md) | [11.2　深度裁切、颜色合成与联合梯度](chapters/11-网格与高斯联合训练.md#p171) | [329–339](../pdf/三维重建与混合建图.pdf#page=329) |
| [第 10 讲　GStex　纹理可微，为什么还要截断梯度](papers/10-gstex.md) | [11.1　网格纹理与前景高斯的表示分工](chapters/11-网格与高斯联合训练.md#p169) | [340–348](../pdf/三维重建与混合建图.pdf#page=340) |
| [第 11 讲　MonoGS 与 Gaussian-SLAM　相机究竟被什么拉住](papers/11-gaussian-slam.md) | [12.3　渲染位姿观测、深度补全与配准不确定性](chapters/12-多传感器融合建图.md#p208) | [349–356](../pdf/三维重建与混合建图.pdf#page=349) |
| [第 12 讲　Gaussian-LIC 到 LIC2　地图怎样反馈给轨迹](papers/12-lic.md) | [12.2　Gaussian-LIC 与 LIC2 的连续轨迹和惯性约束](chapters/12-多传感器融合建图.md#p203) | [357–366](../pdf/三维重建与混合建图.pdf#page=357) |
| [第 13 讲　Lightning-LM　平面图集和自由高斯如何分工](papers/13-lightning-lm.md) | [12.5　回环校正与 Lightning-LM 离线建图](chapters/12-多传感器融合建图.md#p218) | [367–374](../pdf/三维重建与混合建图.pdf#page=367) |
| [第 14 讲　DUSt3R 到 MASt3R-SLAM　从点图恢复约束](papers/14-dust3r.md) | [13.1　DUSt3R 点图与 MASt3R-SLAM 配准](chapters/13-前馈几何与-SLAM.md#p227) | [375–382](../pdf/三维重建与混合建图.pdf#page=375) |
| [第 15 讲　VGGT　一次前向为什么有两种点云](papers/15-vggt.md) | [13.2　VGGT 与 π³ 的参考系、换序和尺度对齐](chapters/13-前馈几何与-SLAM.md#p231) | [383–390](../pdf/三维重建与混合建图.pdf#page=383) |
| [第 16 讲　π³ 与 Pi3X　不指定参考帧以后](papers/16-pi3.md) | [13.2　VGGT 与 π³ 的参考系、换序和尺度对齐](chapters/13-前馈几何与-SLAM.md#p233) | [391–398](../pdf/三维重建与混合建图.pdf#page=391) |
| [第 17 讲　VGGT-Ω　怎样核对模型、权重与评测协议](papers/17-vggt-omega.md) | [13.3　置信度校准、换序稳定性与注意力开销](chapters/13-前馈几何与-SLAM.md#p239) | [399–407](../pdf/三维重建与混合建图.pdf#page=399) |
| [第 18 讲　DA3、MapAnything 与 Pi3X　把尺子交给网络](papers/18-metric-depth.md) | [13.4　位姿与深度评测、模型消融与米制输入](chapters/13-前馈几何与-SLAM.md#p245) | [408–416](../pdf/三维重建与混合建图.pdf#page=408) |
| [第 19 讲　综合实训　点图更准，混合建图就更好吗](papers/19-capstone.md) | [13.6　实训　输入换序与 3DGS 初始化对照](chapters/13-前馈几何与-SLAM.md#p254) | [417–428](../pdf/三维重建与混合建图.pdf#page=417) |

## 论文对读与中文译文

| 阅读材料 | 内容 | PDF 页码 |
| --- | --- | --- |
| [稠密重建与网格](reading/01.md) | COLMAP · MVSNet · KinectFusion · Poisson | 430–432 |
| [辐射场、曲面与贴图](reading/02.md) | NeRF · NeuS · 3DGS · 2DGS · PGSR · GStex | 433–436 |
| [Mesh + GS 专题](reading/03.md) | SuGaR · OMeGa · Hybrid Mesh-Gaussian | 437–438 |
| [激光与视觉融合](reading/04.md) | GS-SDF · R3LIVE · FAST-LIVO2 | 439–440 |
| [前馈几何](reading/05.md) | DUSt3R · MASt3R-SLAM · π³ · VGGT-Ω | 441–443 |
| [五篇对读　跟踪与建图](reading/06.md) | Gaussian-SLAM · MonoGS · Gaussian-LIC / LIC2 | 444–448 |
| [五篇对读　混合渲染](reading/07.md) | 联合优化、透射率掩码与消融 | 449–450 |
| [A　Gaussian-SLAM](reading/08.md) | 子图、跟踪、建图和实验　·　正文与附录节译 | 451–459 |
| [方法中译　几何与高斯](reading/09.md) | NeuS §3.2、3DGS §5.2、2DGS §4.1–4.2 节选 | 460–462 |
| [方法中译　纹理与点图](reading/10.md) | GStex §3.2、π³ §3.1–3.2 节选 | 463–464 |
