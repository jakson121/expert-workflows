# 版本记录 · Changelog

## 1.1 · 2027-01-01 (UTC+8)

- **独立验收**　正式验收由未参与制作的新 Agent 对照原始要求实测，有权否决。主 Agent 核验派发、终报和交付版本。缺少独立证据时无法通过，修改后重新派验。
- **Grill Me 触发**　通用工作流和多 Agent 任务书先调用原版 `grilling`，再确定验收标准。已选验收方式也会核对需求。已确认且没有变化的内容沿用，执行中遇到新的关键取舍再问。安装器会拦下缺少名称、描述或正文的已有访谈文件，保留原件。
- **Independent review**　A fresh agent tests the exact deliverable against the original requirements and can veto it. The lead checks the assignment, final report and version. Missing independent evidence blocks approval. Revisions need a new review.
- **Grill Me**　Both workflow entry points now call `grilling` before setting criteria, even with a preselected review mode. They reuse confirmed decisions and reopen questions when new decisions affect the result. The installer stops if an existing interview file lacks a name, description or instructions, leaving it untouched.

[升级到 v1.1](README.md#升级) · [Upgrade to v1.1](README.en.md#upgrading) · [试用场景](tests/handoff.md)

## 1.0.0 · 2026-12-30

Expert Workflows 首个正式版。三个 Skill 共用同一版本号。

- **通用工作流**适合绝大部分任务。预览验收标准后，可以直接采用、自定义或跳过正式验收。
- **多 Agent 任务书**为复杂且可拆分的任务明确分工、依赖和验收标准。只要求规划时，交付任务书后即停止。收到执行指令后，通用工作流可沿用已确认的方案。
- **专家质量验收**可单独复核已有成果。主 Agent 对照原始要求检查证据，并验证各部分整合后的结果。

[安装](README.md#安装) · [从测试版升级](README.md#升级) · [来源与版本](SOURCES.md)

### English

This is the first stable release of Expert Workflows. All three skills share one version number.

- **Universal Workflow** handles most tasks. Preview the criteria, then accept them, customize them or skip formal review.
- **Multi-Agent Brief** defines responsibilities, dependencies and acceptance criteria for complex work. A planning request ends with the brief. When you request execution, Universal Workflow can pick up the agreed plan.
- **Expert Acceptance** can review existing work independently. The lead agent checks evidence against the original requirements and tests the integrated result.

[Installation](README.en.md#installation) · [Upgrading from a test build](README.en.md#upgrading) · [Sources and versions](SOURCES.md)
