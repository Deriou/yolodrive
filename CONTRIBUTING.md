# 协作规范

## 工作流程

1. 在 GitHub 创建或领取 Issue。
2. 从 `develop` 创建功能分支。
3. 小步提交，提交信息说明完成了什么。
4. 推送分支并创建 Pull Request。
5. 至少一名组员检查后合并。

## 分支命名

- `feature/<功能>`：新增功能
- `fix/<问题>`：修复问题
- `docs/<内容>`：文档修改
- `experiment/<名称>`：实验性训练

## 提交信息示例

```text
feat(vehicle): add YOLO vehicle inference
fix(sign): correct dataset paths
docs(lane): add environment setup guide
test(shared): add video writer tests
```

## Pull Request 要求

- 说明修改目的和实现方式。
- 列出测试或运行命令。
- 涉及模型效果时附关键指标或结果截图。
- 不提交数据集、模型权重、个人绝对路径和账号密钥。

