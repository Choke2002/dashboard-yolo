import cv2
import base64
import time
import numpy as np
from ultralytics import YOLO
from app.db.database import save_count

model = YOLO("yolo11n.pt")

track_history = {}
counted_ids = set()

in_count = 0
out_count = 0

last_time = time.time()
fps = 0

LINE_Y_RATIO = 0.55


def detect_base64_image(data_url):
    global in_count, out_count, last_time, fps

    header, encoded = data_url.split(",", 1)
    img_bytes = base64.b64decode(encoded)

    np_arr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    h, w, _ = frame.shape
    line_y = int(h * LINE_Y_RATIO)

    now = time.time()
    dt = now - last_time
    last_time = now

    if dt > 0:
        fps = 1 / dt

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        classes=[0],
        conf=0.35,
        iou=0.5,
        verbose=False
    )

    person_count = 0

    if results[0].boxes is not None:
        boxes = results[0].boxes

        if boxes.id is not None:
            ids = boxes.id.cpu().numpy().astype(int)
            xyxy = boxes.xyxy.cpu().numpy()

            person_count = len(ids)

            for box, track_id in zip(xyxy, ids):
                x1, y1, x2, y2 = box.astype(int)

                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)

                if track_id not in track_history:
                    track_history[track_id] = []

                track_history[track_id].append(cy)

                if len(track_history[track_id]) > 5:
                    track_history[track_id] = track_history[track_id][-5:]

                if len(track_history[track_id]) >= 2 and track_id not in counted_ids:
                    prev_y = track_history[track_id][-2]
                    curr_y = track_history[track_id][-1]

                    if prev_y < line_y <= curr_y:
                        in_count += 1
                        counted_ids.add(track_id)

                    elif prev_y > line_y >= curr_y:
                        out_count += 1
                        counted_ids.add(track_id)

                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
                cv2.circle(frame, (cx, cy), 5, (0, 255, 255), -1)

                cv2.putText(
                    frame,
                    f"ID {track_id}",
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 0, 0),
                    2
                )

    current_people = person_count

    cv2.line(frame, (0, line_y), (w, line_y), (0, 255, 0), 3)

    cv2.putText(
        frame,
        f"IN:{in_count} OUT:{out_count} CURRENT:{current_people} FPS:{fps:.1f}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (0, 255, 0),
        2
    )

    save_count(
        camera="mobile_camera",
        in_count=in_count,
        out_count=out_count,
        current_people=current_people
    )

    _, buffer = cv2.imencode(".jpg", frame)
    img_base64 = base64.b64encode(buffer).decode("utf-8")

    return {
        "image": "data:image/jpeg;base64," + img_base64,
        "person_count": person_count,
        "in_count": in_count,
        "out_count": out_count,
        "current_people": current_people,
        "fps": round(fps, 1)
    }
