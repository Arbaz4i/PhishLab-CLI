
from __future__ import annotations

import csv
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from scenarios import SCENARIOS

BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)
EVENTS_FILE = REPORTS_DIR / "simulation_events.csv"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("PHISHLAB_SECRET", secrets.token_hex(32))
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # Small form submissions only


def record_event(scenario_id: int, answer: str) -> None:
    """Record training choices only. This app never asks for or stores passwords."""
    is_new = not EVENTS_FILE.exists()
    with EVENTS_FILE.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if is_new:
            writer.writerow(["timestamp_utc", "session_id", "scenario_id", "scenario_title", "answer"])
        writer.writerow([
            datetime.now(timezone.utc).isoformat(),
            request.cookies.get("phishlab_session", "local-session"),
            scenario_id,
            SCENARIOS[scenario_id]["title"],
            answer,
        ])


@app.after_request
def local_only_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self'; form-action 'self'; "
        "base-uri 'self'; frame-ancestors 'none'"
    )
    return response


@app.get("/")
def index():
    return render_template("index.html", scenarios=SCENARIOS)


@app.get("/scenario/<int:scenario_id>")
def scenario(scenario_id: int):
    if scenario_id not in SCENARIOS:
        abort(404)
    response = app.make_response(render_template(
        "scenario.html", scenario=SCENARIOS[scenario_id], scenario_id=scenario_id
    ))
    if not request.cookies.get("phishlab_session"):
        response.set_cookie(
            "phishlab_session", secrets.token_urlsafe(12),
            httponly=True, samesite="Lax"
        )
    return response


@app.post("/submit/<int:scenario_id>")
def submit(scenario_id: int):
    if scenario_id not in SCENARIOS:
        abort(404)

    # Deliberately accept only a fixed multiple-choice awareness response.
    answer = request.form.get("answer", "")
    allowed = {"reported", "noticed", "unsure"}
    if answer not in allowed:
        abort(400, "Choose one of the listed training responses.")

    record_event(scenario_id, answer)
    return render_template(
        "result.html",
        scenario=SCENARIOS[scenario_id],
        answer=answer,
    )


@app.get("/results")
def results():
    rows = []
    if EVENTS_FILE.exists():
        with EVENTS_FILE.open("r", newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
    return render_template("results.html", rows=rows[-200:][::-1], total=len(rows))


@app.get("/health")
def health():
    return {"status": "ok", "mode": "local-training", "stores_passwords": False}


if __name__ == "__main__":
    # Localhost only. Do not expose this training app to the public internet.
    app.run(host="127.0.0.1", port=5000, debug=False)
