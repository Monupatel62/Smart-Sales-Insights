"""
run_pipeline.py
================
Master pipeline runner — executes all project steps in sequence.

Usage:
    python run_pipeline.py              # Run all steps (skips MySQL)
    python run_pipeline.py --mysql      # Include MySQL loading (Step 3)
    python run_pipeline.py --step 5     # Run only Step 5
"""

import os, sys, time, subprocess, argparse

BASE = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    (1, "Generate Raw Data",           "scripts/step1_generate_data.py",   True),
    (2, "Data Cleaning",               "scripts/step2_clean_data.py",      True),
    (3, "Load MySQL (optional)",       "scripts/step3_load_mysql.py",      False),  # opt-in
    (4, "Sales Analysis",              "scripts/step4_analysis.py",        True),
    (5, "Visualizations",              "scripts/step5_visualizations.py",  True),
    (6, "Sales Forecasting",           "scripts/step6_forecasting.py",     True),
    (7, "Excel Report",                "scripts/step7_excel_report.py",    True),
]

def run(num, name, script, include_mysql=False):
    path = os.path.join(BASE, script)
    is_mysql = "mysql" in script.lower()
    if is_mysql and not include_mysql:
        print(f"\n  ⏭   Step {num}: {name}  [SKIPPED — pass --mysql to enable]")
        return None

    print(f"\n{'▶'*2}  Step {num}: {name}")
    print("  " + "─" * 54)
    t0 = time.time()
    result = subprocess.run([sys.executable, path], cwd=BASE)
    elapsed = time.time() - t0

    if result.returncode == 0:
        print(f"\n  ✓  Completed in {elapsed:.1f}s")
        return True
    else:
        print(f"\n  ✗  FAILED (exit {result.returncode}) after {elapsed:.1f}s")
        return False

def main():
    parser = argparse.ArgumentParser(description="Smart Sales Insights Pipeline")
    parser.add_argument("--mysql", action="store_true",
                        help="Include Step 3 (MySQL loading)")
    parser.add_argument("--step", type=int, default=None,
                        help="Run only a specific step number")
    args = parser.parse_args()

    print("\n" + "=" * 58)
    print("    SMART SALES INSIGHTS — PIPELINE RUNNER")
    print("=" * 58)
    if args.step:
        print(f"    Mode  : Single step ({args.step})")
    else:
        print(f"    Mode  : Full pipeline")
    print(f"    MySQL : {'Enabled' if args.mysql else 'Skipped (--mysql to enable)'}")
    print("=" * 58)

    results = []
    pipeline_start = time.time()

    for num, name, script, default_on in STEPS:
        if args.step and num != args.step:
            continue
        ok = run(num, name, script, include_mysql=args.mysql)
        results.append((num, name, ok))
        if ok is False:
            print(f"\n  Pipeline halted at Step {num}.")
            break

    total_time = time.time() - pipeline_start

    print("\n\n" + "=" * 58)
    print("    PIPELINE SUMMARY")
    print("=" * 58)
    for num, name, ok in results:
        if ok is True:   sym = "✓ PASS"
        elif ok is False: sym = "✗ FAIL"
        else:             sym = "⏭ SKIP"
        print(f"  {sym}  Step {num}: {name}")

    passed = sum(1 for _,_,ok in results if ok is True)
    print(f"\n  Steps passed : {passed}/{len(results)}")
    print(f"  Total time   : {total_time:.1f}s")

    print("\n  📂  Output Locations:")
    print(f"     Cleaned Data  → data/cleaned/sales_data_cleaned.csv")
    print(f"     Forecast CSV  → data/cleaned/sales_forecast.csv")
    print(f"     Charts (10)   → reports/charts/")
    print(f"     Excel Report  → reports/excel/Smart_Sales_Insights_Report.xlsx")
    print(f"     SQL Schema    → sql/schema_and_queries.sql")
    print(f"     Power BI      → powerbi/PowerBI_Dashboard_Guide.md")
    print("=" * 58 + "\n")

if __name__ == "__main__":
    main()
