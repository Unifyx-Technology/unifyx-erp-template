# ERP 产品组件

先读[仓库指令](../../AGENTS.md)和[行业约束](../../erp/AGENTS.md)。`services/erp/` 是可选的组件布局示例。项目可采用单体或分布式架构，按所选语言与框架组织源码、迁移和测试。

按 [Docker 接入](../../docs/architecture.md#项目首次接入)为实际组件准备 `Dockerfile` 和 `.dockerignore`，在仓库根 `compose.yaml` 声明构建服务。在[注册表](../../unifyx.toml)保留 `profile = "erp"`，启用 `project`，逐一登记实际组件路径、依赖和检查命令。

1. 从本次单据动作定位[业务模块](src/modules/README.md)。明确谁校验权限、谁拥有数据、哪些写入必须同时成功，以及失败如何重试。
2. 变更数据结构或历史数据时，先核对[迁移方案](migrations/README.md)与新旧版本兼容性。禁止通过直接修改已过账流水纠正业务数据。
3. 在[产品测试](tests/README.md)中验证实际写入和失败路径。按注册表在组件目录执行定向检查，再从仓库根运行 `make check`。分别报告产品结果和行业示例结果。

缺少公司隔离规则、审批依据或恢复措施时，暂停相关写入并报告风险。
