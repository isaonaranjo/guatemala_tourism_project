"""Run the full Guatemala tourism project pipeline.

Default behavior uses the existing raw World Bank CSV if it is already present.
Use --refresh-worldbank to download the World Bank data again.

Run from the project root:
    python src/run_project.py
    python src/run_project.py --refresh-worldbank
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_WORLD_BANK = PROJECT_ROOT / "data" / "raw" / "world_bank_tourism_indicators.csv"


def run_step(script_name: str) -> None:
    script_path = PROJECT_ROOT / "src" / script_name
    print(f"\nRunning {script_name}...")
    subprocess.run([sys.executable, str(script_path)], cwd=PROJECT_ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Guatemala tourism analysis project.")
    parser.add_argument(
        "--refresh-worldbank",
        action="store_true",
        help="Download World Bank data again before analysis.",
    )
    args = parser.parse_args()

    if args.refresh_worldbank or not RAW_WORLD_BANK.exists():
        run_step("fetch_worldbank_data.py")
    else:
        print("World Bank raw data already exists; skipping download.")

    run_step("analyze_tourism.py")
    run_step("model_tourism.py")
    run_step("build_report_docx.py")

    print("\nProject pipeline complete.")
    print(f"Figures: {PROJECT_ROOT / 'outputs' / 'figures'}")
    print(f"Tables: {PROJECT_ROOT / 'outputs' / 'tables'}")
    print(f"Presentation: {PROJECT_ROOT / 'deliverables' / 'Exploring_Guatemala_Tourism_Data_Science.pptx'}")
    print(f"Full rubric presentation: {PROJECT_ROOT / 'deliverables' / 'Guatemala_Tourism_Full_CRISP_DM_Project.pptx'}")
    print(f"Notebook: {PROJECT_ROOT / 'notebooks' / 'guatemala_tourism_analysis.ipynb'}")
    print(f"Full notebook: {PROJECT_ROOT / 'notebooks' / 'guatemala_tourism_full_project.ipynb'}")
    print(f"Word report: {PROJECT_ROOT / 'deliverables' / 'Final_Project_Report_CRISP_DM.docx'}")


if __name__ == "__main__":
    main()
