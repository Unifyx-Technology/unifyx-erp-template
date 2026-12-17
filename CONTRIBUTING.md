# 贡献指南

## 从任务到合并

1. 通过 Issue 记录问题、用户目标和可观察的验收条件。跨仓任务注明联调版本。公开记录仅保留可披露的内容，内部需求和技术决策保留在 Lark。
2. 从最新主线创建短分支。把 [task.toml](examples/task.toml) 复制到仓库外，记录起点提交和允许修改的路径。使用 [Agent 指南](docs/agents.md)选择适用的规则和验证入口。
3. 运行定向验证、范围核对和全量检查。推送分支，通过三项检查后发起 PR。将同一份脱敏任务单放入正文唯一的 `toml` 代码块。列出版本、实际结果、未覆盖项、AI 参与和必要的回退步骤。
4. PR 检查从目标分支读取范围检查器。评审者对照原始任务核验完整差异，尤其检查新增依赖、授权、流水线和数据迁移。项目的业务验收与发布授权另行确认。

## 分支与提交

从最新主线创建短分支。每个 PR 对应一项可验证的变更。分支名使用小写英文、数字和单连字符，描述业务目的。提交和 PR 标题以目标版本开头，动作后使用中文全角冒号。

| 对象 | 格式 | 示例 |
| --- | --- | --- |
| 开发分支 | `动作/主题` | `feat/import-orders`、`fix/318-empty-name` |
| 发布分支 | `release/版本号` | `release/v1.2.0` |
| 提交首行、PR 标题 | `版本号-动作：改动内容` | `v1.2.0-feat：支持批量导入订单` |
| 正式标签 | `v主版本.次版本.修订号` | `v1.2.0` |
| 预发布标签 | `正式标签-阶段.序号` | `v1.2.0-rc.1` |
| 标签注释首行、Release 标题 | `版本号 - 变更摘要` | `v1.2.0 - 订单批量导入` |

动作使用 `feat`、`fix`、`docs`、`refactor`、`test`、`build`、`ci`、`chore`、`perf`、`style` 或 `revert`。提交动作按本次改动选择，可与分支不同。预发布阶段为 `alpha`、`beta` 或 `rc`。例如 `v1.2.0-rc.1-fix：拒绝重复订单号`。同一版本可包含多次提交，只在分发时创建标签。

