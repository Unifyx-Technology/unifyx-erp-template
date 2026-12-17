# Unifyx 通用工程模板

用于网站、移动端、服务、数据任务和 AI 应用。先交付一条可验收的用户流程，再按需要拆分组件。应用语言和部署方式由项目选择。

## 开始使用

点击 **Use this template** 创建项目，克隆后在根目录执行。需要 Git 2.42+、GNU Make、Python 3.13。

```sh
git switch -c chore/adopt-template
make setup
make check
```

1. 在 [项目文档](docs/README.md) 记录目标、关键路径和失败后的恢复方式。[架构指南](docs/architecture.md) 提供十类场景的验收示例。
2. 在 [unifyx.toml](unifyx.toml) 切换到 `project`，为每个组件登记负责人和实际的 lint、build、test 入口。
3. 将[任务单](examples/task.toml)复制到仓库外，按 [AGENTS.md](AGENTS.md) 限定 AI 的改动范围。短分支通过检查后发起 PR。

`docs/` 归项目使用，只有 `docs/unifyx-docs/` 是公司规范子模块。`make sync` 刷新本地规范，CI 使用提交中锁定的版本。

[协作与升级](CONTRIBUTING.md) · [安全报告](SECURITY.md) · [设计参考](docs/references.md) · [Apache-2.0](LICENSE)
