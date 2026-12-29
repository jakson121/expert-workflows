# Expert Workflows

**中文** · [English](README.en.md) · [下载 3.1.0](https://github.com/jakson121/expert-workflows/releases/download/v3.1.0/expert-workflows-3.1.0.zip) · [更新记录](CHANGELOG.md)

给 Codex 的三个 Skill。动手前先看这次任务怎样才算做好。你可以直接采用，也可以只改最在意的那一项。

![狐狸用通用工作流执行任务，河狸用多 Agent 任务书做规划，两个入口都可以请中间的猫头鹰核对质量。](assets/workflows.webp)

<details>
<summary>展开流程图，看看哪些步骤可以跳过</summary>

![两条路线共用五项验收标准。只有通用工作流可以选择 C。任务书只验文稿，交付后停止。](assets/flow.zh.png)

</details>

## 从哪个入口开始

**把任务做完** · [`$universal-workflow`](skills/universal-workflow/SKILL.md)<br>
成果和检查结果。可选 A 采用、B 自定义、C 跳过正式验收。

**先给团队写任务书** · [`$multi-agent-brief`](skills/multi-agent-brief/SKILL.md)<br>
一份可交接的任务书。仅 A 或 B，验收文稿后停止，不派发实施任务。

**单独定标准或检查成果** · [`$expert-acceptance`](skills/expert-acceptance/SKILL.md)<br>
五项标准、审查意见或复验结论。只要预览时不打分。

## 安装

**最简单的方式**是把这句话发给能访问 GitHub 和本机文件的 Codex。

```text
请从 https://github.com/jakson121/expert-workflows 下载 v3.1.0，查看 install.py 后执行安装和 --check。保留本机已有的定制内容，最后报告可用的入口。
```

也可以[下载 ZIP](https://github.com/jakson121/expert-workflows/releases/download/v3.1.0/expert-workflows-3.1.0.zip)，解压后在 `install.py` 所在目录运行。需要 Python 3.10 或更新版本，无需安装第三方库。

```shell
python install.py
python install.py --check
```

Windows 也可使用 `py`，macOS 或 Linux 可使用 `python3`。安装器离线运行，默认放在 [Codex 用户技能目录](https://learn.chatgpt.com/docs/build-skills) `~/.agents/skills/`。已有的 `grilling` 会保留。安装后新建对话，输入 `$` 查看入口。若列表没有刷新，重启 Codex。

<details>
<summary>预览安装、手动复制或排查同名冲突</summary>

- `python install.py --dry-run` 只显示计划。`--check` 核对文件和版本，实际调用还要在 Codex 中试一次。
- 手动安装时将 [skills](skills) 下三个文件夹和缺少的 [grilling](dependencies/grilling) 分别复制到用户技能目录，每个文件夹内直接包含 `SKILL.md`。把[原许可](dependencies/grilling-LICENSE.txt)放在复制的 `grilling` 文件夹中。
- 安装器检查 `~/.agents/skills` 和 `~/.codex/skills`，另有 `CODEX_HOME` 时也检查其 `skills`。同名冲突、版本混用或本地修改会暂停写入。先把需要保留的目录备份到技能搜索范围外，核对修改后再合并。
- 只读试用可以直接贴入下方第一条，看看是否先出现五项预览。

</details>

## 试一次

下面三条分别发送即可。用自己的材料替换例子。

```text
$universal-workflow 三次测温误差为 +2、−4、+3 ℃。帮我用一段话讲清平均绝对误差与平均偏差的区别。
```

```text
$multi-agent-brief 给两位助教写一份分班成绩统计任务书。缺考不计入人数，零分要算，源表只读。
```

```text
$expert-acceptance 先给这份报告拟五项验收标准，展开最重要的一项。先不评分，不改原稿。
```

## 工作流怎样衔接

1. **问清需求。** 通用工作流按需访谈。任务书先用 Grill Me 确认目标、约束和失败样例。
2. **预览标准。** 两个入口共用专家验收。主 Agent 先检查标准能否发现错误，再用五行展示重点、分值和达标结果。可随时要求展开某一项。
3. **选择或修改。** 回复 `A` 采用。回复 `B，分母复核提高到 40 分，其他项帮我平衡`，只看变化，确认后继续。任务书会把修改与方案边界一起确认。通用任务另可选 `C`，提前说“跳过验收”就直接做基本检查。
4. **核实结果。** 正式验收需实得至少 95/100，关键要求全部核实且无未解决的重要问题。证据不足时标为“尚未验证”。任务书把未来子任务和整体验收写进文档，本轮只给文稿评分。

例如，两个助教都漏掉一名零分学生，两张表仍会相符。验收时要从原始名单重新数人，才能发现这个错误。

## 后续更新

优先从[本项目 Releases](https://github.com/jakson121/expert-workflows/releases) 下载新版。在新版目录执行以下命令，或使用 Git 拉取后再运行。

```shell
python install.py --update --dry-run
python install.py --update
python install.py --check
```

只更新本安装器管理且未修改的三个 Skill，旧版保存在 `~/.expert-workflows/backups/`。手动安装的副本请自行比对。外部技能跟随各自项目更新。随包的访谈技能已有副本时不会被自动替换。

## 来源、版本与致谢

感谢下列作者。版本指本项目核对过的上游快照。点击项目名可找最新版，点击版本可查当时的源码。

Matt Pocock · [Skills](https://github.com/mattpocock/skills) · [v1.3.2 · 688f28b](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194)<br>
随包附原版 `grilling` 及 [MIT 许可](dependencies/grilling-LICENSE.txt)。`grill-me` 为可选入口。`code-review` 可按需调用，并参考 `to-tickets` 的依赖组织。

Jesse Vincent · [Superpowers](https://github.com/obra/superpowers) · [v7.1.0 · 522986d](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195)<br>
可按需调用 `verification-before-completion`。参考子任务复核、计划检查、反例测试和审查意见核实方法。

Garry Tan · [gstack](https://github.com/garrytan/gstack) · [v1.113.1.0 · 919b0d5](https://github.com/garrytan/gstack/tree/919b0d549f12725ac7c5fcc0931e1345308a1f46)<br>
软件任务按需使用 `autoplan`、`plan-eng-review`、`review`、`qa` 等模块。参考 `eval-plan` 检查评分办法。

[逐项来源、更新入口与许可说明](SOURCES.md) · [软件任务的可选技能](skills/universal-workflow/references/software.md)

只有 `grilling` 随包分发。无需安装其余整套项目。原创插图由 OpenAI 图像生成工具绘制。本项目未为其余原创内容指定开源许可。
