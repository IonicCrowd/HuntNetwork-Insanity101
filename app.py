
from flask import Flask, render_template, request, redirect, session
from flask_socketio import SocketIO, emit
import json, os

app = Flask(__name__)
app.secret_key = "contractnetwork"
socketio = SocketIO(app)

USERS="users.json"
CONTRACTS="contracts.json"
HISTORY="history.json"
INTEL="intel.json"

def load(path, default):
    if not os.path.exists(path):
        with open(path,"w") as f:
            json.dump(default,f,indent=2)
    with open(path) as f:
        return json.load(f)

def save(path,data):
    with open(path,"w") as f:
        json.dump(data,f,indent=2)

@app.route("/", methods=["GET","POST"])
def login():
    users=load(USERS,{})
    if request.method=="POST":
        u=request.form["username"]
        p=request.form["password"]
        if u in users and users[u]["password"]==p:
            session["user"]=u
            return redirect("/dashboard")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    contracts=load(CONTRACTS,[])
    return render_template("dashboard.html",contracts=contracts,user=session["user"])

@app.route("/add", methods=["POST"])
def add():
    if "user" not in session:
        return redirect("/")
    contracts=load(CONTRACTS,[])
    new={
        "target":request.form["target"],
        "bounty":int(request.form["bounty"])
    }
    contracts.append(new)
    save(CONTRACTS,contracts)
    socketio.emit("new_contract", new)
    return redirect("/dashboard")

@app.route("/claim/<int:i>")
def claim(i):
    if "user" not in session:
        return redirect("/")
    contracts=load(CONTRACTS,[])
    history=load(HISTORY,[])
    if i < len(contracts):
        c=contracts.pop(i)
        c["hunter"]=session["user"]
        history.append(c)
        save(CONTRACTS,contracts)
        save(HISTORY,history)
        socketio.emit("contract_claimed", c)
    return redirect("/dashboard")

@app.route("/target/<name>")
def target(name):
    intel=load(INTEL,[])
    entry=None
    for i in intel:
        if i["target"]==name:
            entry=i
    return render_template("target.html",entry=entry)

@app.route("/leaderboard")
def leaderboard():
    history=load(HISTORY,[])
    board={}
    for h in history:
        board[h["hunter"]]=board.get(h["hunter"],0)+h["bounty"]
    return render_template("leaderboard.html",board=board)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__=="__main__":
    socketio.run(app, host="0.0.0.0", port=5000)
