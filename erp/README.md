# ERP 模块设计与验收

`erp/` 保存行业规则、[评审清单](CHECKLIST.md)和合成契约。产品从 `services/erp/` 的模块化单体起步，按需建立业务模块。调整布局时同步更新入口和组件登记。

[组件指令](../services/erp/AGENTS.md) · [业务模块](../services/erp/src/modules/README.md) · [数据迁移](../services/erp/migrations/README.md) · [产品测试](../services/erp/tests/README.md) · [交付示例](delivery.md)

## 模块设计与验收表

选一张业务单据，在 Lark 的 PRD、TDD 中记录项目约定，关联 Issue 和验收编号。正式结论以确认版本为准，下表的出库数据仅用于演示。

| 要确认的内容 | 示例 · 销售出库 | 项目填写 |
| --- | --- | --- |
| 范围与责任人 | 已审核出库单的库存扣减、流水核对与整单冲销 | [模块、边界、产品与技术负责人、Lark 版本、Issue] |
| 归属与关联 | 公司内单号唯一，单据、仓、商品同公司 | [主数据来源、唯一键、跨公司共享范围] |
| 角色与数据范围 | 读者仅查本公司，操作员经确认可出库和冲销 | [角色 × 动作 × 公司／部门／仓，审批回避规则] |
| 单据与状态 | 草稿禁出库，已审 → 已出库 → 已冲销 | [起止状态、触发者、前置条件、撤回与更正] |
| 库存与并发 | 单仓单品 5 件，两单各需 3 件，仅一单能成功 | [库存维度、单位、批次、预占、负库存政策、并发控制] |
| 金额与对账 | 单价 1999 分，出库金额 5997 分，冲销后净额零 | [币种、税价、舍入层级、汇率时点、对账频率与差异负责人] |
| 事务与重试 | 单据、库存与流水一起生效，公司内同一请求返回原回执 | [提交边界、幂等键、重放期限、失败补偿、外部回执] |
| AI 写操作 | 出库、冲销均须独立确认，改变单号须重新确认 | [工具白名单、确认人、有效期、拒绝与人工接管] |
| 审计追溯 | 原流水保留，冲销行引用原请求号 | [操作者、变更前后值、时间、审批记录、日志留存] |
| 迁移与恢复 | 切换前后逐公司核对库存和金额，差异非零暂停切换 | [兼容顺序、核对脚本、回退条件、恢复演练与负责人] |
| 验收与证据 | AC-01 竞抢后余 2 件且仅一条流水，AC-02 冲销后余 5 件 | [编号、输入、期望与实测、版本、CI 链接、未测项、验收人和日期] |

## 实现边界

主数据统一管理公司、仓库、商品和往来单位。采购与销售各管订单和履约关系。审批和身份服务提供授权依据，集成模块记录外部单号与回执。跨模块调用公开用例，各模块只写自己管理的数据。

1. **应用层**从可信会话取得身份，校验公司、数据范围、动作与审批。业务 AI 先展示单据版本、数量、金额及影响。关键操作由有权人员确认，服务端绑定操作者、范围、请求和有效期，执行时复核。模型不能自批或直接写库。
2. **领域层**执行状态迁移，校验关联公司、数量、库存与期间。按约定用整数最小货币单位或定点十进制计算，明确行或整单舍入，按公司、币种分组对账。库存按期初加有符号流水核对结存，已过账更正追加反向流水。
3. **适配层**接入数据库、消息和外部系统。出库用例在本地事务内完成条件扣减、状态迁移、流水、审计和幂等回执。数据库唯一约束防重复，同键不同内容拒绝。需异步记账时，同事务写待发事件，消费方按事件号去重。外部超时先查回执，重试超限转人工核对。明确待记账与已记账的区别。

## 出库与冲销的影响范围

[ShipmentContract](tests/test_shipment.py) 每个用例都通过 [build_adapter](tests/reference.py) 新建 `MemoryAdapter`。公司 A、B 各有 5 件库存、草稿 D0、已审单 D1 和 D2。每单 3 件，单价 1999 分。金额只表示出库单净发生额。

