# YOLODrive

河北农业大学自动驾驶视觉感知实训项目。本仓库用于小组协作开发、实验记录和成果整理，包含三个相互独立的模块：

- 车辆检测追踪分析：YOLO + DeepSORT + 车辆计数/速度分析
- 交通标识识别与可视化：YOLOv5 + 中国交通标识数据集
- 车道线检测与分割：Swin Transformer + Mask R-CNN

## 仓库结构

```text
yolodrive/
├─ modules/
│  ├─ vehicle_tracking/       # 车辆检测追踪
│  ├─ traffic_sign/           # 交通标识识别
│  └─ lane_segmentation/      # 车道线检测与分割
├─ shared/                    # 公共视频、路径和可视化工具
├─ data/                      # 本地数据集，不提交到 Git
├─ weights/                   # 本地模型权重，不提交到 Git
├─ outputs/                   # 运行结果，不提交到 Git
├─ docs/                      # 报告、答辩和项目文档
├─ tests/                     # 自动化测试
└─ .github/                   # Issue 和 Pull Request 模板
```

## 开发原则

1. 三个模块分别创建 Python/Conda 环境，避免依赖冲突。
2. 数据集、模型权重、输出视频和课程原始资料不得直接提交到 Git。
3. 所有路径使用相对路径或配置文件，不在代码中写死个人电脑路径。
4. 每个模块必须提供数据准备、训练、评估和推理说明。
5. 功能代码通过 Pull Request 合并到 `develop`，稳定版本再合并到 `main`。

## 分支约定

```text
main                         # 稳定、可演示版本
develop                      # 日常集成分支
feature/vehicle-tracking     # 车辆模块
feature/traffic-sign         # 交通标识模块
feature/lane-segmentation    # 车道线模块
docs/report                  # 报告与答辩材料
```

## 快速开始

克隆仓库后，根据 [data/README.md](data/README.md) 和 [weights/README.md](weights/README.md) 放置本地资源，再进入对应模块查看运行说明。

```powershell
git clone <repository-url>
cd yolodrive
git switch develop
```

## 成果物

- 可运行源程序
- 训练与评估结果
- 图片/视频演示结果
- 实践报告
- 答辩 PPT

