# Unifyx 工程模板

为 Web、移动端、服务、数据处理和 AI 应用提供统一的项目结构、Agent 工作流程与交付检查。业务组件按需接入，技术栈由项目决定。

[架构与验收](docs/architecture.md) · [Agent 指南](docs/agents.md) · [贡献指南](CONTRIBUTING.md) · [版本记录](https://github.com/Unifyx-Technology/unifyx-template/releases)

## 快速开始

使用 **Use this template** 创建仓库并克隆到本地。需要 Git 2.42+、GNU Make 和 Python 3.13。以下以新项目的首个版本 `1.0.0` 为例，每个[版本分支](CONTRIBUTING.md#分支与提交)对应一个 PR。

```sh
git switch -c 1.0.0
make setup
make check
```

在[项目文档](docs/README.md)中定义首条业务流程及验收条件。在 [unifyx.toml](unifyx.toml) 中启用 `project` 模式，登记负责人、组件依赖及检查命令。

运行 `make map EXAMPLE=1` 查看[订单示例的依赖图](docs/architecture.md#组件依赖与变更影响)，用 `make impact EXAMPLE=1 FILE=packages/contracts/order.json` 查询修改契约后需要复查的调用方。

## Agent 协作

先读 [AGENTS.md](AGENTS.md)，再按[任务单](examples/task.toml)核对范围和验收条件。Claude Code 可运行 `/unifyx-start`，Codex 可使用 `$unifyx-brief`。首次导读只查阅代码和规范。

[项目文档](docs/README.md)由本仓库维护。[公司规范](docs/unifyx-docs)以 Git 子模块固定版本。更新与恢复方式见[维护说明](CONTRIBUTING.md#规范更新)。

[协作开发者](CONTRIBUTING.md#协作开发者) · [安全报告](SECURITY.md) · [Apache-2.0](LICENSE)
