# 车辆检测追踪分析

## 目标

使用 YOLO 检测车辆，将检测框传入 DeepSORT 完成多目标跟踪，并实现车辆计数、轨迹绘制和可选速度估算。

## 目录

- `configs/`：数据、模型和运行参数
- `scripts/`：数据准备、训练和评估脚本
- `src/`：检测、追踪、计数及推理程序

## 计划入口

```text
scripts/prepare_data.py
scripts/train.py
scripts/evaluate.py
src/main.py
```

具体命令将在完成环境验证后补充。

