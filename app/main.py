from flask import Flask

app = Flask(__name__)

@app.get("/")
def home():
    return "Returns review tool: skeleton is running"