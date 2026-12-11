import subprocess
import sys

from pathlib import Path

# directories
project_root = Path(__file__).resolve().parent
src_dir = project_root / "src"

# pipeline execution order
scripts = [
    "census_cleaning.py",
    "retailer_cleaning.py",
    "strategy_cleaning.py",
    "database_setup.py",
    "data_analysis.py",
    "data_validation.py",
    "visualizations.py",
    "correlation_analysis.py",
    "regression.py",
    "retailer_regression.py",
    "strategy_analysis.py"
]

print("\n--- RETAIL E-COMMERCE PROJECT PIPELINE ---")
print(f"Total scripts: {len(scripts)}")

# execute each script
for index, script in enumerate(scripts, start=1):

    script_path = src_dir / script

    print(
        f"\nSTEP {index}/{len(scripts)}: {script}",
        flush=True
    )

    if not script_path.is_file():
        raise FileNotFoundError(script_path)

    try:

        subprocess.run(
            [sys.executable, str(script_path)],
            cwd=project_root,
            check=True
        )

    except subprocess.CalledProcessError as error:

        print(f"\nPipeline failed at: {script}")
        print(f"Exit code: {error.returncode}")

        sys.exit(error.returncode)

    print(f"\nCompleted: {script}")

# execution summary
print("\n--- PIPELINE EXECUTION SUMMARY ---")
print(f"Scripts completed: {len(scripts)}/{len(scripts)}")
print("Pipeline status: SUCCESS")

print("\nRetail e-commerce project completed successfully.")