发布遵循[语义化版本](https://semver.org/lang/zh-CN/)。破坏兼容性升主版本，兼容扩展升次版本，兼容修复升修订号。三个基础库独立编号。只创建带注释的标签，说明变更、兼容范围、上游版本、验证结果和回退方法。候选标签指向通过分支和 PR 检查的候选提交，正式标签指向已合入且通过主线检查的提交。管理员创建 `v*` 标签，禁止覆盖和删除，修订使用新版本。

## 合并权限

- 所有人在短分支开发，`main`、`master` 禁止直接提交和推送。保持分支最新，解决所有评审讨论，确认 `PR / lint`、`PR / build`、`PR / test` 全部通过。
- 默认要求至少一名有写权限的非作者批准最新变更。仅限三个公开基础库，仓库管理员可在 PR 中自行合入，并在 PR 留存依据。管理员同样必须通过检查。敏感权限、工作流和发布规则变更建议独立复核。
- 使用合并提交保留祖先。GitHub 默认取 PR 标题作为合并标题。新建的业务仓库须单独配置保护规则，模板不会复制 GitHub 权限。

命名校验复用 [公司规范检查器](docs/unifyx-docs/tools/naming.py)。CI 在 lint 中检查新提交、分支、PR 标题或标签。运行 `make follow-docs` 后，本机也会在提交和推送前检查。首次克隆的工作区仍需单独启用钩子。

## 范围复核

```sh
# 在任务分支动手前记录起点，跨会话保存完整 SHA
BASE=$(git rev-parse HEAD)
# 根据 Issue 填写仓库外的任务单后再修改代码
make scope BASE="$BASE" TASK=../task.toml
make check
git diff --stat "$BASE"
git status --short
```

`allowed_paths` 只接受精确相对文件和以斜杠结尾的目录。范围检查包含提交净差异、暂存、未暂存和未忽略的新文件，重命名检查两端。子模块按单一路径 `docs/unifyx-docs` 核对，其他项目文档逐文件核对。任务书里的命令仅供审查，不由检查器执行。检查不追踪已撤销的中间修改、不审查读操作或全部秘密，不能替代隔离环境和人工核权。机器人仅更新 `docs/unifyx-docs` 指针时仍需三项 CI 和评审。

## 初始化与迁移

业务项目使用公司组织私有库。GitHub 模板生成的是独立快照。首次在短分支运行 `make setup` 初始化工具和公司规范。若只有 `.gitmodules` 而缺失子模块指针，初始化会优先按 `.gitmodules` 中的 `submodule.docs.bootstrap` 恢复固定提交，没有该值时从官方主线恢复指针，并只暂存该路径。先检查 `git diff --cached --submodule=log`，再提交恢复项。新仓库单独配置 PR、必需检查和审批，平台设置不会随模板复制。

旧版将整个 `docs` 当作子模块。升级前确认项目和子模块的本地修改、分支、未跟踪文件均已妥善保存。推荐在新目录克隆新版、执行 `make setup`，再逐项迁入项目文档，保留旧目录供比对。不要把原子模块的 Git 元数据复制进新目录。旧版迁移需要同时修改 Git 路径、上游地址、CI 和范围规则。遇到旧检出或本地修改时，同步工具会停下。

## 规范更新

| 操作 | 结果 |
| --- | --- |
| `make docs-init` | 初始化或检出父仓库索引锁定的子模块版本 |
| `make docs-latest` | 更新到包含锁定提交的 `unifyx-docs/main`，主线尚未合入候选版本时保留锁定版本，不自动暂存、提交或推送 |
| `make sync` | 快进当前有跟踪关系的分支，再取最新规范。首次推送前可只运行上一条 |
| `make follow-docs` | 可选。审阅 `.githooks/` 后启用本库 `git sync`、自动刷新、提交和推送前检查。存在其他钩子配置时先停下核对 |
| `make docs-pinned` | 回到当前索引的指针。如果已经暂存了新指针，先核对暂存差异 |
| `make forms` | 重新生成两份 Issue 与一份 PR，覆盖这三份输出。先检查工作区，定制应改生成逻辑或扩展清单 |

普通 `git pull` 只有实际执行合并或快进时才触发已安装的 `post-merge`。主仓库已最新、采用 rebase 或只执行 fetch 时，使用 `git sync` 或 `make docs-latest`。新克隆不会自动启用钩子。若本机从未配置这两个键且由 `make follow-docs` 新建，停用时只撤销本库 `core.hooksPath` 和 `alias.sync` 的相应值。

更新规范另开短分支。核对 `git diff --submodule=log -- docs/unifyx-docs` 和许可证差异，发布新版模板时将 `.gitmodules` 中的 `submodule.docs.bootstrap` 同步为已验证的 Git 子模块 SHA，按需执行 `make forms`，运行检查后仅暂存需要采用的指针和表单。CI 使用提交的指针。Dependabot 每日检查子模块更新并可提出 PR，合入仍按公司要求。若规范变更引起表单漂移，需同步生成物再通过检查。子模块存在本地修改或额外文件时脚本停止，先自行保护内容。

## 继承和升级

`unifyx-template-erp` 保留 `unifyx-template` 的 Git 祖先。维护人在干净的 ERP 模板短分支上拉取通用模板提交，用 `git merge --no-ff --no-commit FETCH_HEAD` 检查变更，保留增量配置，重建表单并跑全套检查。无共同祖先时停止。不要强行合并无关历史。

```sh
git fetch git@github.com:Unifyx-Technology/unifyx-template.git main
git merge-base HEAD FETCH_HEAD
# 确认共同祖先和待合入变更后再合并
```

项目创建时记录来源仓库、模板提交号和 `git submodule status docs/unifyx-docs`。通用框架升级用单独 PR 对照前后版本移植，不自动覆盖项目改动。

## 协作开发者

[Unifyx Technology](https://github.com/Unifyx-Technology) 维护项目。OpenAI Codex 参与工程设计、实现、文档和测试。AI 协作通过提交尾注与 PR 记录，评审、合并和发布由具备权限的人员负责。
