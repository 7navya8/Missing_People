import cv2
import requests
import time
import threading
import face_recognition
import numpy as np
import os

# 👇 Change this to your Laptop A IP
API_BASE = "http://10.1.7.129:5000"

ALERT_API = f"{API_BASE}/alert"
MISSING_API = f"{API_BASE}/api/missing"

ALERT_COOLDOWN = 5  # seconds between alerts
last_alert_time = 0
lock = threading.Lock()

# Known encodings
known_encodings = []
known_names = []


def load_missing_people():
    """Fetch missing people images from Laptop A and encode faces."""
    global known_encodings, known_names
    try:
        resp = requests.get(MISSING_API, timeout=10)
        resp.raise_for_status()
        people = resp.json()
        print(f"[scanner] Found {len(people)} missing persons in DB")

        for p in people:
            name = p["name"]
            img_url = p["photo_url"]
            img_data = requests.get(img_url, timeout=10).content
            tmp_file = f"tmp_{name}.jpg"
            with open(tmp_file, "wb") as f:
                f.write(img_data)

            # Load face encoding
            image = face_recognition.load_image_file(tmp_file)
            encs = face_recognition.face_encodings(image)
            if len(encs) > 0:
                known_encodings.append(encs[0])
                known_names.append(name)
                print(f"[scanner] Loaded face encoding for: {name}")
            else:
                print(f"[scanner] No face found in image for {name}")

            os.remove(tmp_file)

    except Exception as e:
        print("[scanner] Failed to load missing people:", e)


def send_alert_async(name, confidence=0.9):
    """Send alert to backend without blocking webcam loop."""
    global last_alert_time
    with lock:
        current_time = time.time()
        if current_time - last_alert_time < ALERT_COOLDOWN:
            return
        last_alert_time = current_time

    def _send():
        payload = {"name": name, "confidence": confidence}
        try:
            requests.post(ALERT_API, json=payload, timeout=5)
            print(f"[scanner] ALERT sent for {name} (confidence={confidence:.2f})")
        except Exception as e:
            print("[scanner] ALERT failed:", e)

    threading.Thread(target=_send, daemon=True).start()


def main():
    load_missing_people()

    # 👇 CAMERA INDEX + BACKEND
    # Try 0 first. If you get black screen but frames are coming,
    # change 0 to 1 or 2 depending on which index works.
    cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)



    if not cap.isOpened():
        print("[scanner] Cannot open webcam")
        return

    print("[scanner] Webcam started. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()

        if not ret:
            print("[scanner] Failed to read frame")
            break

        # Convert frame to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Compare faces with tolerance = 0.6
            matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.6)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)

            name = "Unknown Person"
            confidence = 0.0

            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = known_names[best_match_index]
                    confidence = 1 - face_distances[best_match_index]  # higher = better match
                    print(f"[scanner] Match found: {name}, distance={face_distances[best_match_index]:.2f}")
                else:
                    print(f"[scanner] Unknown face, closest distance={face_distances[best_match_index]:.2f}")

            # Draw box + label
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, name, (left, top - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

            # Send alert with confidence
            send_alert_async(name, confidence)

        cv2.imshow("Webcam Scanner (press q to quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


# ✅ Correct entry point
if __name__ == "__main__":
    main()
