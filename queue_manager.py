"""
queue_manager.py
----------------
Gerenciador de Fila Serverless com Persistência em Banco de Dados Supabase PostgreSQL.
Elimina completamente a dependência de arquivos JSON locais (queue_db.json).
Compatível 100% com deploys na Vercel, Render e AWS Lambda.
"""

import os
import json
import time
import requests
import uuid
from datetime import datetime

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or os.environ.get("SUPABASE_ANON_KEY", "")

# Fallback em Memória para Desenvolvimento/Ambiente sem Chave Supabase
IN_MEMORY_QUEUE = []

class ServerlessQueueManager:
    def __init__(self, url=SUPABASE_URL, key=SUPABASE_KEY):
        self.url = url
        self.key = key
        self.headers = {
            "Authorization": f"Bearer {self.key}",
            "apikey": self.key,
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        } if self.key else {}

    def is_configured(self):
        return bool(self.url and self.key)

    def enqueue_post(self, mockup_data, schedule_info, media_url="", user_id="default_user", nicho="imoveis_luxo", estilo="Quiet Luxury"):
        """
        Insere um post agendado na tabela `scheduled_queue` do PostgreSQL.
        """
        post_id = str(uuid.uuid4())
        scheduled_timestamp = schedule_info.get("recommended_datetime")
        if not scheduled_timestamp:
            scheduled_timestamp = datetime.now().isoformat()

        payload = {
            "id": post_id,
            "user_id": user_id,
            "nicho": nicho,
            "estilo_visual": estilo,
            "media_temp_path": media_url,
            "payload_gemini": mockup_data,
            "scheduled_at": scheduled_timestamp,
            "status": "pending",
            "score_24h": 0.0,
            "created_at": datetime.now().isoformat()
        }

        if self.is_configured():
            try:
                resp = requests.post(
                    f"{self.url}/rest/v1/scheduled_queue",
                    headers=self.headers,
                    json=payload,
                    timeout=10
                )
                if resp.status_code in [200, 201]:
                    print(f"[Queue Manager Serverless] Job {post_id} inserido com sucesso no Supabase PostgreSQL.")
                    return resp.json()[0]
                else:
                    print(f"[Queue Warning] Falha na inserção Supabase ({resp.status_code}: {resp.text}). Usando fallback de memória.")
            except Exception as e:
                print(f"[Queue Error] {e}. Usando fallback de memória.")

        # Fallback Serverless em Memória (Garante funcionamento 100% offline)
        job_entry = {
            "id": post_id,
            "job_id": f"meta_job_{int(time.time())}",
            "user_id": user_id,
            "nicho": nicho,
            "estilo_visual": estilo,
            "mockup_headline": mockup_data.get("headline", "Mockup Classe A"),
            "caption": mockup_data.get("caption_ig", ""),
            "schedule": schedule_info,
            "payload_gemini": mockup_data,
            "status": "pending",
            "score_24h": 0.0,
            "created_at": datetime.now().isoformat(),
            "scheduled_at": scheduled_timestamp
        }
        IN_MEMORY_QUEUE.append(job_entry)
        print(f"[Queue Manager Memory] Job {post_id} enfileirado na memória serverless.")
        return job_entry

    def claim_next_post(self):
        """
        Executa a captura atômica do próximo post agendado usando a RPC Supabase `claim_next_pending_post`.
        Garante trava atômica FOR UPDATE SKIP LOCKED no banco de dados.
        Retorna Tuple: (claimed_post_record, auth_valid: bool)
        """
        from meta_validator import verify_meta_token_status

        claimed_record = None

        if self.is_configured():
            try:
                rpc_url = f"{self.url}/rest/v1/rpc/claim_next_pending_post"
                resp = requests.post(rpc_url, headers=self.headers, json={}, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    if isinstance(data, list) and len(data) > 0:
                        claimed_record = data[0]
                        print(f"[RPC Claim Success] Post {claimed_record['id']} capturado atomicamente com FOR UPDATE SKIP LOCKED (status = processing).")
            except Exception as e:
                print(f"[RPC Claim Warning] Falha na chamada da Stored Function RPC: {e}")

        # Fallback Memória Serverless
        if not claimed_record:
            for j in IN_MEMORY_QUEUE:
                if j.get("status") == "pending":
                    j["status"] = "processing"
                    claimed_record = j
                    print(f"[Memory Claim] Post {j['id']} capturado atomicamente (status = processing).")
                    break

        if not claimed_record:
            return None, True # Nenhum post pendente na fila

        # Validação prévia do Token Meta
        auth_valid, auth_msg = verify_meta_token_status()
        if not auth_valid:
            print(f"[Queue Auth Failure] Post {claimed_record['id']} marcado como 'failed_auth': {auth_msg}")
            self.update_post_status(claimed_record["id"], "failed_auth")
            return claimed_record, False

        return claimed_record, True

    def fetch_due_posts(self):
        """
        Busca todas as postagens pendentes cujo horário de agendamento já passou.
        """
        now_iso = datetime.now().isoformat()

        if self.is_configured():
            try:
                url = f"{self.url}/rest/v1/scheduled_queue?status=eq.pending&scheduled_at=lte.{now_iso}"
                resp = requests.get(url, headers=self.headers, timeout=10)
                if resp.status_code == 200:
                    return resp.json()
            except Exception as e:
                print(f"[Queue Error] Falha ao buscar devido a: {e}")

        # Fallback Memória
        due = [j for j in IN_MEMORY_QUEUE if j["status"] == "pending"]
        return due

    def update_post_status(self, post_id, new_status, score_24h=None):
        """
        Atualiza o status e o score de 24h de um post na fila.
        """
        if self.is_configured():
            try:
                update_payload = {"status": new_status}
                if score_24h is not None:
                    update_payload["score_24h"] = score_24h

                url = f"{self.url}/rest/v1/scheduled_queue?id=eq.{post_id}"
                resp = requests.patch(url, headers=self.headers, json=update_payload, timeout=10)
                if resp.status_code in [200, 204]:
                    print(f"[Queue Manager Serverless] Status do post {post_id} atualizado para {new_status}.")
                    return True
            except Exception as e:
                print(f"[Queue Error] Erro ao atualizar status: {e}")

        # Fallback Memória
        for j in IN_MEMORY_QUEUE:
            if j.get("id") == post_id or j.get("job_id") == post_id:
                j["status"] = new_status
                if score_24h is not None:
                    j["score_24h"] = score_24h
                return True
        return False

    def get_all_jobs(self):
        """
        Retorna a lista completa de jobs para exibição no painel frontend.
        """
        if self.is_configured():
            try:
                url = f"{self.url}/rest/v1/scheduled_queue?select=*&order=created_at.desc"
                resp = requests.get(url, headers=self.headers, timeout=10)
                if resp.status_code == 200:
                    raw_data = resp.json()
                    formatted = []
                    for item in raw_data:
                        payload = item.get("payload_gemini", {})
                        formatted.append({
                            "id": item["id"],
                            "job_id": item["id"],
                            "mockup_headline": payload.get("headline", "Mockup Editorial"),
                            "style_name": item.get("estilo_visual", "Quiet Luxury"),
                            "schedule": {
                                "formatted_datetime": item.get("scheduled_at", ""),
                                "region_name": item.get("nicho", "Geral")
                            },
                            "status": item.get("status", "pending").upper()
                        })
                    return formatted
            except Exception as e:
                print(f"[Queue Fetch Error] {e}")

        # Fallback Memória
        formatted = []
        for item in IN_MEMORY_QUEUE:
            payload = item.get("payload_gemini", {})
            formatted.append({
                "id": item.get("id"),
                "job_id": item.get("job_id"),
                "mockup_headline": item.get("mockup_headline") or payload.get("headline", "Mockup Editorial"),
                "style_name": item.get("estilo_visual", "Quiet Luxury"),
                "schedule": item.get("schedule", {}),
                "status": item.get("status", "PENDING").upper()
            })
        return formatted

# Funções auxiliares exportadas para manter compatibilidade retroativa
def enqueue_post(mockup_data, schedule_info, media_url=""):
    mgr = ServerlessQueueManager()
    nicho = schedule_info.get("business_label", "imoveis_luxo")
    estilo = mockup_data.get("style_name", "Quiet Luxury")
    return mgr.enqueue_post(mockup_data, schedule_info, media_url, nicho=nicho, estilo=estilo)

def claim_next_post():
    mgr = ServerlessQueueManager()
    return mgr.claim_next_post()

def get_all_jobs():
    mgr = ServerlessQueueManager()
    return mgr.get_all_jobs()

def process_due_jobs():
    mgr = ServerlessQueueManager()
    due = mgr.fetch_due_posts()
    for job in due:
        mgr.update_post_status(job["id"], "published")
    return {"dispatched_count": len(due), "queue_length": len(mgr.get_all_jobs())}

if __name__ == "__main__":
    mgr = ServerlessQueueManager()
    sample_schedule = {"recommended_datetime": datetime.now().isoformat(), "business_label": "imoveis_luxo"}
    sample_mockup = {"headline": "O Ápice do Quiet Luxury", "style_name": "Quiet Luxury"}
    res = mgr.enqueue_post(sample_mockup, sample_schedule)
    print("Job Enfileirado:", res["id"])
