# 数据集放置说明

数据集不提交到 GitHub。请从课程资源包复制到本地，并组织为：

```text
data/
├─ vehicle/
│  ├─ images/
│  │  ├─ train/
│  │  ├─ val/
│  │  └─ test/
│  ├─ labels/
│  │  ├─ train/
│  │  ├─ val/
│  │  └─ test/
│  └─ videos/
├─ traffic_sign/
│  ├─ images/
│  │  ├─ train/
│  │  ├─ val/
│  │  └─ test/
│  ├─ labels/
│  │  ├─ train/
│  │  ├─ val/
│  │  └─ test/
│  └─ videos/
└─ lane/
   ├─ annotations/
   ├─ train2017/
   ├─ val2017/
   └─ videos/
```

不要修改课程资源包中的原始数据。需要清洗、划分或转换时，通过 `scripts/` 下的脚本生成仓库所需结构。

