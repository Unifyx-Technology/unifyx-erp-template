# Unifyx ERP 工程模板

面向订单、采购、库存和审批等企业流程。继承[通用模板 3121b0a](https://github.com/Unifyx-Technology/unifyx-template/commit/3121b0aad5f2463501e1bb7ac551f9f31baf9222)的完整检查，增加公司隔离、单据状态、并发、冲销和对账验收。

## 开始使用

点击 **Use this template** 创建项目，克隆后在根目录执行。需要 Git 2.42+、GNU Make、Python 3.13。

```sh
git switch -c chore/adopt-template
make setup
make check
```

1. 选一张业务单据，按 [ERP 设计与验收表](erp/README.md) 填写角色、状态、数据归属和失败恢复方式。
2. 保留 [unifyx.toml](unifyx.toml) 的 `profile = "erp"`，按[组件接入指南](docs/architecture.md)登记真实应用和检查。
3. 将[任务单](examples/task.toml)放在仓库外，遵循[通用规则](AGENTS.md)和 [ERP 约束](erp/AGENTS.md)。提交前逐项核对[评审清单](erp/CHECKLIST.md)。

**验收示例**　两张出库单各要 3 件，库存只有 5 件。并发执行后只能成功一张，剩余 2 件。冲销后恢复到 5 件，原流水可追溯。示例使用合成数据，产品仍须验证真实事务、权限和故障恢复。

[项目文档](docs/README.md) · [公司规范子模块](docs/unifyx-docs) · [协作与升级](CONTRIBUTING.md) · [安全报告](SECURITY.md) · [Apache-2.0](LICENSE)
