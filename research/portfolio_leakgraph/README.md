# LeakGraph: measured leak detection with independent experimental run

Remediation for existing WRENG-8084 / CMPB-D-26-10842. This is a separate measured leak-detection benchmark, not a reconstruction of BattLeDIM simulated results; no localization claim and no submission action.

## Data provenance
WDSEventDB, Raza, Nazia; Iwakin, Oluwabunmi; Vilacres, Daniela; Putri, Saskia Anindya; Moazeni, Faegheh (2025), Lehigh University. DOI https://doi.org/10.5281/zenodo.17547955, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The original ZIP is unmodified. Downloaded from https://zenodo.org/records/17547955/files/WDSEventDB.zip?download=1 and verified against published MD5 4ac57517151a5958ebc2226954254f8d and SHA-256 d1452c4a311f2c3132ddda1b78caab4c782f5c658553c5e32266cee230db459c. There are nine workbooks, 25,165 measured testbed rows, including 4,108 rows from three leakage runs. No synthetic data substituted. Original archive license and attribution must accompany any redistribution.

## Reproduce
```sh
python -m pip install pandas==2.2.3 numpy==2.3.5 scikit-learn==1.8.0 openpyxl joblib
mkdir -p research-data/portfolio-leakgraph
curl -fL 'https://zenodo.org/records/17547955/files/WDSEventDB.zip?download=1' -o research-data/portfolio-leakgraph/WDSEventDB.zip
python research/portfolio_leakgraph/run.py research-data/portfolio-leakgraph/WDSEventDB.zip research-data/portfolio-leakgraph/model_outputs
```
Only pressure/flow and trailing 10-row features; no control settings, no label features. Train LeakEvent1, select on independent LeakEvent2; refit on runs 1+2; untouched run 3 test. Three trained classifiers and prevalence baseline. Threshold 0.5 predeclared. No sampling duration inferred.

Selected ExtraTrees: 84.54% balanced accuracy, F1 0.82459, AUROC 0.98345, recall 72.27%, false-positive rate 3.19%; 638 TN, 21 FP, 193 FN, 503 TP. CleanData: 0/9,743 alarms; sensor-failure category: 0/5,445 alarms; cyberattack category: 5/5,869 alarms (not trained on these categories). Do not interpret non-leak stress categories as independently verified concurrent leak labels, or rows as independent trials. No graph topology or leak location labels, only three monitored leakage runs at one testbed. No utility field validation, no operational alert or TRL-5 sign-off. Research weights should be loaded only from trusted verified checksums.

Repository placement: original CC BY archive at `data/WDSEventDB.zip` beside this README (same bytes as official); selected verified ExtraTrees at `models/extra_trees.joblib`. To run directly from the repository, use the packaged archive as the first argument instead of downloading. The runner extracts only named workbook paths. Other candidates are regenerated locally. The model manifest records SHA-256 and exact sizes.
