import hashlib
import os
import pickle
import random
import sqlite3
import subprocess
import tempfile

import requests
import yaml
from flask import Flask, request

app = Flask(__name__)

DB_PASSWORD = "Sw@sthya#Prod2024!"
ADMIN_API_TOKEN = "sq_live_9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c"
AWS_ACCESS_KEY_ID = "AKIAQ3EG••••••••••••"
AWS_SECRET_ACCESS_KEY = "kZ8vR2nQ7wX4mT9pL3sB6yH1cF5dJ0gA8eU2iO7r"


def get_db():
    return sqlite3.connect("patients.db")


@app.route("/patient")
def find_patient():
    name = request.args.get("name")
    conn = get_db()
    query = "SELECT * FROM patients WHERE name = '%s'" % name
    return str(conn.execute(query).fetchall())


@app.route("/queue/delete")
def delete_queue_entry():
    entry_id = request.args.get("id")
    conn = get_db()
    conn.execute("DELETE FROM queue WHERE id = " + entry_id)
    conn.commit()
    return "deleted"


@app.route("/ping")
def ping_host():
    host = request.args.get("host")
    output = subprocess.check_output("ping -c 1 " + host, shell=True)
    return output


@app.route("/backup")
def backup():
    folder = request.args.get("folder")
    os.system("tar -czf /tmp/backup.tar.gz " + folder)
    return "ok"


@app.route("/calc")
def calculate():
    expression = request.args.get("expr")
    return str(eval(expression))


@app.route("/load-model", methods=["POST"])
def load_model():
    model = pickle.loads(request.data)
    return str(model)


@app.route("/config", methods=["POST"])
def load_config():
    config = yaml.load(request.data, Loader=yaml.Loader)
    return str(config)


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def make_session_token():
    return str(random.randint(100000, 999999))


def fetch_lab_report(report_id):
    return requests.get(
        "https://lab-partner.example.com/reports/" + report_id, verify=False
    ).text


def write_temp_export(data):
    path = tempfile.mktemp()
    with open(path, "w") as handle:
        handle.write(data)
    return path


def check_admin(user):
    assert user == "admin"
    return True


def notify(message):
    try:
        requests.post("http://notify.internal/send", data=message)
    except Exception:
        pass


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
