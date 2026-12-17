# 架构起点

先用一条可验收的垂直业务流程划边界。默认一个可部署单元，按业务能力拆模块。独立发布、数据隔离或权限边界明确时才拆成多个部署单元或多个仓库。以下目录按需创建。技术选型、替代方案、维护成本与拆分依据留在 Lark TDD 的确认版本。

```text
services/orders/             后端或独立服务示例
  src/orders/
    domain/                  值对象、规则、状态机
    application/             用例、事务边界、出站接口
    adapters/                持久化、外部 API、消息
    entrypoints/             HTTP、任务、CLI
  tests/                     规则、接口、集成与失败路径
  Makefile                   提供 lint / build / test
apps/console/                独立前端，可按功能分区
packages/contracts/          跨组件的公开契约，有独立校验
guide/                       工程索引、开发与恢复说明
docs/                        公司规范子模块，由上游维护
```

- **依赖方向**　入口调用应用用例，应用依赖领域和端口，适配器实现端口，在启动入口组装。领域层不导入 SDK、HTTP 或数据库实现。其他模块只能通过公开用例或契约访问，不直接改写对方的表。技术选型后把导入边界加入对应语言的 lint 或架构测试。
- **改动范围**　按变更最小化开放目录。协议变更给出向前与向后兼容矩阵及消费者验证。数据库变更先扩展、回填和对账，最后收缩。业务拒绝、超时、重复请求与回滚均有可观察断言。
- **执行边界**　编码 Agent 只用隔离工作区与测试数据。生产、身份管理、财务写入、发布权限独立授权。新增 MCP 或 Skill 时登记工具来源、版本、接收方、数据等级、有效期与撤销方式。交付业务 Agent 时另跑[评测与发布记录](<../docs/文档模板/业务 Agent 评测与发布记录.md>)中的拒绝、重试、降级和人工接管场景。

## 项目首次接入

把根目录 [unifyx.toml](../unifyx.toml) 换成实际配置。下例假设已有 `services/orders/Makefile`。每个组件均在自己的目录中以参数数组执行命令，单命令时限 600 秒。仅在已审阅、隔离的环境执行项目命令，任务单中的命令不会被自动执行。

```toml
mode = "project"
profile = "base"
owner = "@org/orders-team"
register = "Lark 项目台账条目标识"

[[component]]
path = "services/orders"
lint = ["make", "lint"]
build = ["make", "build"]
test = ["make", "test"]
```

1. ERP 派生项目保留 `profile = "erp"`。为每个独立根目录添加一段 `[[component]]`，路径不能重叠或越出仓库。应用、共用包、部署脚本等新目录都应纳入相应组件。`tools/`、`tests/`、`guide/`、`examples/` 和扩展目录仅放工程工具、测试与指南。
2. 将真实的工具链版本、锁文件和安装步骤加到 CI。按公司[语言规范](../docs/编码规范)配置格式、静态检查、类型或编译及测试。空测试集要报错。仓库的 Python 工具不限定业务语言。流程允许的差异需有审查依据。
3. 对新组件做一次故意失败的本地验证，确认三类命令均能阻止错误通过。更新 AGENTS 的路径及定向测试。`make check` 仅覆盖已登记的命令，负责人仍须审查测试有效性及组件边界。

## 如何增加行业模板

从通用基线分出有共同祖先的派生仓库。`profile` 对应一个以小写字母开头的目录。新增 `README.md`、`AGENTS.md`、`CHECKLIST.md` 和 `tests/test_*.py`。执行 `make forms` 把增量清单写入 GitHub 表单，`make check` 会执行通用检查和行业契约。不得取消通用门禁。
