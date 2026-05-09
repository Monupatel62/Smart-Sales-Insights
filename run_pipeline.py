"""
run_pipeline.py
================
Master pipeline runner for Smart Sales Insights.

Usage:
    python run_pipeline.py
    python run_pipeline.py --mysql
    python run_pipeline.py --step 5
    python run_pipeline.py --use-existing-data
"""

import argparse
import os
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    (1, "Generate Raw Data", "scripts/step1_generate_data.py"),
    (2, "Data Cleaning", "scripts/step2_clean_data.py"),
    (3, "Load MySQL (optional)", "scripts/step3_load_mysql.py"),
    (4, "Sales Analysis", "scripts/step4_analysis.py"),
    (5, "Visualizations", "scripts/step5_visualizations.py"),
    (6, "Sales Forecasting", "scripts/step6_forecasting.py"),
    (7, "Excel Report", "scripts/step7_excel_report.py"),
    (8, "Validate Outputs", "scripts/step8_validate_outputs.py"),
]


def run_step(num, name, script, include_mysql=False, use_existing_data=False):
    path = os.path.join(BASE, script)
    is_mysql = "mysql" in script.lower()
    is_generate_data = num == 1
    if is_generate_data and use_existing_data:
        print(f"\n  SKIP  Step {num}: {name}  [using existing data/raw/sales_data_raw.csv]")
        return None
    if is_mysql and not include_mysql:
        print(f"\n  SKIP  Step {num}: {name}  [pass --mysql to enable]")
        return None

    print(f"\n>> Step {num}: {name}")
    print("  " + "-" * 54)
    started = time.time()
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    result = subprocess.run([sys.executable, path], cwd=BASE, env=env)
    elapsed = time.time() - started

    if result.returncode == 0:
        print(f"\n  PASS  Completed in {elapsed:.1f}s")
        return True

    print(f"\n  FAIL  Exit {result.returncode} after {elapsed:.1f}s")
    return False


def main():
    parser = argparse.ArgumentParser(description="Smart Sales Insights Pipeline")
    parser.add_argument("--mysql", action="store_true", help="Include optional MySQL loading step")
    parser.add_argument("--step", type=int, default=None, help="Run only one step number")
    parser.add_argument(
        "--use-existing-data",
        action="store_true",
        help="Skip Step 1 and process the existing data/raw/sales_data_raw.csv file",
    )
    args = parser.parse_args()

    print("\n" + "=" * 64)
    print("    SMART SALES INSIGHTS - PIPELINE RUNNER")
    print("=" * 64)
    print(f"    Mode  : {'Single step (' + str(args.step) + ')' if args.step else 'Full pipeline'}")
    print(f"    MySQL : {'Enabled' if args.mysql else 'Skipped (--mysql to enable)'}")
    print(f"    Data  : {'Existing raw CSV' if args.use_existing_data else 'Generated sample data'}")
    print("=" * 64)

    results = []
    pipeline_start = time.time()

    for num, name, script in STEPS:
        if args.step and num != args.step:
            continue
        ok = run_step(
            num,
            name,
            script,
            include_mysql=args.mysql,
            use_existing_data=args.use_existing_data,
        )
        results.append((num, name, ok))
        if ok is False:
            print(f"\n  Pipeline halted at Step {num}.")
            break

    total_time = time.time() - pipeline_start

    print("\n\n" + "=" * 64)
    print("    PIPELINE SUMMARY")
    print("=" * 64)
    for num, name, ok in results:
        if ok is True:
            status = "PASS"
        elif ok is False:
            status = "FAIL"
        else:
            status = "SKIP"
        print(f"  {status:<5} Step {num}: {name}")

    passed = sum(1 for _, _, ok in results if ok is True)
    print(f"\n  Steps passed : {passed}/{len(results)}")
    print(f"  Total time   : {total_time:.1f}s")

    print("\n  Output Locations:")
    print("    Cleaned Data  -> data/cleaned/sales_data_cleaned.csv")
    print("    Forecast CSV  -> data/cleaned/sales_forecast.csv")
    print("    Charts (10)   -> reports/charts/")
    print("    Excel Report  -> reports/excel/Smart_Sales_Insights_Report.xlsx")
    print("    SQL Schema    -> sql/schema_and_queries.sql")
    print("    Power BI      -> powerbi/PowerBI_Dashboard_Guide.md")
    print("    Validation    -> python run_pipeline.py --step 8")
    print("    Existing data -> python run_pipeline.py --use-existing-data")
    print("=" * 64 + "\n")


if __name__ == "__main__":
    main()
