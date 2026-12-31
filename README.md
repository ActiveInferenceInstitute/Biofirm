# Biofirm

Biofirm simulates how a controller responds to changes in biodiversity, soil
moisture and water quality. Compare active inference with simple control rules
under the same seeds, inspect the resulting beliefs and actions, or extract
measurements from regional descriptions. The default ecosystem is synthetic.

## Documentation

- [Install](#install) · [First simulation](#run-and-inspect-a-simulation-offline) · [Commands](#commands) · [Configuration](#configuration) ·
  [Optional provider research](#optional-provider-research) ·
  [Generative model specification](#generative-model-specification) ·
  [Development checks](#development-checks)
- [docs/README.md](docs/README.md) — the modular documentation hub
  ([configuration](docs/guides/configuration.md), [I/O and artifacts](docs/reference/io.md),
  [GNN specification](docs/reference/gnn.md)).
- [docs/documentation-index.md](docs/documentation-index.md) — the repository-wide index,
  including authoritative source data and historical material.
- [CONFIGURATION.md](CONFIGURATION.md) — field-by-field configuration reference;
  [models/README.md](models/README.md) — the Generalized Notation Notation model
  reference and pinned revision.

## Install

Biofirm supports Python 3.12 and newer. The [test matrix](.github/workflows/ci.yml)
specifies Python 3.12, 3.13 and 3.14.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,analysis,visualization,documents]"
biofirm validate
```

For development, use the locked environment instead. From the checkout root,
run `./run.sh sync` with `uv` installed, then `source .venv/bin/activate`.
Both installation paths above provide the command and plotting dependencies.

## Commands

### Run and inspect a simulation offline

Run these commands from the checkout root with the environment activated.
The examples write under the ignored `artifacts/demo/` directory. Rerunning
them replaces those example outputs. No provider credentials are needed.

```bash
biofirm validate
biofirm validate-data
biofirm simulate --steps 25 --seed 11 --controller active-inference --output artifacts/demo/run.json
biofirm analyze --input artifacts/demo/run.json
biofirm visualize --input artifacts/demo/run.json --output artifacts/demo/states.png
```

Expect **26 records** in the analysis, including the initial state and 25
transitions. Compare `mean_homeostatic_error` with `total_control_effort` to
see how much control was applied alongside the average deviation from target.
The PNG shows a TF-IDF/PCA projection of serialized states. For the actual
trajectory, read `records` in timestep order in the [simulation document](docs/reference/io.md).
Its `summary.mean_free_energy` averages the per-record sum of **variational**
free energies over variables. Active-inference transitions report **expected**
free energy separately for each policy. Lower values are preferred under the
default uniform policy prior. Check the [writer version and sign convention](docs/reference/io.md#expected-free-energy)
before comparing saved runs.

Each record captures values, observations, controls, action IDs, beliefs,
policy distributions and diagnostics. The run includes the configuration
snapshot and hash, controller identity, seed and package version. Keep them
with any comparison. The default three observation bins represent values
below, at or above target. The model supports larger odd bin counts.

### Compare controllers and scenarios

`sweep` varies the seed for one controller. `compare` runs the same seeds for
multiple controllers. The final command builds a graph from the checked-in
region source.

```bash
biofirm sweep --steps 10 --seeds 1 2 3 --controller slide-rule
biofirm compare --steps 10 --seeds 1 2 3 --controllers slide-rule random
biofirm graph --regions Bio_Perplexity/Biofirm_Regions.json
```

To vary the ecosystem instead, use the packaged baseline and create a second
[configuration](CONFIGURATION.md) with a distinct name and lower initial soil
moisture. This leaves the tracked default unchanged.

```bash
mkdir -p artifacts/demo
python - <<'PYTHON'
import json
from pathlib import Path

variant = json.loads(Path("src/biofirm/data/ecosystem.json").read_text())
variant["name"] = "drier-start"
variant["variables"]["soil_moisture"]["initial"] = 30
Path("artifacts/demo/drier.json").write_text(json.dumps(variant))
PYTHON
biofirm scenarios --config src/biofirm/data/ecosystem.json --config artifacts/demo/drier.json --steps 10 --seeds 1 2 3
```

`scenarios` reports results for each scenario and seed, including the final
uncertainty estimate. The graph and scenario comparisons are descriptive.
Assessing ecological performance requires independent observations.

### Extract a range and evaluate an example state

These synthetic inputs illustrate two independent operations. The policy
consumes a numeric state for every configured variable. The extracted range
alone does not supply that state.

```bash
mkdir -p artifacts/demo
printf '%s\n' 'A river supports biodiversity between 40 and 80 index.' > artifacts/demo/region.txt
printf '%s\n' '{"biodiversity":40,"soil_moisture":40,"water_quality":40}' > artifacts/demo/state.json
biofirm parse-description --input artifacts/demo/region.txt
biofirm business-evaluate --state artifacts/demo/state.json
```

`parse-description` keeps signed decimal and leading-decimal ranges within their
original sentences. Extracted values retain units and original evidence
offsets; nearest-variable attribution and near-equidistant ambiguity reporting
are unchanged. A range cannot borrow a variable alias from another sentence.

### Optional provider research

`biofirm research --help` lists the options without contacting the provider.
A live run transmits region data and may incur charges. Review the source
and intended scope before supplying `--live` and setting `PERPLEXITY_API_KEY`
in the environment. Keep credentials out of tracked files.

For a live run, supply `--source` with a reviewed region file following
[the region data format](Bio_Perplexity/Biofirm_Regions.json), choose a
persona such as `--persona ecologist` and designate an output directory
with `--output artifacts/research`. Each region and persona can trigger a
separate request.

Live research writes a JSON/Markdown pair for each region/persona plus a
manifest containing integrity hashes. Every artifact records the request
hash, prompt version, source hash, a provider-cost estimate, a human review
state, and a set of structured findings extracted verbatim from the provider
response (with hedge-aware confidence). Each complete pair is hashed and
checkpointed to the manifest before another provider job starts. A later
provider or rendering failure leaves committed pairs resumable; an incomplete
pair is not a completed manifest entry. Resume requires both files, their
hashes, the prompt version/hash, and the source hash to agree. Manifest costs
estimate committed artifact entries, not billed provider usage. Structural
validation establishes artifact integrity, never factual quality of citations
or research claims. Execution remains split into independently rerunnable
acquire/prepare/execute/parse/render stages.

## Configuration

The [packaged default configuration](src/biofirm/data/ecosystem.json) is a complete example.
Each variable declares its initial and target values, physical limits, trend,
noise, control strength, and unit. Relationships are directed linear effects
between variables. Validation rejects unknown fields and dependencies,
non-finite values, invalid ranges, and cycles.

The transition equation is:

```text
next = clip(current + trend + relationship_effect + control + bounded_noise,
            minimum, maximum)
```

A field-by-field reference for every configuration key is in
[CONFIGURATION.md](CONFIGURATION.md).

The active-inference controller uses the installed PyMDP 1.x API with JAX
arrays, explicit empirical priors, explicit policy inference, and deterministic
action selection unless stochastic selection is configured.

## Generative model specification

The controller's generative model is specified in Generalized Notation Notation
(GNN) at
[`models/biofirm_ecosystem_variable.gnn.md`](models/biofirm_ecosystem_variable.gnn.md).
[`models/README.md`](models/README.md) records the declared structure, the
loader and drift guard in `src/biofirm/gnn.py`, and the pinned upstream
revision (GNN v6.0.0, commit `fe5f9cc0d717e71e3855e0029843da4cc98ef3d4`, also in
[`.github/gnn-pin.json`](.github/gnn-pin.json)). The shared `gnn.importers`
reader in `./run.sh gnn` validates that pin, its pointer and the specification
with the pinned parser. `tests/test_gnn.py` checks the specification against the
matrices the package builds, for the default three-bin model and for generalized
odd `observation_bins` values, and re-validates it with the pinned upstream
parser from a clean export of that revision.

For new model work, start from the upstream [framework integration
guide](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/fe5f9cc0d717e71e3855e0029843da4cc98ef3d4/docs/gnn/integration/framework_integration_guide.md)
and the [downstream adoption
guide](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/1f3abb56e25886dfa6ddc49c76af7b723941485a/docs/gnn/integration/downstream_adoption.md).
A related Active Inference Institute repository is
[GEO_INFER](https://github.com/ActiveInferenceInstitute/GEO_INFER), whose
geospatial and ecological models also carry GNN specifications and pin-freshness
checks. Other repositories that already declare models this way:

- [ActiveBlockference](https://github.com/ActiveInferenceInstitute/ActiveBlockference)
  — the closest sibling for control models; its `specs/gridworld_3x3.gnn.md` is
  validated with the upstream parser its own pin names.
- [active_fractal_rabbit](https://github.com/ActiveInferenceInstitute/active_fractal_rabbit)
  — the reference layout this repository follows: `models/`, a loader module,
  and `.github/gnn-pin.json`.

## Development checks

Run [`./run.sh all`](run.sh) locally for the selected interpreter. The
[workflow guide](.github/workflows/README.md) explains which checks the
hosted jobs define and why local results matter. Use individual checks while
iterating.

```bash
./run.sh sync        # locked environment for BIOFIRM_PYTHON (default 3.12)
./run.sh test        # full suite, 90% coverage floor
./run.sh test-fast   # same suite without coverage or tests/test_gnn.py
./run.sh lint        # ruff check + ruff format --check
./run.sh types       # strict mypy on src/biofirm
./run.sh links       # tools/verify_repository.py (relative links, data, credentials)
./run.sh docs        # biofirm validate + biofirm validate-data
./run.sh gnn         # shared importer reader + pinned parser conformance
./run.sh all         # every listed arm, including test-fast
```

`./run.sh list` prints the local execution order and `./run.sh --help` the full
table. CI uses the full `test` arm and omits the separate `test-fast` run. Measured
wall times, the test count and the coverage total are in
[docs/gate.md](docs/gate.md), which [`tools/gate_report.py`](tools/gate_report.py)
refreshes from a real run; do not hand-edit those numbers.

Generated research, simulation, report, plot, log, and cache files belong in
`artifacts/` or another ignored runtime directory. Authoritative source data
under `One_Earth/` and `Bio_Perplexity/` remains input data rather than a
generated output contract.

Live research requires both `--live` and `PERPLEXITY_API_KEY`. The default
endpoint is the official HTTPS provider endpoint. Custom endpoints require
`--allow-custom-endpoint` and are intended only for trusted HTTPS-compatible
providers; credentials are never sent over insecure HTTP by the CLI.

See [docs/documentation-index.md](docs/documentation-index.md) for the boundary between
implemented contracts, source data, and historical design material. Current
work is scoped in [TODO.md](TODO.md); completed items remain in Git history.
Development setup and contribution conventions are in
[CONTRIBUTING.md](CONTRIBUTING.md); security boundaries and vulnerability
reporting are in [SECURITY.md](SECURITY.md).

Schema compatibility is explicit: consumers must validate simulation schema
version `1`, and future breaking changes require a new schema version and
migration notes. The public package exports stable configuration, simulation,
data-validation, and comparison entry points; internal modules remain
implementation details.

## License

Biofirm is released under the [MIT License](LICENSE).

## InstituteOS sidecar

This repository carries a committed [`.aii/`](.aii/README.md) sidecar with curated
InstituteOS metadata (`aii-sidecar/v1`): category, maturity, ecosystem relations,
key artifacts, provenance, and portable tasks. It is read by
InstituteOS tooling and
does not affect the project's build or runtime.

## Active Inference Skills

See the [repository skill bundle](skills/README.md) for portable procedures, their source revisions, and installation instructions.
