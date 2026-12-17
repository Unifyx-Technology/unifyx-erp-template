# Unifyx ERP 工程模板

继承 [unifyx-template](https://github.com/Unifyx-Technology/unifyx-template)，为订单、采购、库存、财务和审批系统提供业务模块、数据迁移和产品测试入口。

[ERP 模块设计](erp/README.md) · [业务验收](erp/CHECKLIST.md) · [冲销示例](erp/delivery.md) · [贡献指南](CONTRIBUTING.md) · [版本记录](https://github.com/Unifyx-Technology/unifyx-template-erp/releases)

## 目录与职责

| 路径 | 维护内容 |
| --- | --- |
| [apps/](apps/README.md) | Web、移动、桌面和命令行应用 |
| [services/](services/README.md) | [ERP 产品组件](services/erp/AGENTS.md)的[业务模块](services/erp/src/modules/README.md)、[迁移](services/erp/migrations/README.md)与[集成测试](services/erp/tests/README.md) |
| [packages/](packages/README.md) | 共享库、设计系统和接口契约 |
| [infra/](infra/README.md) | 部署定义、环境编排与运维配置 |
| [erp/](erp/README.md) | [行业约束](erp/AGENTS.md)与可执行的[出库契约](erp/tests/test_shipment.py) |
| [docs/](docs/README.md) | [需求](docs/spec.md)、[架构](docs/architecture.md)、[交付](docs/delivery.md)与只读的[公司规范](docs/unifyx-docs) |
| [AGENTS.md](AGENTS.md) | [客户端入口](docs/agents.md)、[任务单](examples/task.toml)与[提示示例](prompts/README.md) |
| [.agents/skills/](.agents/skills/) · [.codex/](.codex/) | [共享技能](.agents/skills/unifyx-brief/SKILL.md)、[Codex 审阅](docs/agents.md#codex-审阅)与手动检查 |
| [tools/](tools/) · [tests/](tests/) | 工程工具及其回归测试 |

## 快速开始

选择 **Use this template** 创建仓库，克隆后在根目录使用 Git 2.42+、GNU Make 和 Python 3.13。以下以新项目的首个版本为例。

```sh
make help
git switch -c 1.0.0
make setup
make check
```

当前为模板模式，仅验证工程基座和 ERP 内存契约。从一张业务单据开始，按模块化单体组织服务。保留 `profile = "erp"`，真实事务、权限和恢复流程需接入产品后验证。接入业务前在 [unifyx.toml](unifyx.toml) 启用 `project`，登记组件及检查命令，按[初始化与迁移](CONTRIBUTING.md#初始化与迁移)核对规范指针和分支保护。

## 指令速查

| 命令 | 用途 |
| --- | --- |
| `make help` 或 `make` | 离线查看全部命令及影响 |
| `make setup` | 初始化规范和虚拟环境，可能联网并暂存补建的规范指针 |
| `make map EXAMPLE=1` | 查看[订单示例](docs/architecture.md#组件依赖与变更影响)的依赖图 |
| `make impact EXAMPLE=1 FILE=packages/contracts/order.json` | 查询契约调用方。去掉 `EXAMPLE=1` 查询当前项目 |
| `make scope TASK=../task.toml BASE=起点SHA` | 按任务单和起点完整提交号检查变更范围 |
| `make check` | 执行目录检查、lint、build 和 test，包括已登记组件的命令 |

## 模板开发人员

| 开发者 |
| --- |
| [@Pineapple274](https://github.com/Pineapple274) |
| [OpenAI Codex (@codex)](https://github.com/codex) |

[贡献指南](CONTRIBUTING.md) · [Agent 指南](docs/agents.md) · [协作署名](CONTRIBUTING.md#协作开发者) · [安全报告](SECURITY.md) · [Apache-2.0](LICENSE)
