import argparse
import time
from datetime import datetime

def log(level: str, message: str, step: str | None = None) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    step_part = f" | step={step}" if step else ""
    print(f"[{level}] {timestamp}{step_part} | {message}", flush=True)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="")
    args = parser.parse_args()

    input_value = args.input or "demo_input.csv"

    log("INFO", f"Received input '{input_value}'", "init")
    time.sleep(1)

    log("INFO", "Opening input source", "load")
    time.sleep(1)

    log("INFO", "Validating structure", "validation")
    time.sleep(1)

    log("INFO", "Processing 3 simulated records", "process")
    time.sleep(1)

    for record_id in range(1, 4):
        log("INFO", f"Record {record_id} processed successfully", "process")
        time.sleep(0.8)

    log("INFO", "Execution finished", "finish")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
