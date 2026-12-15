# Inspect and run the seeded Biofirm notebook

```sh
uv sync --locked --extra dev
uv run --locked python -m pytest -q tests/test_notebook.py
```

1. Open the notebook and trace the configuration into the package's simulation call. Locate the random seed and the state, observation and control components defined by the model.
2. Read the returned simulation summary and records. The upstream fixture expects 10 simulation steps and 11 records including the initial state. Use a separately authorized replay if examining or modifying a new configuration.
3. Explain one transition using the actual recorded values. Identify what the agent observed, what it inferred, and which action was simulated. State the difference between the model's generated ecological quantities and empirical observations.

## Separate the notebook test from the simulation trace

The catalogue receipt `ecological-control` at `e7cf4e54e1c48da54d8c2d9fbfad44b04896a340` binds a passing notebook test and a packaged CPU run. The simulation used the configured active-inference controller, seed 7, and timesteps 0 through 10. Check both the notebook-test outcome and the count and indices of the simulation records before claiming a matched replay.

| Field | Retained value |
| --- | --- |
| Initial biodiversity, soil moisture, water quality | `50.0, 50.0, 50.0` |
| Terminal biodiversity, soil moisture, water quality | `46.9638, 48.3035, 47.0691`, rounded in model units |
| Terminal controls in the same order | `0.0, 0.0, 0.0` |

Use the terminal fields to describe the last recorded state and control. Use a separate transition trace with its observation, belief, action, and next state to explain why a policy chose a particular action. The compact receipt can support the former when the full trace cannot be inspected.

## Account for the initial row

For a horizon of 10 transitions, expect state indices 0 through 10. If the trace has just ten state rows, determine whether it omitted the initial state or stopped at step 9 before comparing terminal outcomes. Record unavailable fields explicitly and use a changed horizon as its own simulation run.

## Read a transition in causal order

Record the state at time `t`, the observation available to the controller, the action at that time where present, and the next recorded state at `t + 1`. If the fixture exposes an inferred state, place it in a separate field. A terminal row can describe a final state without a following transition. Compare controller output with the preceding cue only after checking how the trace assigns its indices.
