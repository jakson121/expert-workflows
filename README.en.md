# Expert Workflows

[中文](README.md) · **English** · [Download 3.1.0](https://github.com/jakson121/expert-workflows/releases/download/v3.1.0/expert-workflows-3.1.0.zip) · [Changes](CHANGELOG.md)

Three skills for Codex. See what success looks like before work begins. Accept the proposed criteria, or change just the part you care about.

![A fox carries out the work, a beaver plans it, and an owl between them checks quality for both workflows.](assets/workflows.webp)

<details>
<summary>Show the workflow diagram and optional steps</summary>

![Both paths use five shared criteria. Only the task workflow offers C. The brief workflow ends after checking the document.](assets/flow.en.png)

</details>

## Choose an entry point

**Finish a task** · [`$universal-workflow`](skills/universal-workflow/SKILL.md)<br>
A deliverable and checks. Choose A to accept, B to customize, or C for basic checks.

**Plan work for a team** · [`$multi-agent-brief`](skills/multi-agent-brief/SKILL.md)<br>
A handoff document. Choose A or B. The skill checks the brief and stops before implementation.

**Design criteria or evaluate existing work** · [`$expert-acceptance`](skills/expert-acceptance/SKILL.md)<br>
A rubric, review, or recheck. A preview alone carries no score.

## Install

**Ask Codex** if it can access GitHub and your local files.

```text
Download v3.1.0 from https://github.com/jakson121/expert-workflows. Inspect install.py, install the skills and run --check. Preserve my customizations and list the available entry points.
```

Or [download the ZIP](https://github.com/jakson121/expert-workflows/releases/download/v3.1.0/expert-workflows-3.1.0.zip), extract it and run these commands from the folder containing `install.py`. Use Python 3.10 or later. No third-party packages are needed.

```shell
python install.py
python install.py --check
```

On Windows you can also use `py`. On macOS or Linux try `python3`. The installer works offline and targets the [Codex user skills directory](https://learn.chatgpt.com/docs/build-skills) at `~/.agents/skills/`. It keeps any existing `grilling` installation. Start a new conversation and type `$` to find the skills. Restart Codex if the list has not refreshed.

<details>
<summary>Preview, install by hand, or resolve duplicate names</summary>

- `python install.py --dry-run` shows the plan. `--check` compares files and versions. Try a prompt below to check the behavior in Codex.
- To install manually, copy the three folders inside [skills](skills) and, if missing, [grilling](dependencies/grilling) into the user skills directory. Each folder should contain its own `SKILL.md`. Keep the [original license](dependencies/grilling-LICENSE.txt) in the copied `grilling` folder.
- The installer checks `~/.agents/skills` and `~/.codex/skills` as well as the `skills` directory under a custom `CODEX_HOME`. It stops on conflicts, mixed bundle versions or edited workflow files. Back up any customized folders outside the search path and merge your edits manually.
- To try a read-only task, send the first example below and look for the five proposed criteria.

</details>

## Try a prompt

Send these examples separately. The skill files are written in Chinese. You can request replies in English.

```text
$universal-workflow My three temperature errors are +2, −4, and +3 °C. In one paragraph, explain how mean absolute error differs from mean signed error. Reply in English.
```

```text
$multi-agent-brief Write a brief for two teaching assistants to calculate class averages. Count zeros, exclude absences, and leave the source read-only.
```

```text
$expert-acceptance Propose five criteria for this report. Expand the most important one. Leave the report unchanged and do not score it yet.
```

## How the skills work together

1. **Clarify.** The general workflow uses an interview when needed. The brief starts with Grill Me to confirm goals, constraints, and failure cases.
2. **Preview.** Both workflows share the acceptance skill. The lead agent tests the rubric against a counterexample, then shows five short lines with weights and observable outcomes. Ask to expand any one of them.
3. **Choose.** Reply `A` to accept. With `B, give the denominator check 40 points and rebalance the rest`, review just the changes before proceeding. The brief combines that confirmation with approval of the plan and boundaries. Only the general workflow offers `C`. Request basic checks up front to skip the preview.
4. **Verify.** Formal acceptance requires at least 95/100, verified critical requirements, and no unresolved critical or important issues. Missing evidence means the result is unverified. A brief contains future task and integration checks. Only the document is scored during planning.

For example, two assistants can produce matching tables while both omit a student who scored zero. Recounting from the source roster catches the shared error.

## Updates

Get the new bundle from [Releases](https://github.com/jakson121/expert-workflows/releases) or update your Git checkout. Run these commands in the updated folder.

```shell
python install.py --update --dry-run
python install.py --update
python install.py --check
```

Only unmodified workflow folders managed by this installer are upgraded. Previous versions go into `~/.expert-workflows/backups/`. Compare manual installations yourself. Follow the upstream projects for external skills. An existing interview skill is always preserved.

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
