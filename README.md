# Unifyx ERP 工程模板

面向订单、采购、库存和审批系统。本模板继承 [unifyx-template](https://github.com/Unifyx-Technology/unifyx-template)，并补充多公司隔离、单据状态、并发写入、冲销和对账规则。

[业务设计与验收](erp/README.md) · [Agent 指南](docs/agents.md) · [ERP 评审清单](erp/CHECKLIST.md) · [版本记录](https://github.com/Unifyx-Technology/unifyx-template-erp/releases)

## 快速开始

使用 **Use this template** 创建仓库并克隆到本地。需要 Git 2.42+、GNU Make 和 Python 3.13。以下以新项目的首个版本 `1.0.0` 为例，每个[版本分支](CONTRIBUTING.md#分支与提交)对应一个 PR。

```sh
git switch -c 1.0.0
make setup
make check
```

选择一张业务单据，定义归属、角色、状态转换和异常恢复方式。在 [unifyx.toml](unifyx.toml) 中启用 `project` 模式并保留 `profile = "erp"`，按[架构指南](docs/architecture.md)登记负责人、组件依赖及检查命令。

运行 `make map EXAMPLE=1` 查看[订单示例的依赖图](docs/architecture.md#组件依赖与变更影响)，用 `make impact EXAMPLE=1 FILE=packages/contracts/order.json` 查询修改契约后需要复查的调用方。

## 验收示例

两张出库单各需 3 件，库存为 5 件。并发提交时仅一张成功，剩余 2 件。冲销后库存恢复为 5 件，原流水仍可追溯。参见[出库与冲销的影响图及定向测试](erp/README.md#出库与冲销的影响范围)。示例使用合成数据，接入产品时须另行验证真实事务、权限及恢复流程。

编码 Agent 先读[通用规则](AGENTS.md)与 [ERP 约束](erp/AGENTS.md)，再核对[任务单](examples/task.toml)。项目说明和[公司规范](docs/unifyx-docs)分别维护。

[贡献指南](CONTRIBUTING.md) · [协作开发者](CONTRIBUTING.md#协作开发者) · [安全报告](SECURITY.md) · [Apache-2.0](LICENSE)
