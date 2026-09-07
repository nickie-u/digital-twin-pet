---
name: digital-pet-llm-memory
description: 生成认知驱动型数字宠物项目中“LLM 指令理解与记忆”模块的 GitHub 就绪仓库。用于用户要求基于数字宠物、数字孪生宠物或“指令—行为—反馈—学习”闭环，创建或补全 LLM 指令分类、互动记忆、SQLite 持久化、掌握度联动、演示 API/Web、测试和 GitHub 项目文档时。
---

# 数字宠物 LLM 指令理解与记忆

## 目标

生成一个可直接提交到 GitHub 的完整 Python 项目，实现“认知驱动型数字宠物”中的角色 3：用 LLM 将自然语言指令归类为预设动作，并保存、检索互动记录，让记忆通过掌握度影响后续行为。

## 项目上下文

在定制、解释或扩展项目前，阅读 `references/project-context.md`。保持其中的 MVP 边界：第一阶段只验证文字指令、LLM 意图分类、互动记忆、反馈学习和 SQLite 持久化，不主动加入语音识别、复杂动画、Motion Matching、多用户或独立向量数据库。

## 标准生成流程

1. 确认输出目录；用户未指定时，使用 `/mnt/agents/output/digital-pet-llm-memory-project`。
2. 运行脚手架生成仓库：

```bash
python3 scripts/scaffold_project.py \
  --output /mnt/agents/output/digital-pet-llm-memory-project \
  --project-name digital-pet-llm-memory \
  --author "项目团队"
```

3. 进入生成目录并运行测试：

```bash
cd /mnt/agents/output/digital-pet-llm-memory-project
python3 -m unittest discover -s tests -v
```

4. 检查仓库是否包含：核心源码、Web 演示、API、测试、文档、`.gitignore`、`.env.example`、GitHub Actions 和许可证。
5. 向用户交付生成的项目目录；若用户明确要求压缩包，再额外创建 zip。

## 生成结果约定

生成的仓库必须满足以下标准：

- 支持 `sit`、`lie_down`、`come`、`unknown` 四类结果。
- 支持“坐下”“趴好”“快过来”等中文自然语言变体。
- 未配置 LLM API Key 时，使用确定性规则解析并可离线运行。
- 配置 `LLM_API_KEY` 后，可通过 OpenAI 兼容接口执行 JSON 分类。
- 使用 SQLite 保存互动记录、反馈、掌握度和训练统计。
- 记忆必须影响后续成功概率，不能只做聊天记录搜索。
- 提供 CLI、FastAPI API 和单页 Web 演示。
- 使用标准库 `unittest` 覆盖解析、学习、记忆和服务流程。
- README 使用中文，并包含本地运行、LLM 配置和 GitHub 上传步骤。

## 定制规则

- 新增动作时，同步修改动作枚举、别名映射、README、测试和评估文档。
- 修改学习公式时，同步更新 `docs/architecture.md` 与 `tests/test_learning.py`。
- 用户只要求“指令理解与记忆”时，仍保留最小演示闭环，便于验收；不要扩展成完整游戏或 3D 宠物项目。
- 用户要求接入特定国产模型时，复用 OpenAI 兼容客户端，只调整 `LLM_BASE_URL`、`LLM_MODEL` 和 `.env.example` 说明。
- 不要把真实 API Key 写入仓库；只写环境变量示例。

## 交付前检查

- `python3 -m unittest discover -s tests -v` 全部通过。
- `python3 -m digital_pet_memory.cli --help` 能显示命令说明。
- README 中的快速开始命令与实际文件一致。
- `.gitignore` 排除 `.env`、`data/*.db`、缓存和虚拟环境。
- 不向用户声称已发布或已上传 GitHub；只说明仓库已准备好提交。
