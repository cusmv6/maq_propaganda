"""
meta_publisher.py
-----------------
Módulo de Integração com a Meta Graph API (Instagram & Facebook API Container)
e Sistema de Fila Local Gratuita com acionador de Webhooks.
"""

import json
import os
import time
from datetime import datetime

QUEUE_FILE = os.path.join(os.path.dirname(__file__), "queue_db.json")

def load_queue():
    if not os.path.exists(QUEUE_FILE):
        return []
    try:
        with open(QUEUE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_queue(queue_data):
    with open(QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue_data, f, indent=2, ensure_ascii=False)

def enqueue_post(mockup_data, schedule_info, media_url=""):
    """
    Adiciona um post agendado à fila local persistente e formata o payload da Meta Graph API.
    """
    queue = load_queue()
    
    post_id = f"meta_job_{int(time.time())}"
    scheduled_timestamp = schedule_info.get("recommended_datetime")

    # Mapeamento do Payload para Meta Graph API (/v19.0/{ig-user-id}/media)
    meta_payload = {
        "instagram_container": {
            "image_url": media_url or "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?q=80&w=1200",
            "caption": mockup_data.get("caption_ig", ""),
            "user_tags": [],
            "location_id": "106297386074154", # ID da região ex: Faria Lima / Jardins
            "scheduled_publish_time": int(datetime.fromisoformat(scheduled_timestamp).timestamp()) if scheduled_timestamp else None
        },
        "webhook_callback": {
            "url": "http://localhost:5000/api/webhook/meta-dispatch",
            "event": "POST_DISPATCH_TRIGGER",
            "status": "QUEUED"
        }
    }

    job_entry = {
        "job_id": post_id,
        "created_at": datetime.now().isoformat(),
        "mockup_headline": mockup_data.get("headline"),
        "style_name": mockup_data.get("style_name"),
        "caption": mockup_data.get("caption_ig"),
        "value_anchor": mockup_data.get("value_anchor"),
        "schedule": schedule_info,
        "meta_payload": meta_payload,
        "status": "SCHEDULED", # SCHEDULED, PUBLISHED, FAILED
        "logs": [f"Agendado com sucesso para {schedule_info.get('formatted_datetime')}"]
    }

    queue.append(job_entry)
    save_queue(queue)
    return job_entry

def get_all_jobs():
    return load_queue()

def process_due_jobs():
    """
    Simulador de Cron/Worker local que verifica a fila e dispara os webhooks da Meta API.
    """
    queue = load_queue()
    now_ts = time.time()
    updated = False
    dispatched_count = 0

    for job in queue:
        if job["status"] == "SCHEDULED":
            sched_ts = job["meta_payload"]["instagram_container"]["scheduled_publish_time"]
            if sched_ts and now_ts >= sched_ts:
                # Simulação da Meta API Container Publishing Step
                job["status"] = "PUBLISHED"
                job["published_at"] = datetime.now().isoformat()
                job["logs"].append(f"Disparo executado via Meta Graph API em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
                dispatched_count += 1
                updated = True

    if updated:
        save_queue(queue)

    return {"dispatched_count": dispatched_count, "queue_length": len(queue)}

if __name__ == "__main__":
    print(f"Fila local atual: {len(load_queue())} jobs")
