# ISM2411 Capstone — Retail Store Sales

This capstone uses Python, pandas, Matplotlib, and seaborn to clean and analyze
5,000 raw retail transaction rows from 2025. The completed workflow produces a
clean dataset, five summary tables, and five presentation-ready charts.

**Capstone video:** Add the public YouTube link here after recording.

## Business questions

1. Which product category generated the most net revenue?
2. Which region generated the most net revenue?
3. Which customer segment generated the most net revenue?
4. Which month generated the most net revenue?
5. Which product category had the greatest value of returns?

## Main findings

- Electronics generated the highest net revenue: **$827,174.16**.
- The South generated the highest regional net revenue: **$608,560.75**.
- Corporate customers generated the highest segment net revenue:
  **$971,162.18**.
- December was the highest-revenue month: **$211,178.25**.
- Furniture had the greatest value of returns: **$22,908.51** across 55 rows.

The full interpretation and recommendations are in [REPORT.md](REPORT.md).

## Repository contents

- `capstone_amanda.py` — complete cleaning, analysis, and chart workflow
- `data/capstone_retail.csv` — original raw dataset
- `data/clean_data.csv` — cleaned dataset created by the program
- `results/` — CSV summary tables created by the program
- `charts/` — PNG charts created by the program
- `REPORT.md` — written findings and recommendations
- `VIDEO_OUTLINE.md` — recording outline for the capstone presentation

## How to run

1. Download or clone this repository.
2. Create and activate a Python virtual environment.
3. Install the packages with `pip install -r requirements.txt`.
4. Run `python capstone_amanda.py` from the project folder.
5. Review the printed answers, `results/` tables, and `charts/` images.

The script uses paths based on its own location, so it can be run from any
working directory.

## Data-cleaning decisions

- Removed 40 exact duplicate rows.
- Removed 41 rows with unusable dates.
- Converted formatted price strings into numeric values.
- Combined misspelled product categories with the correct categories.
- Labeled 132 missing regions as `Unknown` rather than guessing a region.
- Replaced impossible quantities and missing quantities with the valid median
  quantity of 2.
- Preserved negative prices because they represent merchandise returns.

The cleaned dataset contains 4,919 rows and has no missing values.

## AI disclosure

Codex was used for project setup, Python and pandas syntax, debugging, business-
question development, chart formatting, interpretation checks, and documentation
support. Amanda reviewed the dataset, project questions, results, and final
submission materials.