```mermaid
flowchart TD
    Request["Command 与 confirm 返回的确认号"] --> Execute["MemoryAdapter.execute"]
    Execute -->|越权或确认不符| Deny["PermissionError，流水不变"]
    Execute -->|ship| Ship["出库 −3 件，+5997 分"]
    Execute -->|reverse| Reverse["冲销 +3 件，−5997 分"]
    Ship --> Book["向本公司账簿追加 Entry"]
    Reverse --> Book
    Book --> View["snapshot 调用 _read 汇总单据状态、库存和金额"]
```

修改 `Entry` 的数量或金额时，沿写入和读取两条路径核对影响。冲销从原流水取反，`_read` 汇总全部已提交流水。只检查出库回执会漏掉冲销后的结存和净额。

## 运行与接入

在仓库根目录使用 [CI 指定的 Python](../.python-version) 运行以下三个用例，按顺序核对断言。

```sh
python3 -B -m unittest -v \
  erp.tests.test_shipment.ShipmentContract.test_competing_orders_cannot_oversell \
  erp.tests.test_shipment.ShipmentContract.test_reversal_preserves_original_and_reconciles \
  erp.tests.test_shipment.ShipmentContract.test_read_write_and_replay_check_permissions
```

1. **AC-01 并发出库**。D1、D2 同时出库，仅一单成功，另一单仍为已审。此时只有一条流水，余 2 件，净额 5997 分。冲销成功单后，另一单可重试成功。
2. **AC-02 整单冲销**。D1 出库再冲销，状态为 `reversed`，库存回到 5 件，净额为 0。原流水保留，反向流水的 `reverses` 指向原请求号。以相同身份和请求号重试冲销时返回原冲销回执，单据、库存和流水不变。更换请求号再次冲销应被拒绝。
3. **拒绝越权**。A 公司读者或 B 公司操作员用原请求号重放 A 公司的出库操作，或换新请求号重试，均抛出 `PermissionError`。A 公司操作前后的快照相同。

交接时在原 PR 按验收编号记录提交号、适配器、命令、结果和 CI 链接。接手人先核对代码版本和 `build_adapter` 返回的实现，再复跑相关用例，对照断言核实结果。用 `python3 -B -m unittest discover -s erp/tests -v` 复查完整出库契约。

- **实测范围**包括跨公司隔离、读写和重放鉴权、确认缺失或内容变动、状态限制、同键冲突、双线程重试与抢库存、原单追溯和冲销、整数金额以及提交失败后无残留且可重试。
- **接入产品**时在组件测试中复用适用的断言。让 `snapshot` 读取实际结果，`execute` 调用真实用例，在隔离环境模拟独立确认和提交故障。使用产品自身的测试框架区分拒绝访问、业务冲突和提交失败。
- **另行验证**数据库事务与锁、真实身份及审批过期、税费汇率、消息重放、外部对账和恢复演练。参考适配器只用进程锁和内存流水，模拟确认号仅用于测试。

## 设计参考

- [Frappe 应用结构](https://docs.frappe.io/framework/user/en/basics/apps)和 [Odoo 模块规范](https://www.odoo.com/documentation/19.0/contributing/development/coding_guidelines.html)提供按模块组织业务对象的实例。本模板用单据与数据归属划分职责，模块内部沿用所选框架的约定。
- [Odoo 多公司指南](https://github.com/odoo/documentation/blob/19.0/content/developer/howtos/company.rst) 提醒同时处理当前公司与关联记录归属。这里显式传入公司并验证读写范围，项目另测共享主数据。
- [ERPNext 不可变账簿](https://docs.frappe.io/erpnext/immutable-ledger-in-erpnext) 提供冲销思路。示例只演示整单反向流水，跨期处理由财务确认。
- [芋道 ERP 销售管理](https://doc.iocoder.cn/erp/sale/) 展示销售相关单据的关联。示例聚焦出库，项目按需增加订单、退货及收款的独立状态与核对规则。
