# Commerce risk lab · master implementation guide

**26 December 2026 · Public runtime** — The public [browser app](pages/index.html) runs on GitHub Pages without Render calls. History stays in the tab. The Python implementation remains available locally for comparison. Render instructions below refer to the previous deployment. For model updates run python build_models.py and python export_browser.py from app. Compare model outputs before publishing.

[Overview](README.md) · [Architecture](#architecture) · [Setup](#local-setup) · [Checks](#checks) · [Release](#release) · [Source map](#source-map)

Inspect review language and transaction risk using independent training tables.

**Reference revision** [10546fb0](https://github.com/sreevathshangovinthan638-dev/Ecommerce-Fraud-Review-Detection/tree/10546fb095eea75c14d718d6b76e86eb0d7928cb) · GitHub Pages · JavaScript · TF-IDF · XGBoost

## Reproduce the reference

Use Git and PowerShell in a new directory. The optional detached checkout reproduces the source before this manual was added. Keep the guide open on main. For active development skip the checkout and create a branch.

```powershell
git clone https://github.com/sreevathshangovinthan638-dev/Ecommerce-Fraud-Review-Detection.git
cd Ecommerce-Fraud-Review-Detection
git checkout --detach 10546fb095eea75c14d718d6b76e86eb0d7928cb
```

Use an isolated environment. Python requirements are not a full dependency lock. Record working versions with `python -m pip freeze`. 

## Implementation order

1. Generate the two synthetic datasets with sample.py. Keep text and numeric pipelines separate.
2. Train and compare classifiers. Check duplicate text, repetition and negation separately from predicted risk.
3. Compare product trust against sample size and export the filtered event history.

Start in [app.py](app/app.py) for evaluation. [dashboard.py](app/dashboard.py) handles access, history and JSON reports. Use [engine.py](app/engine.py) for preprocessing, training and attribution. Run `python build_models.py` inside app before enabling PUBLIC_DEMO locally. Load only trusted model files.

## Local setup

Use Python 3.14 and an isolated environment. From the repository root run the following in PowerShell.

```powershell
cd app
python -m venv .venv
.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
python -m unittest
$env:DASH_PASSWORD = [guid]::NewGuid().ToString('N')
Write-Host $env:DASH_PASSWORD
python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8506
```

Keep the single-operator dashboard on localhost. The password is checked in memory. events.sqlite3 is a local, unencrypted log. The JSON report includes up to 1,000 recent events. Do not load sensitive customer or operational records.

## Walkthrough

Select reviews, copy a review from the corpus and score it. Check exact duplication, repetition and the product aggregate. Switch to transactions and compare models. Use only authorized data.

## Architecture

```mermaid
flowchart LR
  Operator --> Streamlit --> Evaluation
  Evaluation --> SessionHistory --> Report
  Evaluation --> LocalSQLite --> Report
```

## Workflow

```mermaid
flowchart TD
  N0["Dataset"] --> N1["Features"] --> N2["Models"] --> N3["Explanation"] --> N4["History"]
```

## Design and data

Run python sample.py to regenerate two synthetic CSVs with seed 81. The review corpus uses templated phrases and noise. Transaction labels use simulated rules and noise. Synthetic test performance is not evidence of production fraud detection. Repeated identical texts with conflicting labels are excluded from training.

## Measured performance

Stratified 75/25 split with seed 42. Numeric imputation and scaling or text TF-IDF are fitted on training data. Isolation Forest trains on the baseline class only and reports binary macro scores. Other models use all labels. The dashboard uses XGBoost probabilities and its native Tree SHAP contributions. These estimates have not been calibrated.

|Table|Model|Macro precision|Macro recall|Macro F1|Test rows|
|---|---|---:|---:|---:|---:|
|reviews.csv|Logistic|0.909|0.887|0.894|140|
|reviews.csv|Forest|0.889|0.875|0.880|140|
|reviews.csv|XGBoost|0.903|0.878|0.887|140|
|reviews.csv|Isolation (binary)|0.293|0.500|0.369|140|
|transactions.csv|Logistic|0.873|0.765|0.802|250|
|transactions.csv|Forest|0.943|0.900|0.919|250|
|transactions.csv|XGBoost|0.954|0.902|0.925|250|
|transactions.csv|Isolation (binary)|0.620|0.674|0.562|250|


See [project status](PROJECT_STATUS.md) for verification boundaries and remaining work.

## Follow-up verification

Review checks use token boundaries and simple negation. Product trust includes the sample size. JSON exports include alert decisions, source and feature contributions. Unit tests cover case and whitespace normalization, repetition, sentiment and trust.

## Checks

- [test_flow](app/test_dashboard.py)
- [test_signals](app/test_reviews.py)
- [test_trust](app/test_reviews.py)

**Recorded checks** — Both training pipelines, prediction bounds and SHAP contributions. Edge recorded a review and displayed the report control.

**Public smoke test** — Scored a sample and verified evidence in the JSON export. Repeat at 390 px and compare [desktop](app/preview.png) and [mobile](app/mobile.png) previews. Record the commit, inputs, expected output and actual result.

**Limitations and open checks** — Real labelled datasets, calibration and independent merchant validation. Sentiment uses a small lexicon and is descriptive only. Product trust is a proxy. Never automate adverse decisions from demo scores.

## Release

1. Run the local tests above. [Application CI](.github/workflows/verify-app.yml) and [Pages](.github/workflows/pages.yml) run independently. A successful static deployment alone cannot verify the backend.
2. The [Pages entry](pages/index.html) runs directly in the browser. The following Streamlit steps apply only to the legacy fallback. Build the CPU image from app/Dockerfile. Check /_stcore/health, submit an event and parse its download. Update the redirect after verifying the destination.
3. Follow [deployment settings](DEPLOYMENT.md). Replace original account names and service addresses in a fork. Keep secrets outside Git and use fictional inputs only.
4. Open [the demo](https://sreevathshangovinthan638-dev.github.io/Ecommerce-Fraud-Review-Detection/) and repeat the walkthrough. If a release fails, redeploy the last passing revision and compatible configuration. Back up data before migrations. Code rollback alone cannot undo database changes.

## Storage and migration

Cloudflare D1 `sv638-fraud` contains a 25 December 2026 snapshot of 2 rows from local SQLite history. It does not receive live writes. Recreate locally without production data or cloud credentials.

Public sessions hold the latest 100 events. Private mode uses events.sqlite3. Compare simulator or model outputs and exported fields before replacing the public runtime.

## Troubleshooting

Check service health, package installation and public mode. Use the operator password only locally. Empty history after a new public session is expected.

## Source map

Keep the following tracked files in their relative locations.

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/verify-app.yml](.github/workflows/verify-app.yml)
- [app/.dockerignore](app/.dockerignore)
- [app/.gitignore](app/.gitignore)
- [app/Dockerfile](app/Dockerfile)
- [app/SPACE.md](app/SPACE.md)
- [app/app.py](app/app.py)
- [app/build_models.py](app/build_models.py)
- [app/dashboard.py](app/dashboard.py)
- [app/engine.py](app/engine.py)
- [app/requirements.txt](app/requirements.txt)
- [app/review.py](app/review.py)
- [app/reviews.csv](app/reviews.csv)
- [app/sample.py](app/sample.py)
- [app/test_dashboard.py](app/test_dashboard.py)
- [app/test_reviews.py](app/test_reviews.py)
- [app/transactions.csv](app/transactions.csv)
- [pages/index.html](pages/index.html)
