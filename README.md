# Commerce risk lab

[GitHub Pages](https://sreevathshangovinthan638-dev.github.io/Ecommerce-Fraud-Review-Detection/) · Redirects to the Python dashboard on Render. Pages publishes on pushes to main.

[Live demo](https://sv638-fraud.onrender.com) · [GitHub](https://github.com/sreevathshangovinthan638-dev/Ecommerce-Fraud-Review-Detection) · Verified on 25 December 2026 at 390 px. Use fictional data only. Allow time for a cold start. [Verification](PROJECT_STATUS.md)

Inspect review language and transaction risk using independent training tables.

![Verified local screen](app/preview.png)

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
  Operator --> Streamlit --> Evaluation --> SQLite
  SQLite --> Report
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
