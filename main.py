from flask import Flask

app = Flask(__name__)

@app.route("/")
def hello():
    return "Hello from Github Cloud Run!"

@app.route("/greeting")
def greet(name: str):
    return f"Greetings from {name}"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)