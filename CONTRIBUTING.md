# 贡献指南

## 从任务到合并

1. 通过 Issue 记录问题、用户目标和可观察的验收条件。跨仓任务注明联调版本。公开记录仅保留可披露的内容，内部需求和技术决策保留在 Lark。
2. 从最新主线创建或切换到目标版本分支。把 [task.toml](examples/task.toml) 复制到仓库外，记录起点提交和允许修改的路径。使用 [Agent 指南](docs/agents.md)选择适用的规则和验证入口。
3. 运行定向验证、范围核对和全量检查。推送分支，通过三项检查后发起 PR。将同一份脱敏任务单放入正文唯一的 `toml` 代码块。列出版本、实际结果、未覆盖项、AI 参与和必要的回退步骤。
4. PR 检查从目标分支读取范围检查器。评审者对照原始任务核验完整差异，尤其检查新增依赖、授权、流水线和数据迁移。项目的业务验收与发布授权另行确认。

## 分支与提交

每个仓库的每个版本只建一个开发分支、发起一个 PR。在最新的 `main` 上运行 `git switch -c 1.0.1` 创建版本分支。该版本的所有改动和修正都提交到同一分支，持续更新原 PR。已发布的版本号不得复用。

| 对象 | 格式 | 示例 |
| --- | --- | --- |
| 版本分支 | `X.Y.Z` | `1.0.1` |
| 每次提交的首行、PR 标题 | `vX.Y.Z-动作：简述` | `v1.0.1-fix：拒绝重复订单号` |
| 正式标签 | `vX.Y.Z` | `v1.0.1` |
| 预发布标签 | `vX.Y.Z-阶段.序号` | `v1.0.1-rc.1` |
| 标签注释首行、Release 标题 | `标签名 - 变更摘要` | `v1.0.1 - 修复订单号重复问题` |

提交首行和 PR 标题中的 `X.Y.Z` 必须与分支名一致，动作后用中文全角冒号。动作按改动选择 `feat`、`fix`、`docs`、`refactor`、`test`、`build`、`ci`、`chore`、`perf`、`style` 或 `revert`。预发布阶段可用 `alpha`、`beta` 或 `rc`，例如 `v1.0.1-rc.1-test：补充重复订单用例` 仍在 `1.0.1` 分支提交。

版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。破坏兼容性升主版本，兼容扩展升次版本，兼容修复升修订号。三个基础库独立编号。Dependabot 仅提出依赖更新建议，采纳的改动按上述命名规则提交到目标版本分支，随该版本的 PR 合并。

## 合并权限

1. `main`、`master` 禁止直接提交和推送。仅仓库负责人可通过 PR 合入主干。新建的业务仓库须单独配置保护规则，负责人变更时同步更新规则。
2. 合并前，仓库负责人核对需求、完整差异和验证结果，确认版本分支已同步最新主线、评审讨论已解决、`PR / lint`、`PR / build`、`PR / test` 全部通过。使用合并提交保留祖先，合并标题取 PR 标题。
3. 仓库启用合并后自动删除远程源分支。切回并更新 `main`，确认本地版本分支的所有提交已合入后，运行 `git branch -d 1.0.1` 清理本地分支。
4. 主线检查通过后，管理员在该版本的合并提交上创建带注释的正式标签（如 `v1.0.1`），据此发布正式 Release。预发布标签指向通过分支和 PR 检查的候选提交。所有 `v*` 标签均由管理员创建，注释说明变更、兼容范围、上游版本、验证结果和回退方法。禁止覆盖或删除标签。

命名校验复用 [公司规范检查器](docs/unifyx-docs/tools/naming.py)。CI 在 lint 中检查新提交、分支、PR 标题或标签。运行 `make follow-docs` 后，本机也会在提交和推送前检查。首次克隆的工作区仍需单独启用钩子。

## 范围复核

```sh
# 在版本分支动手前记录起点，跨会话保存完整 SHA
BASE=$(git rev-parse HEAD)
# 根据 Issue 填写仓库外的任务单后再修改代码
make scope BASE="$BASE" TASK=../task.toml
make check
git diff --stat "$BASE"
git status --short
```

`allowed_paths` 只接受精确相对文件和以斜杠结尾的目录。范围检查包含提交净差异、暂存、未暂存和未忽略的新文件，重命名检查两端。子模块按单一路径 `docs/unifyx-docs` 核对，其他项目文档逐文件核对。任务书里的命令仅供审查，不由检查器执行。检查不追踪已撤销的中间修改、不审查读操作或全部秘密，不能替代隔离环境和人工核权。依赖更新须纳入版本分支并通过三项 CI 和评审。

