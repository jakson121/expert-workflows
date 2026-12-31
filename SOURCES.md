# 来源与更新 · Sources and updates

版本链接定位到实际核对的提交。每个项目的第一条链接指向维护中的上游，按其当前说明更新。随包提供的第三方 Skill 只有 Matt Pocock 的 grilling。可选模块由使用者另行安装，方法参考不需要安装。

The project links lead to the maintained upstreams. Version and module links pin the reviewed commits. The only bundled third-party skill is grilling. Optional modules are separate installs. Design references require no installation.

更新本项目请查看 [Expert Workflows releases](https://github.com/jakson121/expert-workflows/releases)。已有的访谈技能不会被覆盖。若要单独升级，请先备份，按 Matt Pocock 项目的说明安装对应版本，确保只保留一份同名技能，并在新会话中检查访谈。

For this bundle use [Releases](https://github.com/jakson121/expert-workflows/releases). To update an existing interview skill independently, back it up, follow the upstream installation instructions, keep one copy of the skill, then test the interview in a new conversation.

## 安装器依赖 · [PyYAML](https://github.com/yaml/pyyaml)

[6.0.5 · 49e3d3a](https://github.com/yaml/pyyaml/tree/49e3d3a50246d84656b8670c10a5256119be9de8/lib/yaml) · [随包源码 / Reader sources](_workflow_yaml/upstream) · [MIT](_workflow_yaml/upstream/LICENSE)

安装器读取已有 `grilling/SKILL.md` 的 YAML 文件头，核对名称和描述。随包保留 PyYAML 的九个读取模块及许可原件。[本项目的读取代码](_workflow_yaml/__init__.py)只检查节点，不根据文件头构造 Python 对象。读取器不会复制到 Skill 目录。更新时需同步核对上游源码、许可和 `SHA256SUMS.txt`。

The installer reads the YAML header of an existing `grilling/SKILL.md` to check the name and description. Nine unmodified PyYAML reader modules and the MIT notice are included. The [local adapter](_workflow_yaml/__init__.py) inspects nodes without constructing Python objects from the header. These files stay in the installer directory. Recheck upstream files, the license and `SHA256SUMS.txt` together when updating.

## Matt Pocock · [mattpocock/skills](https://github.com/mattpocock/skills)

[v1.3.2](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/package.json) · [提交 / Commit 688f28b1ff](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194) · [MIT](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/LICENSE)

| 模块 · Module | 使用方式 · Use | 用途 · Purpose |
|---|---|---|
| [grilling](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/grilling/SKILL.md) | 随包原件 · Bundled verbatim | 分轮访谈与共同理解确认 / Dependency-aware interviews and final confirmation |
| [grill-me](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/productivity/grill-me/SKILL.md) | 可选 · Optional | 引导到 grilling 的入口 / Alias for grilling |
| [code-review](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/code-review/SKILL.md) | 可选 + 参考 · Optional + reference | 分别核对需求与质量 / Separate specification and quality checks |
| [to-tickets](https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/skills/engineering/to-tickets/SKILL.md) | 方法参考 · Reference | 分工与依赖清单 / Task boundaries and dependencies |

原作者的 [SKILL.md](dependencies/grilling/SKILL.md)、[界面配置](dependencies/grilling/agents/openai.yaml) 和 [MIT 许可](dependencies/grilling-LICENSE.txt) 以原样保留。安装器将许可一并复制到新装的 grilling 目录。

Both upstream files and the MIT notice are byte-for-byte copies. A fresh installation also places the license inside the installed grilling folder.

## Jesse Vincent · [obra/superpowers](https://github.com/obra/superpowers)

[v7.1.0](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/.claude-plugin/plugin.json) · [提交 / Commit 522986dabe](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195) · [MIT](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/LICENSE)

| 模块 · Module | 使用方式 · Use | 用途 · Purpose |
|---|---|---|
| [verification-before-completion](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/verification-before-completion/SKILL.md) | 可选 + 参考 · Optional + reference | 用当前版本的证据确认结果 / Verify the current output before claiming completion |
| [subagent-driven-development](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/subagent-driven-development/SKILL.md) | 方法参考 · Reference | 分任务检查与修后复验 / Task reviews and rechecks |
| [writing-plans](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans/SKILL.md) | 方法参考 · Reference | 可交接的计划和自查 / Handoff and plan review |
| [writing-skills](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md) | 方法参考 · Reference | 用反例检验技能 / Exercise the skill against failure cases |
| [receiving-code-review](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/receiving-code-review/SKILL.md) | 方法参考 · Reference | 先核实审查意见 / Validate review findings before acting |

## Garry Tan · [garrytan/gstack](https://github.com/garrytan/gstack)

[v1.113.1.0](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/VERSION) · [提交 / Commit 919b0d549f](https://github.com/garrytan/gstack/tree/919b0d549f12725ac7c5fcc0931e1345308a1f46) · [MIT](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/LICENSE)

| 模块 · Module | 使用方式 · Use | 用途 · Purpose |
|---|---|---|
| [office-hours](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/office-hours/SKILL.md) | 可选 · Optional | 澄清需求与受众 / Understand the audience |
| [plan-ceo-review](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/plan-ceo-review/SKILL.md) | 可选 · Optional | 确定范围 / Scope a release |
| [autoplan](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/autoplan/SKILL.md) | 可选 · Optional | 综合审查方案 / Cross-disciplinary plan review |
| [plan-eng-review](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/plan-eng-review/SKILL.md) | 可选 · Optional | 接口与技术方案 / Engineering design and interfaces |
| [review](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/review/SKILL.md) | 可选 · Optional | 审查代码差异 / Review a code diff |
| [qa](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/qa/SKILL.md) | 可选 + 参考 · Optional + reference | 实测及回归 / Exercise user-facing behavior and recheck fixes |
| [ship](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/ship/SKILL.md) | 可选 · Optional | 获授权后按需发布。Codex 入口可显示为 gstack-ship / Authorized release steps, also called gstack-ship in Codex |
| [eval-plan](https://github.com/garrytan/gstack/blob/919b0d549f12725ac7c5fcc0931e1345308a1f46/eval-plan/SKILL.md) | 方法参考 · Reference | 检查评判标准本身 / Test whether the criteria catch real mistakes |

## 版本边界 · Version scope

五项加权、95 分通过门槛、精简预览和两个入口的选择规则属于本项目的设计。每个上游独立发布，版本号和模块名称可能改变。

The five weighted criteria, 95-point threshold, preview and choice rules belong to Expert Workflows. Each upstream ships independently and may rename its modules.
