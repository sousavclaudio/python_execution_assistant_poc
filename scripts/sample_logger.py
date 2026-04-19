import time
from datetime import datetime

def log(level: str, message: str, step: str | None = None) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    step_part = f" | step={step}" if step else ""
    print(f"[{level}] {timestamp}{step_part} | {message}", flush=True)

def main() -> int:
    log("INFO", "Execution started", "start")
    time.sleep(1)

    log("INFO", "Python execution started", "init")
    time.sleep(1)

    log("INFO", "Loading configuration", "init")
    time.sleep(1)

    log("INFO", "Preparing transaction data", "load")
    time.sleep(1)

    log("WARN", "Optional field was not provided, using default value", "validation")
    time.sleep(1)

    log("INFO", "Processing completed successfully", "finish")
    time.sleep(1)

    log("INFO", "Execution finished", "end")

    return 0

if __name__ == "__main__":
    raise SystemExit(main())