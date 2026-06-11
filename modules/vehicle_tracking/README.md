# 车辆检测追踪分析

## 实现流程

```text
道路视频
  -> YOLOv5 逐帧检测车辆
  -> DeepSORT 分配并维护车辆 ID
  -> 虚拟计数线统计车流量
  -> 绘制车辆框、ID 和运动轨迹
  -> 输出结果视频和统计数据
```

YOLOv5 是需要训练的车辆检测模型；DeepSORT 主要负责跨帧匹配，一般直接使用已有 ReID 权重，不需要在本实训中重新训练。

## 环境文件

Conda 的 `environment.yml` 类似于 Python 项目的 Dockerfile：它描述环境名称、Python 版本、PyTorch/CUDA 和其他依赖。

- `environment.yml`：NVIDIA GPU 环境，推荐。
- `environment-cpu.yml`：无 NVIDIA GPU 时使用，只适合验证和低速推理。
- `requirements.txt`：仅记录 pip 依赖，不单独决定 PyTorch/CUDA 版本。

首次创建 GPU 环境：

```powershell
cd modules\vehicle_tracking
powershell -ExecutionPolicy Bypass -File scripts\create_env.ps1
conda activate yolodrive-vehicle
python scripts\verify_environment.py
```

CPU 环境：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\create_env.ps1 -Cpu
conda activate yolodrive-vehicle-cpu
python scripts\verify_environment.py
```

环境文件修改后可再次运行 `create_env.ps1`，脚本会执行更新并移除不再需要的依赖。

如果 Windows 报错无法加载 `fbgemm.dll`，执行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\repair_torch_windows.ps1
```

克隆仓库时需要同时取得固定版本的 YOLOv5 子模块：

```powershell
git clone --recurse-submodules <仓库地址>
```

已经克隆过仓库时执行：

```powershell
git submodule update --init --recursive
```

## 准备课程资源

数据集和权重不提交到 Git。每名组员从课程资源包执行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\prepare_course_assets.ps1 `
  -CourseVehicleRoot "课程资源包\05.车辆检测追踪分析"

python scripts\check_assets.py
```

脚本会整理：

- YOLO 图片和标签到 `data/vehicle/`
- 演示视频到 `data/vehicle/videos/`
- YOLO 检测权重到 `weights/vehicle/`
- DeepSORT ReID 权重到 `weights/vehicle/deepsort/`

## 训练和运行

训练过程：

```text
检查数据 -> 训练 YOLOv5 -> 在验证/测试集评估 -> 保存 best.pt
```

推理过程：

```text
加载 best.pt -> 读取视频 -> 逐帧检测 -> DeepSORT 跟踪
-> 计数/轨迹 -> 保存视频
```

标准配置位于：

- `configs/dataset.yaml`
- `configs/train.yaml`
- `configs/inference.yaml`

训练车辆检测器：

```powershell
python scripts\train.py
```

可临时覆盖部分参数：

```powershell
python scripts\train.py --epochs 50 --batch-size 4 --device 0
```

执行视频检测、追踪、轨迹绘制和双向越线计数：

```powershell
python scripts\track.py
```

默认生成：

- `outputs/vehicle/highway_trained_tracked.mp4`
- `outputs/vehicle/highway_trained_tracked.json`

课程数据已经带有 YOLO 格式标注，无需重新人工标注。只有扩充新场景、增加车型类别，或者现有框质量明显不足时，才需要使用 LabelImg、CVAT 等工具补充标注。

## 手动调参

先运行一轮确认数据、环境和 GPU：

```powershell
python scripts\train.py --epochs 1 --batch-size 4 --device 0
```

正式训练建议从 50 到 100 轮开始：

```powershell
python scripts\train.py --epochs 100 --batch-size 8 --device 0
```

- `epochs`：完整遍历训练集的次数。数据较少时可从 50、100 轮分别测试。
- `batch-size`：单次送入 GPU 的图片数。RTX 4060 可先用 8，显存不足时改为 4。
- `device`：`0` 表示第一张 NVIDIA GPU，`cpu` 表示仅使用 CPU。
- `image_size`：在 `configs/train.yaml` 中设置。尺寸越大越利于小目标，但训练更慢、更占显存。
- `weights`：在 `configs/train.yaml` 中设置。使用已有权重进行迁移学习比从零训练更适合当前小数据集。

每组实验的主要结果位于：

```text
outputs/vehicle/training/highway_yolov5m/
  weights/best.pt
  weights/last.pt
  results.csv
  results.png
  confusion_matrix.png
```

重点比较验证集的 `mAP@0.5`、`mAP@0.5:0.95`、Precision 和 Recall。当前推理配置默认加载训练生成的 `best.pt`。

## 推荐硬件

- NVIDIA GPU，显存 6GB 以上
- NVIDIA 驱动支持 CUDA 11.8
- 磁盘预留 10GB 以上

不要求单独安装 CUDA Toolkit。`pytorch-cuda=11.8` 会在 Conda 环境中安装运行时，电脑只需正确安装 NVIDIA 驱动。
