import subprocess
import sys
import time
from pathlib import Path


def run_warehouse_pipeline():

    pipeline_scripts = ['extract_warehouse_staging.py',
    'load_warehouse_dimensions.py',
    'load_warehouse_fact_trades.py']


    print(f"Running orchestrator: {Path(__file__).resolve()}")

    etl_directory = Path(__file__).resolve().parent


    pipeline_start_time = time.perf_counter()

    try:

        for script_name in pipeline_scripts:
            script_path = etl_directory / script_name

            print(f"Starting: {script_name}")

            subprocess.run(
                [sys.executable, str(script_path)],
                check=True,
                cwd=etl_directory.parent,
            )

            print(f"Completed: {script_name}")



        pipeline_duration = time.perf_counter() - pipeline_start_time

        print(f"Warehouse pipeline completed in {pipeline_duration:.2f} seconds")

    except subprocess.CalledProcessError as error:

            pipeline_duration = time.perf_counter() - pipeline_start_time

            print(
                f"Pipeline failed while running {script_name} "
                f"after {pipeline_duration:.2f} seconds. "
                f"Exit code: {error.returncode}"
            )
            raise SystemExit(error.returncode)

if __name__ == "__main__":

    run_warehouse_pipeline()