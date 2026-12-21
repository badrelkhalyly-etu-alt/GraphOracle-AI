# Contributing

* Run `make test` before every pull request (Python unit/regression tests and Node API tests).
* Never commit secrets, third-party clones (`third_party/`) or private documents.
* Evaluation protocol changes must be documented in `docs/methodology/evaluation-protocol.md`
  **before** re-running experiments; never tune on the outer test folds or on external datasets.
* New external datasets enter through an adapter in `datasets/adapters/` that emits the
  instance schema `decision-engine/goengine/schemas/verification_input.schema.json`
  plus ground-truth fields (`label`, `label_cell`, `variant`, `parent`) kept out of features.
