<!-- Adapted from Unifyx docs (Apache-2.0). Edit tools/forms.py and run make forms. -->
<!-- 复制到目标仓库的 .github/pull_request_template.md。 -->

## 变更说明

<!-- 说明改了什么以及为什么改。 -->

## 关联 Issue

<!-- 如有关联，填写 #编号或 Issue 链接。合并至默认分支时需自动关闭同仓库 Issue，可填 Closes #123。 -->

## 验证方式与结果

<!-- 列出实际执行的命令或手动验证步骤、各项结果及未覆盖项。适用时附流水线或测试记录链接。 -->

## 审阅补充（适用时）

<!-- 可附截图、录屏或需要审阅者留意的内容。AI 实质参与实现时，简述使用环节和涉及范围。 -->

<!-- 模板参考
https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository
https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue
https://github.com/github/docs/blob/main/.github/PULL_REQUEST_TEMPLATE.md
https://github.com/kubernetes/kubernetes/blob/master/.github/PULL_REQUEST_TEMPLATE.md
https://github.com/facebook/react/blob/main/.github/PULL_REQUEST_TEMPLATE.md
-->

## 合入前核对

- [ ] 关联 Issue、REQ / AC 与适用的 Lark 版本，说明影响和发布顺序。
- [ ] 已检查完整差异、AI 修改范围、实际结果和未覆盖风险。
- [ ] 跨仓兼容、数据迁移、恢复与对账已核对，或附不适用原因。
- [ ] 合并人核验最新 PR 三项检查和非作者批准后再合入。

## 任务边界

把已核对的任务单粘贴为唯一的 toml 代码块，格式见 examples/task.toml。不得粘贴凭据、客户原始数据或敏感链接。

## ERP 影响（无影响时写明依据）

- [ ] 说明公司、货主、角色和审批边界，给出一条拒绝场景。
- [ ] 列出单据状态、库存及金额前后值，核对重试、并发与冲销。
- [ ] 涉及集成或迁移时附对账方式、停止阈值、回退与恢复证据。
- [ ] 涉及业务 AI 时说明谁确认、何时失效、服务端复核及人工接管方式。
