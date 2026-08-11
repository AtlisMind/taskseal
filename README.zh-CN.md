# TaskSeal

**为编程 Agent 交接提供可验证、本地优先的检查点。**

长时间 Codex 任务可能在上下文压缩或切换会话后丢失执行状态。普通交接文档也可能因为分支、提交或工作区已经变化而失效。TaskSeal 把“目标、下一步、决策和阻塞项”绑定到可观察的 Git 状态，让新会话先判断是否还能安全继续。

AtlisMind 开源项目。

## 它解决什么问题

普通交接只说明“接下来做什么”，却无法证明仓库仍处于交接者看到的状态。这会造成重复调查、重走已否决方案、遗漏阻塞项，或在错误分支上继续工作。

TaskSeal 只保存你明确提供的执行信息和 Git 快照。它**不会**读取聊天历史、Prompt、源代码内容、Token、Cookie 或 API Key。

## 安装

```bash
pipx install "git+https://github.com/atlismind/taskseal.git@v0.1.0"
```

开发安装：

```bash
python -m pip install -e .
```

需要 Python 3.11+ 和 Git，无运行时第三方依赖。

## 使用

在 Git 仓库中初始化一次：

```bash
taskseal init
```

在压缩、中断或交接前保存检查点：

```bash
taskseal save \
  --goal "完成重试逻辑" \
  --next "运行 Windows 集成测试" \
  --decision "只重试幂等请求" \
  --blocker "macOS CI 结果待返回" \
  --evidence "单元测试通过：42"
```

新会话开始时：

```bash
taskseal verify
taskseal show
```

如果 Git HEAD、分支、dirty 状态或变更路径已经不同，`verify` 返回退出码 `3`，提示先审查差异，不会假装交接仍然有效。

导出可审查、可选择提交的 Markdown：

```bash
taskseal export --output TASKSEAL_HANDOFF.md
```

## 隐私

本地检查点默认保存在 `.taskseal/` 并被 Git 忽略。只有显式执行 `taskseal export` 才生成分享文件。若相对文件名也属于敏感信息，可在 `.taskseal.toml` 设置：

```toml
include_paths = false
```

详见 [PRIVACY.md](PRIVACY.md)。

## 卸载

```bash
pipx uninstall taskseal
```

卸载不会删除项目内的检查点，避免意外丢失交接资料。

TaskSeal 是独立社区项目，与 OpenAI 无隶属或背书关系。
