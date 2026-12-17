# Unifyx 工程模板

为 Web、移动端、服务、数据处理和 AI 应用提供统一的仓库结构、Agent 协作流程和交付检查。业务技术栈由项目决定。

[项目文档](docs/README.md) · [Agent 指南](docs/agents.md) · [贡献指南](CONTRIBUTING.md) · [版本记录](https://github.com/Unifyx-Technology/unifyx-template/releases)

## 快速开始

当前为模板模式。可运行工程检查和组件依赖示例，尚未登记业务应用。使用 **Use this template** 创建仓库并克隆。在新仓库根目录准备 Git 2.42+、GNU Make 和 Python 3.13。以首个[版本分支](CONTRIBUTING.md#分支与提交)为例。

```sh
make help
git switch -c 1.0.0
make setup
make check
```

选一条用户流程，写明输入、预期结果和失败时的行为。在 [unifyx.toml](unifyx.toml) 中启用 `project` 模式，登记负责人、组件依赖和检查命令。

## 指令速查

| 命令 | 用途与影响 |
| --- | --- |
| `make help` 或 `make` | 离线列出全部命令，无需初始化 |
| `make setup` | 初始化规范与虚拟环境，可能联网并暂存缺失的子模块指针 |
| `make map EXAMPLE=1` | 查看[订单示例](docs/architecture.md#组件依赖与变更影响)的组件关系 |
| `make impact EXAMPLE=1 FILE=packages/contracts/order.json` | 查看修改契约时需要复查的调用方 |
| `make scope TASK=../task.toml BASE=起点SHA` | 替换为任务起点的完整提交号，核对实际改动范围 |
| `make check` | 初始化后执行 lint、build 和 test，包括已登记的组件命令 |

## 仓库导航

| 任务 | 入口 |
| --- | --- |
| 规划与设计 | [需求规格](docs/spec.md) · [架构与验收](docs/architecture.md) · [项目文档](docs/README.md) |
| 委派 Agent | [仓库指令](AGENTS.md) · [任务单](examples/task.toml) · [提示示例](prompts/README.md) |
| 验证与发布 | [工具](tools/) · [测试](tests/) · [交付记录](docs/delivery.md) · [公司规范子模块](docs/unifyx-docs) |

首次导读只查阅代码和规范。Claude Code 可运行 `/unifyx-start`，Codex 可使用 `$unifyx-brief`。规范更新见[维护说明](CONTRIBUTING.md#规范更新)。

## 模板开发人员

| 开发者 | 角色 | 主要贡献 |
| --- | --- | --- |
| [@Pineapple274](https://github.com/Pineapple274) | 项目负责人、开发者 | 设计模板架构、制定工程与协作规范、负责评审与发布 |
| [OpenAI Codex (@codex)](https://github.com/codex) | AI 协作开发者 | 实现工程工具、Agent 工作流程、持续集成和回归测试 |

[协作署名](CONTRIBUTING.md#协作开发者) · [安全报告](SECURITY.md) · [Apache-2.0](LICENSE)
