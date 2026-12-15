---
name: aii-run-ecological-control
description: "Execute Biofirm’s offline synthetic ecological control notebook and explain how observations, inferred state, and actions relate over a short trajectory."
---


# Run a seeded ecological control walkthrough

Choose this Biofirm path to explain one transition in a synthetic ecological model. Use the pinned notebook, packaged configuration, offline simulation and locked CPU runtime. The discrete-perception prerequisite explains how observation, inferred state, and action differ. Before starting, review the notebook source and stop if it requests credentials, sensitive location inputs, shell escapes, or an external provider.

## Procedure

1. Identify the configuration, controller, seed, horizon, units, state and observation variables, and the action set in the pinned source. Record notebook and dependency identities.
2. Run the documented notebook test in isolation when the locked dependencies are available. Check the packaged simulation separately. Keep the actual test result and a short trace rather than relying on the notebook's displayed outputs.
3. Check the record indices and counts, including the initial state. Pick one transition and record the observation or cue, inferred state if the trace exposes it, selected action, and next simulated state. If the trace omits a field, mark it unavailable.
4. Record any mismatch against the stated seed, horizon, or runtime. Treat a changed configuration as a separate replay and keep conclusions scoped to simulated quantities.

## First check

Use seed 7 and the ten-transition CPU fixture. Return the series length and one indexed transition with its preceding state, available cue, controller output, and following state. The retained trace has 11 state records, including index 0. If an initial record is absent, report the observed indices before deciding whether a transition or only a state row is missing.

## Return a record

Return the runtime, notebook and configuration identities, execution or inspection status, step and record counts, and one trace row with its timestep and units. Separate initial, terminal, observed, inferred, and control fields according to the source. A field efficacy or intervention claim requires its own observations and study design.

## Choose a reference

- [Inspect and run the seeded Biofirm notebook](references/seeded-notebook.md). Use the documented test, exact recorded counts, and trace-reading guidance.

## Inputs

- Pinned public Biofirm source, notebook, and locked development environment
- Packaged configuration and declared deterministic seed

## Expected outputs

- A short trajectory with simulation step and record counts
- An explanation of the observed input, state estimate, and control action

## Skill prerequisites

- aii-discrete-perception

## Sources

- <https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/docs/guides/notebooks/README.md>
- <https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/docs/guides/notebooks/ActInf_BioFirm_v_011.ipynb>
- <https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/tests/test_notebook.py>
- <https://github.com/ActiveInferenceInstitute/Biofirm/blob/e7cf4e54e1c48da54d8c2d9fbfad44b04896a340/docs/gate.md>
