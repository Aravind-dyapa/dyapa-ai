from flask import Flask, render_template, request, jsonify
from agent_core import run_agent

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.json
    message = data.get("message")

    reply = run_agent(message)

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)