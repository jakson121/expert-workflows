# Expert Workflows

**简体中文** · [English](README.en.md)　|　[下载 v1.0.0](https://github.com/jakson121/expert-workflows/releases/download/v1.0.0/expert-workflows-1.0.0.zip) · [安装](#安装) · [使用示例](#使用示例) · [升级](#升级) · [更新记录](CHANGELOG.md)

为 Codex 提供三个可独立调用的 Skill。直接执行任务、规划多 Agent 分工，或对已有成果进行独立验收。

![狐狸负责执行，河狸规划分工，猫头鹰检查交付质量。](assets/workflows.webp)

| 适用场景 | Skill | 交付内容 |
| --- | --- | --- |
| 绝大部分任务 | [通用工作流](skills/universal-workflow/SKILL.md) | 完成任务，交付成果和检查结果 |
| 复杂且可拆分的任务 | [多 Agent 任务书](skills/multi-agent-brief/SKILL.md) | 明确分工、依赖、交接方式和验收标准 |
| 需要检查已有成果 | [专家质量验收](skills/expert-acceptance/SKILL.md) | 按原始要求复核，给出证据、问题与结论 |

## 安装

**环境要求**　Codex 和 Python 3.10 或更高版本。安装脚本离线运行，仅使用 Python 标准库。已安装旧版的用户请直接查看[升级](#升级)。

### 1. 下载并解压

下载 [expert-workflows-1.0.0.zip](https://github.com/jakson121/expert-workflows/releases/download/v1.0.0/expert-workflows-1.0.0.zip)，解压后进入包含 `install.py` 的目录，在该目录打开终端。

### 2. 安装并检查

按操作系统选择一组命令。第一条安装，第二条核对本机文件与当前版本。

**Windows · PowerShell**

```powershell
py -3 .\install.py
py -3 .\install.py --check
```

**macOS / Linux · Terminal**

```sh
python3 ./install.py
python3 ./install.py --check
```

检查输出应包含 `Expert Workflows 1.0.0`，并以 `Verification complete.` 结束。默认安装到当前用户的 `~/.agents/skills/`，保留已有的 `grilling`。

### 3. 在 Codex 中验证

新建对话，输入 `$` 选择 `universal-workflow`，发送以下示例。

```text
$universal-workflow 跳过正式验收，计算 +2、−4、+3 ℃ 的平均绝对误差。
```

预期结果为 **3 ℃**。若列表尚未刷新，重启 Codex 后重试。更多信息见 [Codex 技能发现规则](https://developers.openai.com/codex/skills/)。

<details>
<summary>校验下载文件、预览安装或手动安装</summary>

- **校验下载**　将 [SHA-256 校验文件](https://github.com/jakson121/expert-workflows/releases/download/v1.0.0/expert-workflows-1.0.0.zip.sha256) 与 ZIP 放在同一目录。Windows 可用 `Get-FileHash .\expert-workflows-1.0.0.zip -Algorithm SHA256`，macOS 可用 `shasum -a 256 expert-workflows-1.0.0.zip`，Linux 可用 `sha256sum expert-workflows-1.0.0.zip`。将输出与校验文件中的摘要比对。
- **预览安装**　在第 2 步的安装命令末尾加 `--dry-run`，只查看计划，不写入文件。
- **手动安装**　将 [skills](skills) 下的三个文件夹分别复制到 `~/.agents/skills/`，确保每个文件夹直接包含 `SKILL.md`。若缺少 `grilling`，将 [dependencies/grilling](dependencies/grilling) 复制到同级，再把[上游许可](dependencies/grilling-LICENSE.txt)放入该文件夹并命名为 `LICENSE`。手动安装的副本需手动更新。

</details>

## 使用示例

**直接执行**　未指定验收方式时，先预览 5 项标准，再选 A 采用、B 自定义或 C 跳过正式验收。选择 C 仍保留基本检查。

```text
$universal-workflow 对比这三组仿真结果，整理成一页组会报告。
```

**仅编写任务书**　确认需求、方案和边界后交付文稿。任务书支持 A 或 B，始终验收文稿。此时不会派发实施任务。

```text
$multi-agent-brief 为参数核对、结果绘图和报告撰写安排分工，列出每项交付物和验收办法。
```

**单独审查**　对照原始材料检查已有成果，也可以只制定标准或复验修订稿。

```text
$expert-acceptance 对照原始工况表，复核报告中的数字和结论。列出依据，保留原稿。
```

## 两个 Skill 怎样联动

![通用工作流可以接手多 Agent 任务书。已确认的需求、分工和验收标准直接沿用。](assets/flow.zh.png)

**一次安排规划和执行**　可以在开头写明执行条件。方案确认、任务书验收合格后，通用工作流接手并组织协作。

```text
$universal-workflow 请先用 $multi-agent-brief 规划三组仿真的参数核对、绘图和报告撰写。方案确认后，组织多个 Agent 按任务书执行，交付一页组会报告。
```

**接手已有任务书**　新对话中附上任务书和必要材料，指定版本。已确定的需求、分工和验收权重直接沿用，只补充缺失或有变化的部分。

```text
$universal-workflow 请按附件《仿真报告-多Agent任务书.md》v2 组织多个 Agent 执行，交付整合后的报告。
```

多 Agent 执行需要当前环境支持分派。主 Agent 会独立核对整合成果。例如，各自生成的统计表可能同时漏掉零分学生，回到原始名单重新计数才能发现问题。

<details>
<summary>验收规则与自定义权重</summary>

- 新任务先澄清需求。主 Agent 根据任务拟定 5 项标准，检查反例后展示检查项、分值和通过条件。
- 回复 `B，把数据复核调到 40 分，其余权重相应调整`，即可查看变更。确认后，后续执行和复验沿用同一版标准。
- 正式验收至少达到 95/100，满足全部关键要求，且无未解决的致命或重要问题，才算通过。没有明确失败但缺少关键证据时，标为“尚未验证”。
- [用三行数据试验任务交接、改权重和异常处理](tests/handoff.md)

</details>

## 升级

如果安装过早期测试版，即使它的版本号更大，也可以按以下步骤更新到 1.0.0。安装器会比对文件内容。

从 [Releases](https://github.com/jakson121/expert-workflows/releases) 下载并解压新版本。在**新版** `install.py` 所在目录，先预览改动，确认范围后执行更新并检查。

**Windows · PowerShell**

```powershell
py -3 .\install.py --update --dry-run
py -3 .\install.py --update
py -3 .\install.py --check
```

**macOS / Linux · Terminal**

```sh
python3 ./install.py --update --dry-run
python3 ./install.py --update
python3 ./install.py --check
```

安装器只替换由它安装且未被本地修改的副本。旧文件保存在 `~/.expert-workflows/backups/`。已有的 `grilling` 不会自动更新，更新入口见[来源与版本](SOURCES.md)。

## 常见问题

| 现象 | 处理方法 |
| --- | --- |
| Windows 找不到 `py` | 运行 `python --version`。如版本不低于 3.10，将命令中的 `py -3` 换为 `python`。 |
| `Duplicate` 或列表中出现同名 Skill | 检查 `~/.agents/skills/`、`~/.codex/skills/`、自定义 `CODEX_HOME` 和项目内的 `.agents/skills/`。把多余副本备份到搜索目录之外。 |
| `Different files` 或 `Unmanaged or edited` | 查看冲突路径。由安装器安装的旧版按上方步骤升级。手动安装或改动过的文件请先备份并逐项合并。 |
| `Package mismatch` | 重新下载完整 ZIP，解压到新目录，避免混用不同版本的文件。 |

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
