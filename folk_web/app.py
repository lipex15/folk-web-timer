from flask import Flask, request, render_template, redirect
from datetime import datetime, timedelta
import json, os

app = Flask(__name__)

SAVE_FILE = "data.json"

# Carrega backup ao iniciar servidor
def load():
    if os.path.exists(SAVE_FILE):
        return json.load(open(SAVE_FILE))
    return {"records": []}

def save(data):
    json.dump(data, open(SAVE_FILE, "w"), indent=2)

data = load()

@app.route("/")
def index():
    now = datetime.now()
    # calcula tempo restante e organiza por ordem de respawn
    for item in data["records"]:
        resp = datetime.fromisoformat(item["respawn"])
        item["remaining"] = int((resp - now).total_seconds() // 60)

    data["records"].sort(key=lambda x: x["respawn"])  # order by respawn

    return render_template("index.html", data=data)

@app.route("/add", methods=["POST"])
def add():
    piso = request.form.get("piso")
    boss = request.form.get("boss")
    hora_kill = request.form.get("hora")

    kill = datetime.strptime(hora_kill, "%H:%M")
    kill = kill.replace(year=datetime.now().year,
                        month=datetime.now().month,
                        day=datetime.now().day)

    respawn = kill + timedelta(hours=2)

    data["records"].append({
        "piso": piso,
        "boss": boss,
        "kill": kill.isoformat(),
        "respawn": respawn.isoformat()
    })

    save(data)
    return redirect("/")

@app.route("/clear")
def clear():
    data["records"] = []
    save(data)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
