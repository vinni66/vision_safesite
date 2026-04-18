import cv2
import os
import time
import threading
import json
import smtplib
import io
from datetime import datetime, timedelta
from flask import Flask, render_template, Response, jsonify, request
from ultralytics import YOLO
from werkzeug.utils import secure_filename
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from flask_httpauth import HTTPBasicAuth
from waitress import serve

app = Flask(__name__)
auth = HTTPBasicAuth()

# Constants
MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "best.pt")
RECORDINGS_DIR = os.path.join(os.path.dirname(__file__), "recordings")
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
INCIDENTS_DIR = os.path.join(os.path.dirname(__file__), "static", "incidents")
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "stats_history.json")

for d in [RECORDINGS_DIR, UPLOAD_DIR, INCIDENTS_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# Load Model
model = YOLO(MODEL_PATH)

@auth.verify_password
def verify_password(username, password):
    try:
        with open('config.json', 'r') as f: cfg = json.load(f)
        return username == cfg.get('admin_user') and password == cfg.get('admin_pass')
    except: return username == 'admin' and password == 'safesite123'

def is_inside(inner_box, outer_box):
    ix = (inner_box[0] + inner_box[2]) / 2
    iy = (inner_box[1] + inner_box[3]) / 2
    return (outer_box[0] <= ix <= outer_box[2]) and (outer_box[1] <= iy <= outer_box[3])

def cleanup_old_files():
    while True:
        try:
            with open('config.json', 'r') as f: cfg = json.load(f)
            days = cfg.get('retention_days', 7)
            cutoff = datetime.now() - timedelta(days=days)
            for folder in [RECORDINGS_DIR, INCIDENTS_DIR]:
                for f in os.listdir(folder):
                    fpath = os.path.join(folder, f)
                    if os.path.getmtime(fpath) < cutoff.timestamp(): os.remove(fpath)
        except: pass
        time.sleep(3600 * 12)

def log_history(stats):
    hour_key = datetime.now().strftime("%Y-%m-%d %H:00")
    history = {}
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f: history = json.load(f)
        except: pass
    history[hour_key] = stats["labels"]
    if len(history) > 24:
        history = {k: history[k] for k in sorted(history.keys())[-24:]}
    with open(HISTORY_FILE, 'w') as f: json.dump(history, f)

def send_alert_email(subject, body):
    try:
        conf_path = os.path.join(os.path.dirname(__file__), "config.json")
        if not os.path.exists(conf_path): return
        with open(conf_path, 'r') as f: cfg = json.load(f)
        if not cfg.get("enable_email"): return
        msg = MIMEMultipart(); msg['From'] = cfg['sender_email']; msg['To'] = cfg['receiver_email']; msg['Subject'] = f"[Vision Safesite] {subject}"
        msg.attach(MIMEText(body, 'plain'))
        server = smtplib.SMTP(cfg['smtp_server'], cfg['smtp_port']); server.starttls(); server.login(cfg['sender_email'], cfg['sender_password']); server.send_message(msg); server.quit()
    except Exception as e: print(f"Email alert failed: {e}")

class StreamProcessor:
    def __init__(self, stream_id, source=0):
        self.stream_id = stream_id
        self.source = source
        self.camera = None
        self.is_running = True
        self.is_recording = False
        self.video_writer = None
        self.current_frame = None
        self.annotated_frame = None
        self.lock = threading.Lock()
        self.stats = {"labels":{"Hardhat":0,"Mask":0,"NO-Hardhat":0,"NO-Mask":0,"NO-Safety Vest":0,"Person":0,"Safety Vest":0},"alerts":[], "compliance_count": 0, "violation_count": 0}
        self.last_alert_time = {"NO-Hardhat":0,"NO-Mask":0,"NO-Safety Vest":0}
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        while self.is_running:
            with self.lock: source = self.source
            self.camera = cv2.VideoCapture(source)
            fps = self.camera.get(cv2.CAP_PROP_FPS); fps = 20.0 if fps <= 0 or fps > 60 else fps
            while self.is_running:
                with self.lock:
                    if self.source != source: break
                success, frame = self.camera.read()
                if not success:
                    if isinstance(source, str) and os.path.isfile(source): self.camera.set(cv2.CAP_PROP_POS_FRAMES, 0); continue
                    time.sleep(1); break
                results = model.predict(frame, conf=0.5, verbose=False)
                counts = {label: 0 for label in self.stats["labels"]}
                new_alerts = []
                if results and len(results) > 0:
                    result = results[0]; boxes = result.boxes; people = []; pos = []; negs = []
                    ppe_map = {"NO-Hardhat":"Hardhat","NO-Mask":"Mask","NO-Safety Vest":"Safety Vest"}
                    for box in boxes:
                        l = result.names[int(box.cls[0])]; c = float(box.conf[0]); crd = box.xyxy[0].tolist()
                        if l in counts: counts[l]+=1
                        if l == "Person": people.append({"coords":crd,"conf":c})
                        elif l in ["Hardhat","Mask","Safety Vest"]: pos.append({"label":l,"coords":crd,"conf":c})
                        elif l in ["NO-Hardhat","NO-Mask","NO-Safety Vest"]: negs.append({"label":l,"coords":crd,"conf":c})
                    
                    self.stats["compliance_count"] = len(people)
                    v_count = 0
                    for n in negs:
                        h = next((p for p in people if is_inside(n["coords"], p["coords"])), None)
                        if not h or any(p for p in pos if p["label"] == ppe_map[n["label"]] and is_inside(p["coords"], h["coords"])): continue
                        v_count += 1
                        cur = time.time()
                        if n["conf"] > 0.65 and (cur - self.last_alert_time[n["label"]] > 10):
                            ts = time.strftime('%H:%M:%S'); ts_file = ts.replace(':','')
                            img_name = f"inc_cam{self.stream_id}_{n['label']}_{ts_file}.jpg"
                            cv2.imwrite(os.path.join(INCIDENTS_DIR, img_name), result.plot())
                            new_alerts.insert(0, {"message": f"[Cam {self.stream_id+1}] {n['label']}", "time": ts, "image": img_name})
                            self.last_alert_time[n["label"]] = cur
                            threading.Thread(target=send_alert_email, args=(f"Cam {self.stream_id+1} Violation: {n['label']}", f"Violation detected on Monitor {self.stream_id+1} at {ts}"), daemon=True).start()
                    
                    self.stats["violation_count"] = v_count
                    self.stats["labels"] = counts
                    if new_alerts: self.stats["alerts"] = (new_alerts + self.stats["alerts"])[:15]
                    if self.stream_id == 0 and int(time.time()) % 10 == 0: log_history(self.stats)

                annotated = results[0].plot()
                with self.lock:
                    self.current_frame = frame; self.annotated_frame = annotated
                    if self.is_recording:
                        if not self.video_writer:
                            h, w = annotated.shape[:2]; self.video_writer = cv2.VideoWriter(os.path.join(RECORDINGS_DIR, f"cam{self.stream_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"), cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
                        self.video_writer.write(annotated)
                    elif self.video_writer: self.video_writer.release(); self.video_writer = None
            self.camera.release()
    def get_frame_bytes(self):
        with self.lock: return cv2.imencode('.jpg', self.annotated_frame)[1].tobytes() if self.annotated_frame is not None else None

class MultiStreamManager:
    def __init__(self): self.streams = [StreamProcessor(0, 0), StreamProcessor(1, 1)]
    def get_stream(self, stream_id): return self.streams[stream_id] if stream_id < len(self.streams) else None

manager = MultiStreamManager()
threading.Thread(target=cleanup_old_files, daemon=True).start()

@app.route('/')
@auth.login_required
def index(): return render_template('index.html')

@app.route('/video_feed/<int:stream_id>')
def video_feed(stream_id):
    def gen():
        s = manager.get_stream(stream_id)
        while s:
            f = s.get_frame_bytes()
            if f: yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + f + b'\r\n')
            time.sleep(0.04)
    return Response(gen(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/stats')
def get_stats():
    return jsonify([{
        "labels": s.stats["labels"], "alerts": s.stats["alerts"], 
        "is_recording": s.is_recording, "source": s.source,
        "compliance": s.stats["compliance_count"], "violations": s.stats["violation_count"]
    } for s in manager.streams])

@app.route('/update_source', methods=['POST'])
def update_source():
    d = request.json; s = manager.get_stream(int(d.get('stream_id', 0)))
    if s and d.get('source') is not None:
        src = d.get('source'); s.source = int(src) if str(src).isdigit() else src; return jsonify({"status":"success"})
    return jsonify({"status":"error"}), 400

@app.route('/toggle_recording', methods=['POST'])
def toggle_recording():
    s = manager.get_stream(int(request.json.get('stream_id', 0)))
    if s: s.is_recording = not s.is_recording; return jsonify({"status":"success", "is_recording": s.is_recording})
    return jsonify({"status":"error"}), 400

@app.route('/upload_video', methods=['POST'])
def upload_video():
    sid = int(request.form.get('stream_id',0)); f = request.files.get('video')
    if f and f.filename:
        p = os.path.join(UPLOAD_DIR, secure_filename(f.filename)); f.save(p)
        s = manager.get_stream(sid); s.source = p; return jsonify({"status":"success"})
    return jsonify({"status":"error"}), 400

@app.route('/generate_report')
def generate_report():
    buf = io.BytesIO(); doc = SimpleDocTemplate(buf, pagesize=letter); els = []; styles = getSampleStyleSheet()
    els.extend([Paragraph("VISION SAFESITE - PRODUCTION REPORT", styles['Title']), Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']), Spacer(1, 20)])
    for i, s in enumerate(manager.streams):
        els.append(Paragraph(f"Monitor {i+1} Summary", styles['Heading2']))
        data = [["PPE Class", "Count"]]; [data.append([k, str(v)]) for k,v in s.stats["labels"].items()]
        t = Table(data, colWidths=[200, 100]); t.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")), ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke), ('GRID', (0,0), (-1,-1), 1, colors.grey)]))
        els.extend([t, Spacer(1, 10)])
    doc.build(els); buf.seek(0)
    return Response(buf, mimetype='application/pdf', headers={'Content-Disposition': 'attachment;filename=safety_report.pdf'})

@app.route('/api/history')
def get_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f: return jsonify(json.load(f))
    return jsonify({})

@app.route('/api/incidents')
def list_incidents(): return jsonify(sorted([f for f in os.listdir(INCIDENTS_DIR) if f.endswith('.jpg')], reverse=True)[:20])

if __name__ == '__main__':
    print("--- VISION SAFESITE PRODUCTION SERVER STARTING ---")
    serve(app, host='0.0.0.0', port=5000, threads=12)
