# Python Execution Assistant (POC)

A lightweight assistant for governed execution of Python automations with real-time log streaming and integration-ready architecture for UiPath Orchestrator.

---

## 🚀 Overview

This project demonstrates a **hybrid automation model**, where Python is used for execution flexibility while maintaining **governance and observability principles inspired by enterprise RPA platforms**.

---

## 🏗️ Architecture

```text
User (Web UI)
        ↓
Python Execution Assistant (Flask)
        ↓
Script Execution (subprocess)
        ↓
Structured Logs (stdout)
        ↓
UI + (Future) Orchestrator Integration
```

---

## ⚙️ Features

- Script catalog (controlled execution)  
- Real-time log streaming  
- Structured logs (INFO / WARN / ERROR)  
- Status tracking (queued, running, completed, failed)  
- Execution isolation via subprocess  
- Ready-to-integrate Orchestrator bridge  

---

## 📂 Project Structure

```bash
python_execution_assistant_poc/
├── app.py
├── requirements.txt
├── scripts/
│   ├── sample_logger.py
│   └── file_processor.py
├── templates/
│   └── index.html
└── README.md
```

---

## ▶️ Running the Project

### 1. Create virtual environment

```bash
python -m venv .venv
```

### 2. Activate environment

**Windows**
```bash
.venv\Scripts\activate
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run application

```bash
python app.py
```

### 5. Open in browser

```bash
http://127.0.0.1:5000
```

---

## 📊 Example Execution Flow

```bash
[INFO] Execution started
[INFO] Loading configuration
[WARN] Optional field missing
[INFO] Processing completed
[INFO] Execution finished
```

---

## 🔗 UiPath Integration (Next Step)

This project is designed to integrate with UiPath by:

- Sending execution events to Orchestrator  
- Maintaining governance through UiPath  
- Using Python as an execution layer  

---

## 🚀 Vision

This POC represents a step towards:

- Hybrid Automation Architecture  
- RPA + Python integration  
- Flexible execution with enterprise governance  

---

## 👤 Author

**Claudio Veras**  
Senior RPA Developer | Automation Engineer | .NET | Python | UiPath
