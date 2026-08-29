"""
server.py
---------
Servidor Web e API REST da Máquina de Propaganda Gratuita.
Custo Zero de Infraestrutura.
Integração com Gemini API (Exponential Backoff), Supabase Storage Staging, Motor Preditivo e Meta Publisher.
"""

import http.server
import socketserver
import json
import os
import urllib.parse
from predictive_engine import calculate_optimal_schedule, get_best_schedule_and_style, get_winning_aesthetics_report, REGIONS_TRAFFIC_MATRIX, BUSINESS_PROFILES
from ai_queue_manager import generate_class_a_mockups_resilient
from queue_manager import enqueue_post, get_all_jobs, process_due_jobs
from pipeline_runner import run_automated_pipeline
from data_compressor import DataCompressor

PORT = 5000
PUBLIC_DIR = os.path.join(os.path.dirname(__file__), "public")

class LuxuryAppHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def send_json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self):
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            return {}
        raw_data = self.rfile.read(content_length).decode('utf-8')
        try:
            return json.loads(raw_data)
        except Exception:
            return {}

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        
        if parsed.path == "/api/metadata":
            self.send_json({
                "regions": [{"key": k, "name": v["name"]} for k, v in REGIONS_TRAFFIC_MATRIX.items()],
                "business_profiles": [{"key": k, "label": v["label"]} for k, v in BUSINESS_PROFILES.items()]
            })
            return

        if parsed.path == "/api/queue":
            process_due_jobs()
            jobs = get_all_jobs()
            self.send_json({"status": "success", "jobs": jobs})
            return

        # Serve static files
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/api/predict-schedule":
            data = self.read_json_body()
            biz = data.get("business_type", "imoveis_luxo")
            region = data.get("region_key", "sp_jardins_faria_lima")
            dt = data.get("target_date")
            result = calculate_optimal_schedule(biz, region, dt)
            self.send_json({"status": "success", "schedule": result})
            return

        if parsed.path == "/api/generate-mockups":
            data = self.read_json_body()
            quiz = data.get("quiz", {})
            media_name = data.get("media_filename", "midia_classe_a.jpg")
            mockups, engine = generate_class_a_mockups_resilient(quiz, media_name)
            self.send_json({"status": "success", "mockups": mockups, "engine_used": engine})
            return

        if parsed.path == "/api/schedule-post":
            data = self.read_json_body()
            selected_mockup = data.get("mockup")
            schedule_info = data.get("schedule")
            media_url = data.get("media_url", "")
            
            if not selected_mockup or not schedule_info:
                self.send_json({"status": "error", "message": "Dados incompletos"}, 400)
                return

            job = enqueue_post(selected_mockup, schedule_info, media_url)
            self.send_json({"status": "success", "job": job})
            return

        if parsed.path == "/api/run-automated-pipeline":
            data = self.read_json_body()
            quiz = data.get("quiz", {})
            biz = data.get("business_type", "imoveis_luxo")
            region = data.get("region_key", "sp_jardins_faria_lima")
            media_input = data.get("media_bytes", b"MOCK_USER_MEDIA")
            
            result = run_automated_pipeline(media_input, quiz, biz, region)
            self.send_json({"status": "success", "pipeline_result": result})
            return

        if parsed.path == "/api/feedback/sync":
            data = self.read_json_body()
            job_sample = data.get("job") or {
                "job_id": "meta_job_sync_1",
                "schedule": {"business_label": "imoveis_luxo", "formatted_datetime": "28/08/2026 às 21:15"}
            }
            from feedback_engine import process_feedback_cycle
            report = process_feedback_cycle(job_sample)
            self.send_json({"status": "success", "feedback_report": report})
            return

        if parsed.path == "/api/aesthetics-report":
            data = self.read_json_body()
            nicho = data.get("nicho", "imoveis_luxo")
            report = get_winning_aesthetics_report(nicho)
            self.send_json({"status": "success", "aesthetics_report": report})
            return

        if parsed.path == "/api/compress-data":
            compressor = DataCompressor()
            report = compressor.run_weekly_synthesis()
            self.send_json({"status": "success", "compression_report": report})
            return

        if parsed.path == "/api/cron/process-queue":
            auth_header = self.headers.get("Authorization", "")
            from routes_cron import handle_cron_process_queue
            code, response_data = handle_cron_process_queue(auth_header)
            self.send_json(response_data, code)
            return

        if parsed.path == "/api/cron/sync-insights":
            auth_header = self.headers.get("Authorization", "")
            from routes_cron import handle_cron_sync_insights
            code, response_data = handle_cron_sync_insights(auth_header)
            self.send_json(response_data, code)
            return

        self.send_json({"error": "Endpoint não encontrado"}, 404)

def run_server():
    os.makedirs(PUBLIC_DIR, exist_ok=True)
    with socketserver.TCPServer(("", PORT), LuxuryAppHandler) as httpd:
        print(f"==================================================")
        print(f" Máquina de Propaganda Gratuita (Resilient Edition)")
        print(f" Servidor rodando em: http://localhost:{PORT}")
        print(f"==================================================")
        httpd.serve_forever()

if __name__ == "__main__":
    run_server()
