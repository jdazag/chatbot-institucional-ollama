from flask import Flask, render_template, request, Response, jsonify, session
import requests
import json
import whisper
import tempfile
import os

app = Flask(__name__)
app.secret_key = "clave-segura"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"

# Cargamos Whisper (solo una vez)
whisper_model = whisper.load_model("small")

# ---------- Función: streaming desde Ollama ----------
def stream_from_ollama(prompt, history):
    conversation = "\n".join([f"Usuario: {m['user']}\nAsistente: {m['bot']}" for m in history])
    full_prompt = f"{conversation}\nUsuario: {prompt}\nAsistente:"

    response = requests.post(
        OLLAMA_URL,
        json={"model": MODEL, "prompt": full_prompt, "stream": True},
        stream=True,
    )

    for line in response.iter_lines():
        if line:
            data = json.loads(line.decode("utf-8"))
            if "response" in data:
                yield data["response"]
            if data.get("done"):
                break

# ---------- Rutas ----------
@app.route("/")
def index():
    if "history" not in session:
        session["history"] = []
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message")
    history = session.get("history", [])

    def generate():
        bot_response = ""
        for chunk in stream_from_ollama(user_input, history):
            bot_response += chunk
            yield chunk

        history.append({"user": user_input, "bot": bot_response})
        session["history"] = history

    return Response(generate(), mimetype="text/plain")

@app.route("/audio", methods=["POST"])
def audio():
    if "file" not in request.files:
        return jsonify({"error": "No audio file"}), 400

    file = request.files["file"]
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        file.save(tmp.name)
        result = whisper_model.transcribe(tmp.name)
        text = result["text"]
    os.remove(tmp.name)
    return jsonify({"text": text})

@app.route("/clear", methods=["POST"])
def clear_chat():
    session.pop("history", None)
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=True)
