# Transport & Fleet Maintenance System (with Blockchain Audit Trail)

A full-stack web application designed for government and enterprise fleet management. Features secure vehicle tracking, a blockchain-secured maintenance ledger, automated reporting, and role-based authentication.

---

## Prerequisites
- **Python 3.10+** installed on your machine.
- **Git** installed.

---

## Local Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/hariprasanth5616-del/govfleet-fullstack.git
cd govfleet-fullstack
```

### 2. Set Up a Python Virtual Environment
* **Windows (PowerShell):**
  ```bash
  python -m venv venv
  venv\Scripts\Activate
  ```
* **macOS / Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Backend Server
```bash
python backend/app.py
```
* The Flask server will start locally at `http://127.0.0.1:5000`. 
* *Note:* By default, the app automatically uses a local SQLite database (`transport_maintenance.db`), so no external database setup is required.

### 5. Open the Frontend
* Navigate to the `frontend/` folder and open **`login.html`** in your web browser.
* **Default Admin Credentials:**
  - **Username:** `admin`
  - **Password:** `password123`
