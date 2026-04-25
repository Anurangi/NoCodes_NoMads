# Decide Phase Demo

This repository contains a standalone Python PoC for the decide phase.

## Run the demo

From the repository root:

```powershell
cd c:\Users\sumala\anu\NoCodes_NoMads
python run_decide_demo.py
```

This prints a sample decision result for a demo incident.

## Run the HTTP service

Optionally, start the decide service:

```powershell
python decide_phase/api.py
```

Then send a POST request to `http://127.0.0.1:8000/decide` with JSON input.

## Run tests

```powershell
python -m unittest discover -s decide_phase/tests
```
