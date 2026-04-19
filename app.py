from flask import Flask, render_template, request, jsonify
import subprocess
import threading
import uuid
import sys
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / "scripts"

SCRIPT_CATALOG = {
    "sample_logger": {
        "label": "Sample Logger",
        "filename": "sample_logger.py",
        "description": "Simulates governed execution with structured logs."
    },
    "file_processor": {
        "label": "File Processor Demo",
        "filename": "file_processor.py",
        "description": "Simulates file processing with logs."
    }
}

executions = {}

USE_UIPATH = os.getenv("USE_UIPATH", "false").lower() == "true"

UIPATH_ACCOUNT_LOGICAL_NAME = os.getenv("UIPATH_ACCOUNT_LOGICAL_NAME", "")
UIPATH_TENANT_LOGICAL_NAME = os.getenv("UIPATH_TENANT_LOGICAL_NAME", "")
UIPATH_CLIENT_ID = os.getenv("UIPATH_CLIENT_ID", "")
UIPATH_CLIENT_SECRET = os.getenv("UIPATH_CLIENT_SECRET", "")
UIPATH_FOLDER_ID = os.getenv("UIPATH_FOLDER_ID", "")
UIPATH_QUEUE_NAME = os.getenv("UIPATH_QUEUE_NAME", "PythonExecutionLogs")

_uipath_token_cache = {
    "access_token": None
}


def get_uipath_cloud_base_url() -> str:
    return (
        f"https://cloud.uipath.com/"
        f"{UIPATH_ACCOUNT_LOGICAL_NAME}/"
        f"{UIPATH_TENANT_LOGICAL_NAME}"
    )


def get_uipath_token_url() -> str:
    return "https://cloud.uipath.com/identity_/connect/token"


def validate_uipath_config() -> None:
    required = {
        "UIPATH_ACCOUNT_LOGICAL_NAME": UIPATH_ACCOUNT_LOGICAL_NAME,
        "UIPATH_TENANT_LOGICAL_NAME": UIPATH_TENANT_LOGICAL_NAME,
        "UIPATH_CLIENT_ID": UIPATH_CLIENT_ID,
        "UIPATH_CLIENT_SECRET": UIPATH_CLIENT_SECRET,
        "UIPATH_FOLDER_ID": UIPATH_FOLDER_ID,
        "UIPATH_QUEUE_NAME": UIPATH_QUEUE_NAME,
    }

    missing = [key for key, value in required.items() if not value]
    if missing:
        raise RuntimeError(
            f"Missing UiPath configuration: {', '.join(missing)}"
        )


def get_uipath_access_token() -> str:
    if _uipath_token_cache["access_token"]:
        return _uipath_token_cache["access_token"]

    validate_uipath_config()

    payload = {
        "grant_type": "client_credentials",
        "client_id": UIPATH_CLIENT_ID,
        "client_secret": UIPATH_CLIENT_SECRET,
        "scope": "OR.Queues OR.Folders"
    }

    response = requests.post(
        get_uipath_token_url(),
        data=payload,
        timeout=30
    )
    response.raise_for_status()

    token_data = response.json()
    access_token = token_data["access_token"]
    _uipath_token_cache["access_token"] = access_token
    return access_token


def get_uipath_headers() -> dict:
    access_token = get_uipath_access_token()
    return {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-UIPATH-OrganizationUnitId": str(UIPATH_FOLDER_ID),
    }


def send_log_to_uipath_queue(level: str, message: str, step: str = "") -> None:
    """
    Sends an event to a UiPath Cloud queue.
    This is the recommended real integration path for the POC.
    """
    url = (
        f"{get_uipath_cloud_base_url()}/odata/"
        f"QueueItems/UiPathODataSvc.AddQueueItem"
    )

    payload = {
        "itemData": {
            "Name": UIPATH_QUEUE_NAME,
            "Priority": "Normal",
            "SpecificContent": {
                "level": level,
                "message": message,
                "step": step
            }
        }
    }

    response = requests.post(
        url,
        json=payload,
        headers=get_uipath_headers(),
        timeout=30
    )
    response.raise_for_status()


def extract_step_from_log(line: str) -> str:
    marker = "step="
    if marker not in line:
        return ""

    try:
        start = line.index(marker) + len(marker)
        end = line.find(" |", start)
        if end == -1:
            return line[start:].strip()
        return line[start:end].strip()
    except Exception:
        return ""


def should_send_checkpoint(line: str) -> bool:
    """
    Keeps the POC cleaner by sending only key checkpoints.
    """
    important_markers = [
        "Execution started",
        "Execution finished",
        "[WARN]",
        "[ERROR]",
        "Processing completed successfully"
    ]
    return any(marker in line for marker in important_markers)


def detect_level(line: str) -> str:
    if "[ERROR]" in line:
        return "Error"
    if "[WARN]" in line:
        return "Warn"
    return "Info"


def stream_process(job_id: str, command: list[str]) -> None:
    process = None

    try:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            cwd=str(BASE_DIR)
        )

        executions[job_id]["status"] = "running"
        executions[job_id]["pid"] = process.pid

        assert process.stdout is not None

        for line in process.stdout:
            line = line.rstrip()

            if not line:
                continue

            executions[job_id]["logs"].append(line)

            if USE_UIPATH and should_send_checkpoint(line):
                try:
                    send_log_to_uipath_queue(
                        level=detect_level(line),
                        message=line,
                        step=extract_step_from_log(line)
                    )
                    executions[job_id]["logs"].append(
                        f"[INFO] UiPath queue event published for checkpoint."
                    )
                except Exception as api_exc:
                    executions[job_id]["logs"].append(
                        f"[ERROR] Failed to publish event to UiPath: {api_exc}"
                    )

        return_code = process.wait()
        executions[job_id]["return_code"] = return_code
        executions[job_id]["status"] = "completed" if return_code == 0 else "failed"

    except Exception as exc:
        executions[job_id]["logs"].append(f"[ERROR] Execution failed: {exc}")
        executions[job_id]["status"] = "failed"
        executions[job_id]["return_code"] = -1

    finally:
        executions[job_id]["finished"] = True


@app.get("/")
def index():
    return render_template("index.html", scripts=SCRIPT_CATALOG)


@app.post("/execute")
def execute():
    payload = request.get_json(force=True)

    script_key = payload.get("script")
    input_value = payload.get("input_value", "").strip()

    if script_key not in SCRIPT_CATALOG:
        return jsonify({"error": "Invalid script"}), 400

    script_meta = SCRIPT_CATALOG[script_key]
    script_path = SCRIPTS_DIR / script_meta["filename"]

    if not script_path.exists():
        return jsonify({"error": "Script not found"}), 500

    job_id = str(uuid.uuid4())

    executions[job_id] = {
        "job_id": job_id,
        "script": script_key,
        "status": "queued",
        "logs": [
            f"[INFO] Assistant accepted request for '{script_meta['label']}'",
            "[INFO] Starting governed execution..."
        ],
        "finished": False,
        "return_code": None,
        "pid": None
    }

    command = [sys.executable, str(script_path)]

    if input_value:
        command.extend(["--input", input_value])

    thread = threading.Thread(
        target=stream_process,
        args=(job_id, command),
        daemon=True
    )
    thread.start()

    return jsonify({"job_id": job_id})


@app.get("/status/<job_id>")
def status(job_id: str):
    job = executions.get(job_id)

    if not job:
        return jsonify({"error": "Job not found"}), 404

    return jsonify(job)


if __name__ == "__main__":
    app.run(debug=True)