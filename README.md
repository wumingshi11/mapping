# mapping

《三维重建 · 从激光几何到混合训练》是面向有 SLAM 经验读者的中文研习教材。全书 79 页，分 12 章，配有 45 道手推题、参考解答和公开数据集实训。

## 阅读

[打开彩色 PDF](output/pdf/三维重建_从激光几何到混合训练.pdf) · [查看教材正文](src/course.txt)

| 页码 | 内容 |
| --- | --- |
| 3–18 | 相机、双目、SGM、SfM、MVS、TSDF 与 KinectFusion |
| 19–30 | 平面、Mesh、Poisson 提面、UV 与可微纹理 |
| 31–46 | NeRF、NeuS、3DGS、2DGS |
| 47–59 | GS-SDF、网格绑定、平面贴图与联合训练 |
| 60–66 | Gaussian-LIC2、回环、Lightning-LM 与结课项目 |
| 67–79 | 符号、文献、数据入口与手推参考答案 |

## 复算 Redwood 样例

在项目根目录运行以下命令，需要 Python 3.10 或更高版本。

```sh
python -m pip install numpy Pillow
python output/pdf/redwood.py
```

[实验程序](output/pdf/redwood.py) 会直接读取同目录的 [Open3D 公开样例压缩包](https://github.com/isl-org/open3d_downloads/releases/download/20220301-data/SampleRedwoodRGBDImages.zip)，无需解压或使用 GPU。数据说明见 [Open3D RGB-D integration](https://www.open3d.org/docs/latest/tutorial/pipelines/rgbd_integration.html)。

程序覆盖第 1、4、5、6、11 章中的部分实验。第 11 章用留出帧深度判断遮挡，只评估给定遮挡条件下的局部合成。论文原表、课程目标和本书实测值分开标注。完整的 GPU 训练需另按各章说明配置环境和数据。

## 重新生成教材

[排版程序](src/build_pdf.py) 使用 Windows 字体目录中的微软雅黑、Cambria、Arial 和 Consolas。字体文件未随仓库分发。以下命令会更新 output/pdf 下的 PDF。

```sh
python -m pip install reportlab Pillow
python src/build_pdf.py
```
