# AVT Lapse Analysis Automation

A Python workflow for consolidating monthly Actuarial Valuation Table (AVT) extracts, validating policy data, identifying observed lapse events, calculating quarterly lapse measures and producing Power BI-ready outputs.

> **Important:** the lapse exposure denominator is insurer-specific. The included configuration uses a provisional method and must be confirmed against your organisation's approved actuarial/reporting definition before business use.

## Business context
The pipeline supports a multi-year history of monthly AVT files, including CSV, delimited TXT and Excel formats. It is designed to reduce repetitive extraction, consolidation, cleaning and reporting work.

**Confidentiality:** use synthetic records in this public repository. Do not commit actual policyholder records or confidential AVT files.

## Features
- Reads CSV, TXT, XLSX and XLS files from nested year folders.
- Validates the 16 AVT fields.
- Creates a source manifest and validated monthly Parquet snapshots.
- Uses SHA-256 file hashes to skip unchanged source files on subsequent runs.
- Infers the first observed transition into a lapsed status.
- Produces quarterly lapse summaries, segment tables and a trend chart.
- Exports a consolidated Parquet history and CSV files suitable for Power BI.
- Includes synthetic demo data, unit tests and GitHub Actions test workflow.

## AVT fields
Policy Number; Product Type; Policy Start Date; Policy End Date; Valuation Date; Policy Status; Sum Assured; Annual Premium; Premium Frequency; Premium Due Date; Last Premium Paid Date; Outstanding Premium; Policy Duration; Customer Age; Gender; Agent/Broker.

## Lapse calculation
`Lapse rate (%) = Policies newly lapsed during period / Policies exposed to lapse during period × 100`

A new lapse is inferred when a policy changes from a non-lapsed status to `Lapsed` between observed monthly snapshots. The first valuation date showing Lapsed is used as the observed event date. Policies already lapsed in the first available snapshot cannot be identified as new lapse events.

The configured denominator is `premium_due_in_period`: count a policy when an observation during the quarter shows it Active with a Premium Due Date in that quarter. A policy remains in the denominator if it subsequently lapses later in the quarter. This is a provisional operational interpretation and should be confirmed against the insurer's actuarial rules, including grace periods, cancellations, maturity, reinstatements and premium holidays. See [methodology](docs/methodology.md).

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.generate_demo
python -m src.main
pytest -q
```

Place actual monthly AVT files under `data/raw/` (nested year folders are supported). Demo generation writes synthetic data to `data/raw/demo_avt.csv`.

## Outputs
- `data/manifest/avt_manifest.csv`: discovered source files and row counts.
- `data/processed/avt_YYYY_MM.parquet`: validated monthly snapshots.
- `outputs/policy_history.parquet`: combined history.
- `outputs/quarterly/quarterly_lapse_summary.csv`: numerator, denominator and lapse rate by quarter.
- `outputs/quarterly/quarterly_lapse_rate.png`: lapse trend.
- `outputs/quarterly/quarters_skipped.csv`: quarters without sufficient opening exposure.
- `outputs/segments/*.csv`: lapse counts and associated premium/sum-assured amounts by product, frequency, agent/broker and gender.

## Repository structure
```
config/       Business-rule and pipeline configuration
data/raw/     Local source files (not committed)
data/         Manifest and Parquet working directories
docs/         Methodology and operating guide
src/          Ingestion, cleaning, lapse logic and reporting
tests/        Automated tests
outputs/      Generated reports (not committed)
.github/      Continuous integration workflow
```

## Sample workbook profile
The reviewed sample workbook has 12,000 unique policies, all valued at 31 December 2026. Its policy-level records reconcile to the Portfolio_Summary counts. It also contains five useful additional fields: Currency, Exposure Days, Exposure Years, Days Past Due and Actuarial Reserve (KES). See [sample workbook profile](docs/sample_workbook_profile.md). Because it is one monthly snapshot only, it cannot establish new lapse events or produce a genuine quarterly/10-year trend.

## Tests
Run `pytest -q`. GitHub Actions also runs tests on pushes and pull requests. `pytest.ini` configures the repository root on the Python import path.

## Limitations
Current event logic counts only the first observed lapse per policy over the supplied history. Reinstatement followed by a second lapse is not treated as a new episode. Event dates are monthly observations rather than exact contractual lapse dates. Review skipped quarters and validation issues before relying on results.

The original project description reports reducing manual processing from approximately five days to under 30 minutes. This is a project-reported estimate and should be validated through measured production runs before being presented as independently verified.
