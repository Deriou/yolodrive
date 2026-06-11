# 车辆模块脚本

- `create_env.ps1`：创建或更新 Conda 环境。
- `verify_environment.py`：检查关键依赖和 GPU。
- `repair_torch_windows.ps1`：修复 Windows 下 OpenMP DLL 冲突。
- `prepare_course_assets.ps1`：从课程资源包整理数据、视频和权重。
- `check_assets.py`：检查图片标签配对和运行所需文件。
- `train.py`：按 `configs/train.yaml` 训练 YOLOv5 检测器。
- `yolov5_train_compat.py`：适配旧版 YOLOv5 与新版 PyTorch。
- `track.py`：按 `configs/inference.yaml` 执行检测、追踪和计数。
