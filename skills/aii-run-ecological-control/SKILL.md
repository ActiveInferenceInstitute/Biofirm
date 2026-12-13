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

The retained `ecological-control` receipt pairs one passing notebook test with the CPU simulation at seed 7. It records 10 transitions and 11 states indexed from 0 to 10. The three initial values are 50.0 in model units, and the recorded terminal values are approximately 46.9638 for biodiversity, 48.3035 for soil moisture, and 47.0691 for water quality. These endpoint values describe the packaged simulation.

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
