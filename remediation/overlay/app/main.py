"""TallyBridge API (fictional demo). Remediated version: first-sprint fixes applied."""
import os
import sqlite3
import subprocess
from urllib.parse import urlparse

import requests
from flask import Flask, redirect, render_template_string, request, send_file

from app import settings

app = Flask(__name__)

EXPORT_DIR = "/srv/exports"
ALLOWED_PREVIEW_HOSTS = {"docs.carrier-partner.invalid"}


def get_db():
    return sqlite3.connect(settings.DB_PATH)


@app.route("/invoices")
def search_invoices():
    carrier = request.args.get("carrier", "")
    db = get_db()
    # FIXED: parameterised query
    rows = db.execute("SELECT * FROM invoices WHERE carrier = ?", (carrier,)).fetchall()
    return {"rows": rows}


@app.route("/invoices/by-id")
def invoice_by_id():
    invoice_id = request.args.get("id", "0")
    db = get_db()
    rows = db.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchall()
    return {"rows": rows}


@app.route("/export")
def export_report():
    name = os.path.basename(request.args.get("name", "report"))
    # FIXED: argument list, no shell, name reduced to a base name
    subprocess.run(["zip", "-r", f"/tmp/{name}.zip", f"/srv/reports/{name}"], check=True)
    return {"ok": True}


@app.route("/archive")
def archive():
    subprocess.run(["zip", "-r", "/tmp/archive.zip", "/srv/reports/latest"], check=True)
    return {"ok": True}


@app.route("/download")
def download():
    # FIXED: file name reduced to a base name inside a fixed directory
    return send_file(os.path.join(EXPORT_DIR, os.path.basename(request.args.get("file", ""))))


@app.route("/preview")
def preview():
    url = request.args.get("url", "")
    if urlparse(url).hostname not in ALLOWED_PREVIEW_HOSTS:
        return {"error": "host not allowed"}, 400
    # FIXED: allow-list for the host, TLS checks left on
    resp = requests.get(url, timeout=5)
    return resp.text[:500]


@app.route("/hello")
def hello():
    # NOT FIXED in this sprint (and the scanner does not report it either)
    return render_template_string("Hello " + request.args.get("name", "friend"))


@app.route("/go")
def go():
    # NOT FIXED in this sprint: redirect target still taken from the request
    return redirect(request.args.get("next", "/"))


if __name__ == "__main__":
    # NOT FIXED in this sprint: debug mode still on
    app.run(host="0.0.0.0", debug=True)
