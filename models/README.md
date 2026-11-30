# GNN model specifications

This directory holds the Generalized Notation Notation (GNN) specifications for
the generative models declared by this repository. The GNN files are the
**single source of truth for model structure**: hidden-state factors and their
cardinalities, observation modalities, the `A` (likelihood) and `B`
(transition) factor-dependency structure, the control cardinalities, the
transition tensor axis order, and the declared parameterization of the default
instantiation.

GNN is the Active Inference Institute specification language and implementation
core; the pinned upstream revision for this repository is recorded in
[`.github/gnn-pin.json`](../.github/gnn-pin.json).

## Files

| File | Model | Scope |
| --- | --- | --- |
| `biofirm_ecosystem_variable.gnn.md` | `biofirm_ecosystem_variable` | One hidden factor (`s_bin`, 3 levels: below/at/above target) and one identity-likelihood modality (`o_level`, 3); controls (3) are the decrease/hold/increase contract that shifts the level by one bin and clips at the physical bounds; preferences peak at the target level; the prior is uniform. |

The specification declares the default three-bin instantiation and the
structural contract every odd `observation_bins` value preserves. The
per-variable bin count is configuration (`CONFIGURATION.md`), and
`tests/test_gnn.py` checks the declared structure against
`build_active_inference_matrices` for the default and for the generalized bin
counts.

## Loader and drift guard

`src/biofirm/gnn.py` parses the specification without depending on the upstream
`gnn` package and exposes `load_spec`, `declared_matrix`, and
`conformance_issues`. `tests/test_gnn.py` asserts that:

- the declared factor, modality, control, and connection structure matches the
  expected dependency graph;
- the declared `A`/`B`/`C`/`D` values equal the matrices
  `build_active_inference_matrices(3)` builds, element by element;
- the declared invariants (identity likelihood, uniform prior, target-peaked
  preferences, clipped shift transition, column-stochastic normalization) hold
  for other odd `observation_bins` values (3, 5, 7, 9); and
- the pinned upstream parser accepts the specification under `--strict`.

Editing the specification or the matrices without the other side fails the test
suite. The pin, the pointer and the specification's syntax are checked by the
shared `gnn.importers` reader that `./run.sh gnn` runs from a clean export of
the pinned revision; this file does not read the pin. The upstream parser check
runs from that same export (a `git archive` of the revision's `src`, never the GNN
checkout's working tree) with the checkout's interpreter, so in-progress edits in
a sibling checkout cannot contaminate the result; it skips with an explicit
reason when no export is available, and fails when `GNN_CHECKOUT` selects a
missing or unusable one. CI runs this file in the
`gnn conformance (pinned)` job, which fetches the pinned revision from
the public upstream repository and provisions its interpreter, so the pin is
re-checked on every push and pull request.

## Upstream pin

The [canonical pin](../.github/gnn-pin.json) records the GNN release tag, exact
source revision, distribution version, and recording date. Revalidate the
pin and this specification from the Biofirm repository root:

```bash
./run.sh gnn
```

The gate runs the shared reader and `tests/test_gnn.py` against a clean export
of the recorded revision. See the [GNN job and source contract](../.github/GNN.md)
for checkout selection and validation scope. For new integrations,
start from the upstream [Framework Integration
Guide](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/e2bba8ae2bb5c656558a59cfa5927229f3f4e436/docs/gnn/integration/framework_integration_guide.md)
and the [downstream adoption
guide](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/1f3abb56e25886dfa6ddc49c76af7b723941485a/docs/gnn/integration/downstream_adoption.md).

## Claim boundary

The discretization, controller, and specification are implemented and tested.
The ecological variables, targets, and relationship coefficients are
illustrative configuration: structural validation establishes model structure
and matrix agreement, and never certifies calibrated ecological evidence.