## 初始化与迁移

业务项目使用公司组织私有库。GitHub 模板生成的是独立快照。首次在版本分支运行 `make setup` 初始化工具和公司规范。若只有 `.gitmodules` 而缺失子模块指针，初始化会优先按 `.gitmodules` 中的 `submodule.docs.bootstrap` 恢复固定提交，没有该值时从官方主线恢复指针，并只暂存该路径。先检查 `git diff --cached --submodule=log`，再提交恢复项。新仓库单独配置 PR、必需检查和审批，平台设置不会随模板复制。

旧版将整个 `docs` 当作子模块。升级前确认项目和子模块的本地修改、分支、未跟踪文件均已妥善保存。推荐在新目录克隆新版、执行 `make setup`，再逐项迁入项目文档，保留旧目录供比对。不要把原子模块的 Git 元数据复制进新目录。旧版迁移需要同时修改 Git 路径、上游地址、CI 和范围规则。遇到旧检出或本地修改时，同步工具会停下。

## 规范更新

| 操作 | 结果 |
| --- | --- |
| `make docs-init` | 初始化或检出父仓库索引锁定的子模块版本 |
| `make docs-latest` | 更新到包含锁定提交的 `unifyx-docs/main`，无法快进时保留锁定版本，不自动暂存、提交或推送 |
| `make sync` | 快进当前有跟踪关系的分支，再取最新规范。首次推送前可只运行上一条 |
| `make follow-docs` | 可选。审阅 `.githooks/` 后启用本库 `git sync`、自动刷新、提交和推送前检查。存在其他钩子配置时先停下核对 |
| `make docs-pinned` | 回到当前索引的指针。如果已经暂存了新指针，先核对暂存差异 |
| `make forms` | 重新生成两份 Issue 与一份 PR，覆盖这三份输出。先检查工作区，定制应改生成逻辑或扩展清单 |

普通 `git pull` 只有实际执行合并或快进时才触发已安装的 `post-merge`。主仓库已最新、采用 rebase 或只执行 fetch 时，使用 `git sync` 或 `make docs-latest`。新克隆不会自动启用钩子。若本机从未配置这两个键且由 `make follow-docs` 新建，停用时只撤销本库 `core.hooksPath` 和 `alias.sync` 的相应值。

在目标版本分支更新规范。核对 `git diff --submodule=log -- docs/unifyx-docs` 和许可证差异，发布新版模板时将 `.gitmodules` 中的 `submodule.docs.bootstrap` 同步为已验证的 Git 子模块 SHA，按需执行 `make forms`，运行检查后仅暂存需要采用的指针和表单。CI 使用提交的指针。Dependabot 每日检查子模块更新，采纳的变更随版本 PR 合入。若规范变更引起表单漂移，需同步生成物再通过检查。子模块存在本地修改或额外文件时脚本停止，先自行保护内容。

## 继承和升级

`unifyx-template-erp` 保留 `unifyx-template` 的 Git 祖先。在干净的 ERP 版本分支上核对通用模板的增量。如果新增提交的版本与目标分支一致，可用 `git merge --no-ff --no-commit FETCH_HEAD` 检查差异。跨版本移植时按目标版本重新提交所需变更。保留 ERP 配置，重建表单并运行全套检查。无共同祖先时停止。不要强行合并无关历史。

```sh
git fetch git@github.com:Unifyx-Technology/unifyx-template.git main
git merge-base HEAD FETCH_HEAD
# 确认共同祖先和待合入变更后再合并
```

项目创建时记录来源仓库、模板提交号和 `git submodule status docs/unifyx-docs`。通用框架升级随目标版本的 PR 提交，按差异移植，不自动覆盖项目改动。

## 协作开发者

[Unifyx Technology](https://github.com/Unifyx-Technology) 维护本模板。[开发人员名单](README.md#模板开发人员)列出负责人和 AI 协作开发者。从模板创建新项目时，按实际贡献更新项目名单，保留原模板来源。

按实际贡献记录作者。共同开发时，在提交正文末尾空一行，按[共同作者格式](https://docs.github.com/en/pull-requests/how-tos/commit-changes/creating-a-commit-with-multiple-authors)为每位共同作者各写一行。主作者无需重复署名。Codex 作为共同作者时使用以下尾注。

```text
Co-authored-by: Codex <noreply@openai.com>
```

PR 说明各自完成的工作。合并时核对最终提交的署名，避免遗漏或重复。署名只记录贡献，不授予访问、审批或合并权限。
