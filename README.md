# Unifyx · ERP 项目模板

继承 [template 基线 4395148](https://github.com/Unifyx-Technology/template/commit/4395148b6aeeb8969545dc78bc02b4b4d1879136)。保留所有通用检查并启用 `erp` 扩展。先读 [ERP 模块设计与验收表](erp/README.md) 和 [ERP 编码代理规则](erp/AGENTS.md)。

**第一次验收演练**　运行下方的 `make setup` 和 `make check`。两张出库单各需 3 件，同时争用 5 件库存，应仅成功一张，结存 2 件。重复执行不能重复扣减。冲销保留原流水并恢复库存。用 `.venv/bin/python -m unittest discover -s erp/tests -v` 可单独执行 9 项领域契约。默认使用合成数据和内存适配器，项目需另接真实事务与权限测试。

## 通用工程基线

用于新建公司内部 GitHub 项目。项目负责人确定范围，技术负责人登记架构和检查，编码 Agent 在批准的任务边界内实现。先让一条真实需求从 Issue 走到可复现的验收，再增加流程。

```mermaid
flowchart LR
  D["docs · 公司规范"] -->|Git 子模块| T["template · 通用工程"]
  T -->|共享 Git 祖先| E["erp-template · 领域增量"]
  T -->|生成| A["通用项目"]
  E -->|生成| B["ERP 项目"]
```

| 你要做的事 | 从这里开始 |
| --- | --- |
| 创建项目、划分模块、接入真实检查 | [架构与接入](guide/architecture.md) · [项目注册表](unifyx.toml) |
| 给 AI 分配工作 | [AGENTS.md](AGENTS.md) · [已填写示例](examples/task.toml) |
| 提交、评审、更新规范、恢复版本 | [贡献与维护](CONTRIBUTING.md) |
| 核对公司制度 | [研发与交付规范](docs/公司研发与交付规范.md) · [文档模板](docs/文档模板) |
| 核对设计取舍 | [上游参考](guide/references.md) |

## 第一次使用

从选定仓库点击 **Use this template → Create a new repository**。使用公司组织下的私有仓库，只复制默认分支。生成项目拥有独立的提交历史。以下命令均在新项目根目录执行，先审阅工具和依赖。环境为 Git 2.42+、GNU Make、Python 3.13，CI 精确版本见 [.python-version](.python-version)。

```sh
git switch -c chore/adopt-template
make setup
make check
```

`make setup` 初始化 `docs/` 和本地 `.venv`。若 GitHub 只复制了 `.gitmodules`，它会从官方 `docs/main` 恢复缺失的子模块指针，并仅暂存该指针。检查 `git diff --cached --submodule=log`。已有指针时按固定版本初始化。首次 CI 若提示缺少指针，在接入分支修复并提交即可。

**接入业务代码前**，把 `unifyx.toml` 的 `mode` 改为 `project`，登记负责人、Lark 台账引用和每个组件的三项检查。按需更新 CI 的运行环境与依赖安装。在模板模式下新增未登记的应用路径会失败。模板自身测试不能证明业务系统已经可用。

## 平时只需记住三条命令

| 命令 | 作用 |
| --- | --- |
| `make sync` | 快进当前分支，并在本机取最新公司规范。主项目没有更新时也会刷新 |
| `make scope TASK=../task.toml BASE=提交号` | 对照已核准的任务单检查变更路径。任务文件放在仓库之外 |
| `make check` | 依次运行 lint、build、test。推送和 PR 也执行这三项 |

需要普通合并后自动更新时，审阅 [.githooks/post-merge](.githooks/post-merge) 后运行 `make follow-docs`。更新后如要采用新规范，按[维护步骤](CONTRIBUTING.md#规范更新)走短分支。仓库不保存 Lark 审批原文、凭据和受限数据。

[Apache-2.0](LICENSE) · [归属说明](NOTICE)。模板与规范按上述许可使用。衍生交付物的授权范围、第三方材料与客户保密条款在交付前单独核对。
