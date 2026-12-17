# 为什么采用这些约定

公司规则以 [unifyx-docs](unifyx-docs/公司研发与交付规范.md) 为准。下列资料提供实现思路，各工具权限设置仍由项目负责人核实。

| 设计 | 参考与采用方式 |
| --- | --- |
| 入口短、规则可执行 | [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) 提倡把代码库知识变成可导航的上下文。这里用 AGENTS 索引、组件检查和真实临时 Git 仓库测试 |
| 需求驱动实现 | [GitHub Spec Kit](https://github.com/github/spec-kit) 将规格、计划、任务与实现关联。保留一个 Issue 和同一份任务单，正式审批留在 Lark |
| 多客户端协作 | [腾讯 CodeBuddy 规则](https://www.codebuddy.cn/docs/ide/User-guide/Rules) 说明 AGENTS 的读取顺序。仓库只维护一个通用入口，其他客户端文件仅指路 |
| 授权独立于提示词 | [Google Gemini CLI Policy Engine](https://geminicli.com/docs/reference/policy-engine/) 区分放行、询问和拒绝策略。组织应在受信的用户或管理员环境配置策略并验证生效。不要把仓库提示当成沙箱 |
| 子模块更新 | [Git 子模块](https://git-scm.com/docs/git-submodule) 区分记录的提交与远端跟踪分支。[Git 钩子](https://git-scm.com/docs/githooks)只在特定事件运行，另提供独立刷新命令 |
| 模板实例化 | [GitHub 模板说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template) 与[社区的子模块案例](https://github.com/orgs/community/discussions/22244)提示新仓库需要核对实际 gitlink，初始化支持补建 |
| 合并控制 | [GitHub 保护分支](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)取决于仓库可见性及方案，平台无法强制时人工核对并记录 |
| 许可 | [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0.html) 规定再分发和归属要求。公司通过仓库权限和受限资料隔离管理保密范围 |
