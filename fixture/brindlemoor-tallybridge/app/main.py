"""TallyBridge API (fictional demo, deliberately flawed)."""
import sqlite3
import subprocess

import requests
from flask import Flask, redirect, render_template_string, request, send_file

from app import settings

app = Flask(__name__)


def get_db():
    return sqlite3.connect(settings.DB_PATH)


@app.route("/invoices")
def search_invoices():
    carrier = request.args.get("carrier", "")
    db = get_db()
    # FLAW: SQL built by string formatting from a query parameter
    rows = db.execute(f"SELECT * FROM invoices WHERE carrier = '{carrier}'").fetchall()
    return {"rows": rows}


@app.route("/invoices/by-id")
def invoice_by_id():
    invoice_id = request.args.get("id", "0")
    db = get_db()
    # SAFE LOOKALIKE: parameterised query
    rows = db.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchall()
    return {"rows": rows}


@app.route("/export")
def export_report():
    name = request.args.get("name", "report")
    # FLAW: shell command built from a request parameter
    subprocess.run(f"zip -r /tmp/{name}.zip /srv/reports/{name}", shell=True, check=True)
    return {"ok": True}


@app.route("/archive")
def archive():
    # SAFE LOOKALIKE: argument list, no shell
    subprocess.run(["zip", "-r", "/tmp/archive.zip", "/srv/reports/latest"], check=True)
    return {"ok": True}


@app.route("/download")
def download():
    # FLAW: file path straight from the request
    return send_file(request.args.get("file"))


@app.route("/preview")
def preview():
    # FLAW: server fetches a URL taken from the request, with TLS checks off
    resp = requests.get(request.args.get("url"), verify=False, timeout=5)
    return resp.text[:500]


@app.route("/hello")
def hello():
    # FLAW: template built from request input
    return render_template_string("Hello " + request.args.get("name", "friend"))


@app.route("/go")
def go():
    # FLAW: redirect target taken from the request
    return redirect(request.args.get("next", "/"))


if __name__ == "__main__":
    # FLAW: debug mode on
    app.run(host="0.0.0.0", debug=True)
