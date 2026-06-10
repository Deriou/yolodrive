# 车道线检测与分割

## 目标

使用 Labelme/COCO 标注和 Swin Transformer + Mask R-CNN，对 `arrow`、`car`、`dashed`、`line` 四类目标进行实例分割。

## 环境注意

该模块依赖旧版 mmcv/mmdetection 生态，应建立独立 Conda 环境，不与两个 YOLO 模块共用环境。

## 目录

- `configs/`：OpenMMLab 配置
- `scripts/`：标注转换、训练与评估
- `src/`：图片和视频分割推理

