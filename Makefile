# GraphOracle-AI — one-command reproduction
PY ?= python3
export PYTHONPATH := $(CURDIR)/java-analyzer:$(CURDIR)/decision-engine

.PHONY: install test experiments external figures train demo-export notebooks platform all dataset
install:            ## Python + Node dependencies
	$(PY) -m pip install -r requirements.txt
	cd backend && npm install && cd ../frontend && npm install
test:               ## unit + regression tests (Python) and API tests (Node)
	$(PY) -m pytest -q tests
	cd backend && npm test
dataset:            ## rebuild GO-D4J from scratch (needs JDK 8 + scripts/fetch_third_party.sh)
	$(PY) experiments/build_dataset.py --project Lang
	$(PY) experiments/build_dataset.py --project Math --bugs $$(seq -s, 1 40)
	$(PY) datasets/adapters/molinelli_ase2025.py --zip third_party/molinelli-ase2025/resources/dataset.zip
experiments:        ## RQ1-RQ4: grouped CV, baselines, ablations (stored dataset)
	$(PY) experiments/run_experiments.py --repeats 3
external:           ## external validation (Math, Molinelli et al. via adapter)
	$(PY) experiments/external_validation.py
figures:
	$(PY) experiments/make_figures.py
train:              ## deployable verifier used by the API
	$(PY) experiments/train_final.py
demo-export:        ## offline snapshot for the no-backend demo mode
	$(PY) scripts/export_demo.py
notebooks:          ## execute all notebooks from a clean kernel
	$(PY) scripts/run_notebooks.py
platform:           ## full stack
	docker compose up --build
all: test experiments external figures train demo-export notebooks

reproduce-final:    ## final campaign analyses (CPU): cost, benchmark harness, genuine oracles, figures
	$(PY) campaign/experiments/exp_s4_cost.py
	$(PY) campaign/experiments/exp_confirmatory_benchmark.py --population e5
	$(PY) campaign/experiments/exp_confirmatory_benchmark.py --population e7
	$(PY) campaign/experiments/exp_final_genuine.py
	$(PY) campaign/experiments/make_cost_figures.py
	$(PY) campaign/experiments/make_final_figures.py e5
	$(PY) campaign/experiments/make_final_figures.py e7
colab-export:       ## pack notebook outputs into colab_results_<UTC>.zip
	$(PY) scripts/export_colab_results.py
