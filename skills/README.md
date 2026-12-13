# Active Inference Skills for Biofirm

Use this portable bundle to choose a procedure and record what its result supports.

| Skill | Observable output | Role |
| --- | --- | --- |
| [Run a discrete perception model](aii-discrete-perception/SKILL.md) | Hand-calculated prior-times-likelihood update | Prerequisite |
| [Reproduce a research artifact](aii-reproduce-artifact/SKILL.md) | Artifact comparison and source-bound run record | Task skill |
| [Run a seeded ecological control walkthrough](aii-run-ecological-control/SKILL.md) | A short trajectory with simulation step and record counts | Task skill |
| [Run a spatial active inference example](aii-run-spatial-inference/SKILL.md) | H3 cell record with beliefs and proposed action | Task skill |
| [Trace a research claim to its evidence](aii-trace-research-claim/SKILL.md) | Versioned source-to-claim evidence trail | Prerequisite |

## Choose a workflow

- [biofirm-synthetic-notebook](https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/tests/test_notebook.py) uses `local`. Catalogue status `pass`. Recorded run IDs `ecological-control`.
- [repo-881414123](https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/docs/guides/notebooks/README.md) uses `unspecified runtime`. Catalogue status `reference`. Documentary route.

The source links identify reviewed procedures. Check the runtime, input and revision listed by the route before using a retained check as evidence. Record a new observation separately.

## Install or refresh

Use the [pinned Active Inference Skills source](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/a51b4323f4aab07011948cb223203b9410a256e5) with Python 3.14 or 3.15. Set the source and destination to your checkouts. Review the dry run before installing in a project.

```sh
skills_source=/path/to/aii-active-inference-skills
project=/path/to/agent-project
test "$(git -C "$skills_source" rev-parse HEAD)" = "a51b4323f4aab07011948cb223203b9410a256e5" && \
PYTHONPATH="$skills_source/src" python3.14 -m aii_skills export \
  --target codex --out "$project" --repository ActiveInferenceInstitute/Biofirm --dry-run
```

For Claude Code use `--target claude`. For Markdown that can be read without agent discovery use `--target portable`. An existing managed installation can be upgraded after inspecting conflicts. A fresh export to an empty staging directory gives an independent copy for comparison.

The [selection receipt](repository-selection.json) records the host baseline, source revision, closure and route evidence. The [install manifest](.aii-skills-install.json) maps files to SHA-256 hashes. Each skill directory carries its own license and notices.
