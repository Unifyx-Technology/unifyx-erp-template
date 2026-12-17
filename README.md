# Unifyx ERP 工程模板

面向订单、采购、库存和审批系统。继承 [unifyx-template](https://github.com/Unifyx-Technology/unifyx-template)，增加公司隔离、单据状态、并发写入、冲销和对账规则。

[业务设计与验收](erp/README.md) · [出库交付示例](erp/delivery.md) · [ERP 评审清单](erp/CHECKLIST.md) · [版本记录](https://github.com/Unifyx-Technology/unifyx-template-erp/releases)

## 快速开始

当前为模板模式。可运行工程检查和内存出库用例，真实事务、权限和恢复流程需接入产品后验证。使用 **Use this template** 创建仓库并克隆。在新仓库根目录准备 Git 2.42+、GNU Make 和 Python 3.13。以首个[版本分支](CONTRIBUTING.md#分支与提交)为例。

```sh
make help
git switch -c 1.0.0
make setup
make check
```

选一张业务单据，定义归属、角色、状态转换和异常恢复方式。在 [unifyx.toml](unifyx.toml) 中启用 `project` 模式，保留 `profile = "erp"`，登记负责人、组件依赖和检查命令。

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
| 委派 Agent | [仓库指令](AGENTS.md) · [ERP 约束](erp/AGENTS.md) · [任务单](examples/task.toml) · [提示示例](prompts/README.md) |
| 验证与发布 | [工具](tools/) · [测试](tests/) · [交付记录](docs/delivery.md) · [公司规范子模块](docs/unifyx-docs) |

[出库并发测试](erp/README.md#出库与冲销的影响范围)验证两张各需 3 件的出库单竞争 5 件库存时仅一单成功。冲销后重试同一请求应返回原回执，库存保持 5 件。规范更新见[维护说明](CONTRIBUTING.md#规范更新)。

## 模板开发人员

| 开发者 | 角色 | 主要贡献 |
| --- | --- | --- |
| [@Pineapple274](https://github.com/Pineapple274) | 项目负责人、开发者 | 定义业务边界、设计 ERP 模块与验收规则、负责评审与发布 |
| [OpenAI Codex (@codex)](https://github.com/codex) | AI 协作开发者 | 实现模板集成、出库与冲销示例、契约测试和交付文档 |

[贡献指南](CONTRIBUTING.md) · [Agent 指南](docs/agents.md) · [协作署名](CONTRIBUTING.md#协作开发者) · [安全报告](SECURITY.md) · [Apache-2.0](LICENSE)
