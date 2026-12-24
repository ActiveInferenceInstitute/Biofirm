# Biofirm configuration reference

Biofirm runs are configured by a single JSON document. Every command loads and
strictly validates the same schema: `biofirm validate --config path.json` is
the fastest way to check a file before running it.

When no `--config` is supplied, the packaged default is used
(`src/biofirm/data/ecosystem.json`). Validation rejects unknown fields,
non-finite numbers, invalid ranges, duplicate or alias-colliding variable
names, dependency cycles, and incomplete action vectors.

Variable, relationship-target and dependency mappings are frozen in canonical
name order at construction. Hash-equivalent configurations therefore assign
random draws and accumulate relationship effects in the same order. This changes
replay semantics for earlier insertion-order-dependent runs: retain their original
artifacts and package-version provenance rather than regenerating evidence.

## Top-level keys

| Key | Type | Required | Default | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | yes | — | Configuration name, recorded in artifacts. |
| `variables` | object | yes | — | Map of variable name to [variable definition](#variable-definition). At least one variable is required. |
| `relationships` | object | no | `{}` | Map of target variable to [relationship definition](#relationship-definition). |
| `controller` | object | no | defaults below | [Controller definition](#controller-definition). |
| `output` | object | no | defaults below | [Output definition](#output-definition). |
| `seed` | integer | no | `7` | Default seed for reproducible runs. |

## Variable definition

Each key under `variables` is the variable name; the value is an object:

| Field | Type | Required | Default | Meaning |
| --- | --- | --- | --- | --- |
| `initial` | number | yes | — | Starting value. Must lie within `[minimum, maximum]`. |
| `target` | number | yes | — | Homeostatic target. Must lie within `[minimum, maximum]`. |
| `minimum` | number | yes | — | Physical lower bound. Must be below `maximum`. |
| `maximum` | number | yes | — | Physical upper bound. Must be above `minimum`. |
| `trend` | number | no | `0.0` | Per-timestep drift term added to the state. |
| `noise` | number | no | `0.0` | Standard deviation of transition noise; must be >= 0. Noise draws are clipped to ±3 standard deviations. |
| `control_strength` | number | no | `1.0` | Maximum magnitude of a control signal for this variable; must be >= 0. |
| `observation_bins` | odd integer >= 3 | no | `3` | Number of symmetric observation bins. `3` reproduces the below/at/above model; larger odd counts (e.g. `5`) discretize the state around the target more finely. |
| `unit` | string | no | `"index"` | Human-readable unit, recorded in artifacts. |
| `aliases` | array of strings | no | `[]` | Alternative names accepted when parsing bioregion text. Must be unique (case-insensitive) and must not repeat the variable name. |

### Synthetic homeostatic penalty

The analysis helper `homeostatic_free_energy` computes a dimensionless penalty
for a supplied state:

```text
0.5 * sum(((value - target) / (maximum - minimum)) ** 2 for each variable)
```

The penalty is zero at the configured targets. Converting a variable's value,
target, and both bounds by the same positive scale leaves its contribution
unchanged. Converting just the value mixes units and can change the penalty.
The bounds set a scale, not a measured uncertainty.

A probabilistic interpretation would require a model, for example independent
Gaussian variables centered at their targets with standard deviations equal
to their configured spans. On the real line the penalty would then be the
quadratic part of the negative log density; the full expression also needs
`sum(log(span * sqrt(2 * pi)))` in the chosen units. A model restricted to the
configured bounds would instead need normalization over those bounds. The
helper makes none of these assumptions and does not estimate ecological risk.

`SurpriseTracker` reports separate quadratic scores: empirical surprise
compares an observation to the running mean *before* the update, and
preference surprise compares it to a fixed preference with a configurable
weight. Both use the tracker's configured variance, not the variable spans.

Neither analysis helper defines the simulation's `metrics.homeostatic_score`
(`max(0, 1 - homeostatic_error)`, with error the mean absolute normalized
deviation). In [simulation reports](docs/reference/io.md), `summary.mean_free_energy`
averages the per-record sums of variational free energy; expected free energy
is reported separately per record. Neither is this quadratic penalty.

## Relationship definition

Each key under `relationships` is a target variable; the value is an object:

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| `dependencies` | object | yes | Map of source variable name to a linear coefficient. |

A relationship contributes

```text
coefficient * ((source_value - source_target) / source_span) * target_span
```

to the target's transition, where `span = maximum - minimum`. Coefficients
are illustrative model parameters, not calibrated ecological claims. Every
source must be an existing variable, and the directed dependency graph must be
acyclic.

## Controller definition

| Field | Type | Required | Default | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | no | `"active-inference"` | One of `active-inference`, `slide-rule`, `random`, `business`. |
| `stochastic` | boolean | no | `false` | When true, action selection is stochastic (requires a seed). |
| `response_rate` | number in `(0, 1]` | no | `0.5` | Slide-rule response gain. |
| `damping` | number in `[0, 1)` | no | `0.2` | Slide-rule damping. |
| `random_seed` | integer or null | no | `null` | Optional seed for stochastic selection. |

The active-inference controller builds the PyMDP `A`, `B`, `C`, and `D`
matrices with JAX-compatible arrays using each variable's `observation_bins`.
The action space is the fixed three-step decrease/hold/increase contract.
Action IDs describe effective control: `0` below `-1e-12`, `1` within
`[-1e-12, 1e-12]`, and `2` above `1e-12`, including zero control strength.

## Output definition

| Field | Type | Required | Default | Meaning |
| --- | --- | --- | --- | --- |
| `directory` | string | no | `"artifacts"` | Directory used when a command writes by default. |
| `write_by_default` | boolean | no | `false` | When true, `simulate`/`sweep` write an artifact even without `--output`. |

## Example

```json
{
  "name": "river-ecosystem",
  "seed": 11,
  "variables": {
    "biodiversity": {
      "initial": 50.0,
      "target": 50.0,
      "minimum": 0.0,
      "maximum": 100.0,
      "noise": 0.5,
      "control_strength": 2.0,
      "unit": "index"
    }
  },
  "relationships": {},
  "controller": {
    "name": "active-inference",
    "stochastic": false
  },
  "output": {
    "directory": "artifacts",
    "write_by_default": false
  }
}
```

`biofirm scenarios` takes multiple `--config` flags and runs the same seeds
across each variant. The canonical JSON serialization of a validated
configuration is hashed (SHA-256) and snapshotted into every simulation
artifact so runs can be audited against the exact configuration that produced
them.
