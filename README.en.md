# Expert Workflows

[简体中文](README.md) · **English**　|　[Download v1.0.0](https://github.com/jakson121/expert-workflows/releases/download/v1.0.0/expert-workflows-1.0.0.zip) · [Installation](#installation) · [Usage](#usage) · [Upgrading](#upgrading) · [Changelog](CHANGELOG.md)

Three skills for Codex. Complete a task, plan work across multiple agents, or independently review a deliverable.

![A fox carries out the work, a beaver plans it, and an owl checks the result.](assets/workflows.webp)

| Use case | Skill | What you get |
| --- | --- | --- |
| Most tasks | [Universal Workflow](skills/universal-workflow/SKILL.md) | A finished deliverable and verification results |
| Complex work split into separate tasks | [Multi-Agent Brief](skills/multi-agent-brief/SKILL.md) | A plan with responsibilities, dependencies, handoffs and acceptance criteria |
| Reviewing existing work | [Expert Acceptance](skills/expert-acceptance/SKILL.md) | Findings, evidence and a verdict against the original requirements |

## Installation

**Requirements**　Codex and Python 3.10 or later. The installer runs offline using only the Python standard library. For an existing installation, see [Upgrading](#upgrading).

### 1. Download and extract

Download [expert-workflows-1.0.0.zip](https://github.com/jakson121/expert-workflows/releases/download/v1.0.0/expert-workflows-1.0.0.zip). Extract it and open a terminal in the directory containing `install.py`.

### 2. Install and check

Run the pair of commands for your platform. The first installs the skills. The second compares the installed files with the bundle.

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

The check should print `Expert Workflows 1.0.0` and end with `Verification complete.` The default destination is `~/.agents/skills/` for the current user. The installer keeps any existing copy of `grilling`.

### 3. Verify in Codex

Open a new conversation, type `$`, select `universal-workflow` and try the following prompt.

```text
$universal-workflow Skip formal scoring. Calculate the mean absolute error for +2, −4 and +3 °C.
```

The expected answer is **3 °C**. If the skills do not appear, restart Codex and try again. See [how Codex discovers skills](https://developers.openai.com/codex/skills/).

<details>
<summary>Verify the download, preview changes or install manually</summary>

- **Check the archive**　Download the [SHA-256 checksum](https://github.com/jakson121/expert-workflows/releases/download/v1.0.0/expert-workflows-1.0.0.zip.sha256) alongside the ZIP. Run `Get-FileHash .\expert-workflows-1.0.0.zip -Algorithm SHA256` on Windows, `shasum -a 256 expert-workflows-1.0.0.zip` on macOS, or `sha256sum expert-workflows-1.0.0.zip` on Linux. Compare the result with the downloaded checksum.
- **Preview changes**　Append `--dry-run` to the installation command in step 2 to see the plan without writing files.
- **Manual setup**　Copy the three folders inside [skills](skills) into `~/.agents/skills/`. Each folder must contain its own `SKILL.md`. If `grilling` is missing, copy [dependencies/grilling](dependencies/grilling) alongside the other skills and put the [upstream license](dependencies/grilling-LICENSE.txt) in that folder as `LICENSE`. Maintain manual copies by hand.

</details>

## Usage

The skill files are written in Chinese. You can request replies in English.

**Complete a task**　By default, review five proposed criteria and choose A to accept, B to customize or C to skip formal scoring. Basic checks still run under C.

```text
$universal-workflow Compare the results of these three simulations and prepare a one-page lab report.
```

**Write a brief only**　Confirm the requirements, approach and scope. The brief supports A or B. It is always checked, and a planning-only request stops at the document.

```text
$multi-agent-brief Plan input checks, plotting and report writing. Specify each deliverable and how to verify it.
```

**Review an existing result**　Check a deliverable against the source material, define criteria or recheck a revised version.

```text
$expert-acceptance Check the report's figures and conclusions against the original simulation inputs. Cite the evidence and leave the report unchanged.
```

## Combining the workflows

![Universal Workflow can take over a Multi-Agent Brief and reuse confirmed requirements, assignments and acceptance criteria.](assets/flow.en.png)

**Plan and execute in one request**　Specify when work should start. Once you confirm the plan and the brief passes review, Universal Workflow coordinates the agents.

```text
$universal-workflow Use $multi-agent-brief to plan input checks, plotting and writing for three simulations. Once I confirm the plan, have multiple agents carry it out and deliver a one-page lab report.
```

**Use an existing brief**　In a new conversation, attach the brief and required inputs. Identify the version to use. Only missing information or changes require follow-up. Confirmed roles and custom weights carry over.

```text
$universal-workflow Have multiple agents carry out the attached simulation-brief.md v2 and deliver the combined report.
```

Multi-agent execution requires a host that supports delegation. The lead agent independently checks the combined result. For example, two matching tables can both omit a student who scored zero. Recounting from the original roster catches that error.

<details>
<summary>Acceptance criteria and custom weights</summary>

- The lead agent clarifies the goal, drafts five criteria and tests them against a counterexample. The preview shows each check, its weight and the expected result.
- Reply `B, give data verification 40 points and rebalance the rest` to see the changes. The same agreed criteria apply to execution and rechecks.
- Passing requires at least 95/100, all critical requirements verified and no unresolved critical or important issues. If no failure is established but key evidence is missing, the result remains unverified.
- [Try the handoff, revision and error scenarios with a three-row CSV](tests/handoff.md) (Chinese).

</details>

## Upgrading

These steps also work if your test build has a higher version number than 1.0.0. The installer compares file contents.

Download and extract the new version from [Releases](https://github.com/jakson121/expert-workflows/releases). In the directory containing the **new** `install.py`, preview the changes. Review the plan before applying and checking the update.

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

Only unmodified copies managed by this installer are replaced. Previous files are backed up under `~/.expert-workflows/backups/`. Existing copies of `grilling` are preserved. See [upstream versions and update links](SOURCES.md).

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Windows cannot find `py` | Run `python --version`. If it reports Python 3.10 or later, replace `py -3` with `python`. |
| `Duplicate` or two entries with the same name | Check `~/.agents/skills/`, `~/.codex/skills/`, a custom `CODEX_HOME` and project-level `.agents/skills/`. Back up extra copies outside the search path. |
| `Different files` or `Unmanaged or edited` | Inspect the reported path. Follow the upgrade steps for managed copies. Back up and merge manual installations and local edits separately. |
| `Package mismatch` | Download the full archive again and extract it into a clean directory. Avoid mixing files from different versions. |

## Credits and versions

Thanks to the authors below. Project links lead to current upstream instructions. Version links show the exact revisions we checked.

Matt Pocock · [Skills](https://github.com/mattpocock/skills) · [v1.3.2 · 688f28b](https://github.com/mattpocock/skills/tree/688f28b1fffc493a91d0d92f4a41ec1a8a853194)<br>
Bundled `grilling` with its [MIT license](dependencies/grilling-LICENSE.txt). Optional `grill-me` alias and `code-review`. Task dependencies draw on `to-tickets`.

Jesse Vincent · [Superpowers](https://github.com/obra/superpowers) · [v7.1.0 · 522986d](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195)<br>
Optional `verification-before-completion`. Design references for task review, plan checks, counterexamples, and verifying review feedback.

Garry Tan · [gstack](https://github.com/garrytan/gstack) · [v1.113.1.0 · 919b0d5](https://github.com/garrytan/gstack/tree/919b0d549f12725ac7c5fcc0931e1345308a1f46)<br>
Optional software tools including `autoplan`, `plan-eng-review`, `review` and `qa`. Rubric design draws on `eval-plan`.

[Module credits, update links and licensing](SOURCES.md) · [Software routing guide in Chinese](skills/universal-workflow/references/software.md)

Only `grilling` is bundled. The other suites are optional. The original illustration was generated with OpenAI's image tool. No open-source license has been selected for this project's original material.
