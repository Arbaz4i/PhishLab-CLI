[README.md](https://github.com/user-attachments/files/36076286/README.md)
# PhishLab-CLI
Security: PhishLab records training choices only. It does not collect passwords, OTPs, PINs, or payment information, and it does not provide public phishing links or URL masking.

# PhishLab — Local Security Awareness Simulator

PhishLab is a beginner-friendly, localhost-only training app with 50 awareness scenarios. It teaches users to identify suspicious messages and records only a fixed multiple-choice response.

## Safety by design

- No password, username, OTP, PIN, payment, or recovery-code fields.
- No credential capture or credential logging.
- No real-service login clones or deceptive URL masking.
- No public tunnel configuration.
- Direct Python mode binds to `127.0.0.1`.
- Docker Compose publishes port 5000 only on host loopback (`127.0.0.1`).

Use only on a computer and accounts you control. Do not change the bind address or publish the port publicly.

## Requirements

- Python 3.10+
- pip
- Optional: Docker Desktop / Docker Engine and Docker Compose

## Run with Python

### Windows PowerShell

```powershell
cd PhishLab
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### macOS / Linux

```bash
cd PhishLab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> in your browser.

## Run with Docker

```bash
docker compose up --build
```

Open <http://127.0.0.1:5000>.

Stop it with:

```bash
docker compose down
```

## Use

1. Select one of the 50 scenarios.
2. Read the simulated message description.
3. Choose the safest response.
4. Review the warning signs and key lesson.
5. Open **Results** to review the latest responses.

## Reports

Training choices are appended to `reports/simulation_events.csv`. The CSV contains timestamp, local session token, scenario ID/title, and the selected response. It does not contain credentials or free-text submissions.

To clear local training history, stop the app and delete `reports/simulation_events.csv`.

## Routes

- `/` — scenario list
- `/scenario/1` through `/scenario/50` — awareness exercises
- `/results` — local results
- `/health` — simple health status

## Troubleshooting

- If port 5000 is busy, stop the other local service using it before starting PhishLab.
- If PowerShell blocks virtual-environment activation, use Command Prompt and run `.venv\Scripts\activate.bat`.
- If Docker cannot start, confirm Docker Engine is running.

## License

Educational sample. Adapt and review before use in a classroom or organization.
