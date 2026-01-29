# voom

voom is a very simple RESTful web service that provides CRUD access to vehicle records stored in a database.  

---

## Overview

This service exposes HTTP endpoints to create, read, update, list, and delete vehicles from the database, handling logic to ensure that the CRUD rules accepy data in accordance with the client-server contract of data handling.

**Tech stack:**
- Pytest (for testing)
- Python 3
- FastAPI
- SQLite
---


## API Endpoints

| Method | Endpoint            | Description                         |
|------:|---------------------|-------------------------------------|
| GET   | `/vehicle`          | List all vehicles                   |
| POST  | `/vehicle`          | Create a new vehicle                |
| GET   | `/vehicle/{vin}`    | Get a vehicle by VIN                |
| PUT   | `/vehicle/{vin}`    | Replace an existing vehicle         |
| DELETE| `/vehicle/{vin}`    | Delete a vehicle                    |

### Error handling
- `400 Bad Request` — malformed JSON
- `422 Unprocessable Entity` — valid JSON but invalid data
- `404 Not Found` — vehicle does not exist
- `409 Conflict` — duplicate VIN

---

## How to Run (Windows)

### 1. Create and activate the virtual environment

From the project root directory:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Note:** If PowerShell blocks script execution, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

### 3. Start the Server
```powershell
uvicorn app.main:app --reload
```

The server will start at: http://127.0.0.1:8000

You can:
- Send GET requests directly from a browser by putting in the above IP address
- Send POST, PUT, and DELETE requests using PowerShell `Invoke-WebRequest` or Postman

### 4. Run Tests
```powershell
pytest
```