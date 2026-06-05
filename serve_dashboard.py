from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    # Read and serve your dashboard directly into the web browser securely
    with open("dashboard.html", "r", encoding="utf-8") as f:
        return f.read()

if __name__ == '__main__':
    print("\n>>> Secure Local Web Server Initialized at http://127.0.0.1:8000")
    app.run(host='127.0.0.1', port=8000)