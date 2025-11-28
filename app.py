from flask import Flask, jsonify, request, send_from_directory, Response
from flask_cors import CORS
from werkzeug.utils import secure_filename
from pymongo import MongoClient
import os, uuid, datetime, json, queue

# --- App setup ---
app = Flask(__name__)   # ✅ fixed __name_
CORS(app)               # allow requests from React during dev

BASE_DIR = os.path.abspath(os.path.dirname(__file__))   # ✅ fixed __file_
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

# --- MongoDB setup ---
client = MongoClient("mongodb://localhost:27017/")
db = client['lost_people_db']
collection = db['missing_people']

# --- In-memory SSE clients ---
clients = set()
def push_event(payload: dict):
    dead = []
    for q in list(clients):
        try:
            q.put_nowait(payload)
        except Exception:
            dead.append(q)
    for d in dead:
        clients.discard(d)

# --- Helpers ---
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def serialize_person(person, host_url=None):
    img_url = f"{host_url}uploads/{person['photo_filename']}" if host_url else person['photo_filename']
    return {
        "id": str(person.get("_id")),
        "name": person.get("name"),
        "age": person.get("age"),
        "gender": person.get("gender"),
        "last_seen": person.get("last_seen"),
        "guardian_phone": person.get("guardian_phone"),
        "photo_url": img_url,
        "created_at": person.get("created_at").isoformat() if person.get("created_at") else None
    }

# --- Routes ---
@app.route("/", methods=["GET"])
def home():
    return "Welcome to Flask API 🎉"

@app.route("/api/ping", methods=["GET"])
def ping():
    return jsonify({"status": "ok", "message": "pong"})

@app.route("/api/missing", methods=["GET"])
def list_missing():
    people = list(collection.find().sort("created_at", -1))
    data = [serialize_person(p, request.host_url) for p in people]
    return jsonify(data)

@app.route("/api/missing", methods=["POST"])
def create_missing():
    name = request.form.get("name", "").strip()
    age = request.form.get("age", "").strip()
    gender = request.form.get("gender", "").strip()
    last_seen = request.form.get("last_seen", "").strip()
    guardian_phone = request.form.get("guardian_phone", "").strip()

    if not name:
        return jsonify({"error": "name is required"}), 400

    file = request.files.get("photo")
    if file is None or file.filename == "":
        return jsonify({"error": "photo file is required"}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "Only png/jpg/jpeg allowed"}), 400

    ext = secure_filename(file.filename).rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file.save(save_path)

    try:
        person = {
            "name": name,
            "age": int(age) if age.isdigit() else None,
            "gender": gender,
            "last_seen": last_seen,
            "guardian_phone": guardian_phone,
            "photo_filename": unique_name,
            "created_at": datetime.datetime.utcnow()
        }
        collection.insert_one(person)
        return jsonify({"ok": True, "person": serialize_person(person, request.host_url)}), 201
    except Exception as e:
        if os.path.exists(save_path):
            os.remove(save_path)
        return jsonify({"error": str(e)}), 500

@app.route("/uploads/<path:filename>", methods=["GET"])
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# --- SSE Stream ---
@app.route('/api/stream', methods=["GET"])
def stream():
    q = queue.Queue()
    clients.add(q)

    def gen():
        yield "retry: 10000\n\n"  # auto-retry
        try:
            while True:
                data = q.get()
                yield f"data: {json.dumps(data)}\n\n"
        except GeneratorExit:
            clients.discard(q)

    return Response(
        gen(),
        mimetype="text/event-stream",
        headers={
            "Access-Control-Allow-Origin": "*",  # ✅ allow React frontend
            "Cache-Control": "no-cache",         # ✅ prevent buffering
            "X-Accel-Buffering": "no"            # ✅ for nginx/proxies
        }
    )

# --- Alert Route ---
@app.route('/alert', methods=['POST'])
def alert():
    data = request.json
    name = data.get("name")
    print(f"🚨 ALERT: Missing person found -> {name}")

    payload = {
        "type": "match",
        "name": name,
        "location": "Acharya Institute of Technology",
        "ts": int(datetime.datetime.utcnow().timestamp() * 1000)
    }
    push_event(payload)

    return jsonify({"status": "alert broadcasted", **payload})

# --- Run App ---
if __name__ == "__main__":   # ✅ fixed
    print("Starting Flask app…")
    print("Available routes:")
    print(app.url_map)
    app.run(host="0.0.0.0", port=5000, debug=True)