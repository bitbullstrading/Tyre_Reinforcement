# Tyre_Reinforcement

Simple serial-based tyre/FSR data recorder.

## Setup

### 1. Create a virtual environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Windows (MinGW / Git Bash / MINGW64):

```bash
python -m venv .venv
source .venv/Scripts/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

## Run

```bash
python PROJECT11.py
```

If `python` is not recognized in MinGW, use:

```bash
py PROJECT11.py
```

## Notes

- Ensure your serial device is connected before running.
- Update the configured `port` in `PROJECT11.py` if needed for your machine.
