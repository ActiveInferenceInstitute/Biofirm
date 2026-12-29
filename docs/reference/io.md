# I/O and artifacts

Biofirm writes only complete, non-empty files. Two artifact families exist: the
deterministic **simulation result document** and the **live-research artifacts**
(JSON/Markdown pairs plus a manifest). Generated files belong under `artifacts/`
or another ignored runtime directory; authoritative source data under
`../One_Earth/` and `../Bio_Perplexity/` is input, never output.

## Atomic writes

[`../src/biofirm/io.py`](../../src/biofirm/io.py) provides the writers used
throughout the package:

- `atomic_write_text(path, value)` writes through a same-directory temporary
  file, `fsync`s it, and atomically replaces the destination. Empty or
  non-string values raise `ArtifactError`, and an empty file after writing is
  itself an error.
- `atomic_write_json(path, value)` serializes with `allow_nan=False` and calls
  `atomic_write_text`. Non-serializable or NaN values raise `ArtifactError`.

A failed write therefore leaves the previous complete version in place rather
than a truncated file.

## Simulation result document

`simulate` produces a `SimulationResult` serialized by
`SimulationResult.to_dict()` and validated by `validate_result_document()`
before `analyze` or `visualize` reads it.

`sweep` (`parameter_sweep`) and `scenarios` (`run_scenarios`) do not produce a
`SimulationResult`. `parameter_sweep` returns a list of per-seed rows, each with
`seed`, `controller`, and the `SimulationResult.summary` fields. `run_scenarios`
returns a report dict with `schema_version`, `steps`, `seeds`, `scenarios`,
`controller`, and `rows`. Neither shape is accepted by
`validate_result_document()`.

The `simulate` result has these top-level keys (exact set, no extras):

| Key | Meaning |
| --- | --- |
| `schema_version` | Currently `1`; breaking changes require a new version and migration notes. |
| `config_name` | Configuration name; must match the embedded snapshot. |
| `config_sha256` | SHA-256 of the canonical configuration snapshot. |
| `config` | The validated configuration snapshot that produced the run. |
| `controller` | The controller actually used (raw controllers report their real identity). |
| `package_version` | Biofirm version that wrote the artifact. |
| `seed` | The integer seed. |
| `summary` | `steps`, `mean_free_energy`, `final_homeostatic_error`, `total_control_effort`. |
| `records` | One transition record per contiguous timestep. |

Each record carries the exact keys `timestep`, `values`, `observations`,
`controls`, `action_ids`, `metrics`, `beliefs`, `variational_free_energy`,
`expected_free_energy`, `policy_distributions`, and `diagnostics`. Keys are
checked against the configuration's variable set, `metrics` is exactly
`homeostatic_error`, `homeostatic_score`, `control_effort`, `bounded`, and
`posterior_entropy`, and every value must be finite. Read or write this format
through `SimulationResult`/`validate_result_document` rather than by hand.

Validation checks initial values and zero initial controls, bounds transition
noise by three configured standard deviations, reconstructs clipped next-state
values, and recomputes posterior entropy from recorded beliefs. Action IDs must
match effective signed control using the `1e-12` hold threshold, including zero
and near-zero strengths. Artifact keys and schema version remain unchanged.
Retain rejected historical documents as evidence; do not rewrite them to pass.

### Expected free energy

Starting with Biofirm `2026.12.29`, the built-in active-inference controller
records expected free energy (EFE) in the same order as `policy_distributions`.
With the default uniform policy prior, lower EFE gives higher probability.
The initial record has empty policy and EFE arrays. The summary's
`mean_free_energy` averages per-record sums of variational free energy,
including the initial zeros.

Schema version `1` alone cannot identify the sign convention. The
`2026.12.16` writer at commit `a9a0969d5a0c` stored PyMDP's **negative**
EFE in `expected_free_energy`. Check `package_version`, controller and source
revision before comparing runs. For a confirmed affected run, negate only
that field in a derived analysis and retain the original artifact. Validation
checks the structure and finite values without converting historical records.

### Example

```bash
biofirm simulate --steps 25 --seed 11 --controller active-inference --output run.json
biofirm analyze --input run.json
biofirm visualize --input run.json --output artifacts/trajectory.png
```

## Live-research artifacts

`biofirm research --live` writes, per region/persona, a JSON document and its
rendered Markdown companion, plus a manifest that records integrity hashes.
Each artifact records the request hash, prompt version, source hash, a
provider-cost estimate, a human review state, and structured findings extracted
verbatim from the provider response (with hedge-aware confidence).

Each complete JSON/Markdown pair is hashed and checkpointed to the manifest
before another provider job starts. A later provider or rendering failure
therefore leaves already committed pairs resumable; an incomplete pair is not a
completed manifest entry. Resume is allowed only when both files, their hashes,
the prompt version and hash, and the source hash agree. Manifest costs estimate
committed artifact entries, not billed provider usage. Structural validation
establishes artifact integrity; it never certifies factual quality of citations
or research claims. Execution remains split into independently rerunnable
acquire/prepare/execute/parse/render stages.

## Where outputs belong

- `artifacts/` (configurable through `output.directory`) is the default target.
- `.gitignore` excludes `artifacts/`, `outputs/`, the ignored `Outputs/` and
  `Visualizations/` subdirectories, `dist/`, caches, and `.coverage`. Do not
  commit generated output.
- The authoritative data contracts live in
  [`../CONFIGURATION.md`](../../CONFIGURATION.md) (configuration) and
  [`../Biofirm_Generative_Model.md`](../../Biofirm_Generative_Model.md)
  (transition/observation/controller semantics).

## Related

- [Configuration](../guides/configuration.md) — how a run is configured.
- [Generative model](../../Biofirm_Generative_Model.md) — record semantics.
- [`../src/biofirm/io.py`](../../src/biofirm/io.py) — the atomic writers.
