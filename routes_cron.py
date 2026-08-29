"""
routes_cron.py
--------------
Módulo de Automação & Endpoints de Cron Seguros com Autenticação por Bearer Token.
Permite gatilhos externos gratuitos (cron-job.org / GitHub Actions) imunes ao sleep mode do Render/Vercel.
Possui camada de resiliência com isolamento de falhas por item de fila.
"""

import os
import json
import time
import traceback
from datetime import datetime
from queue_manager import ServerlessQueueManager
from storage_manager import SupabaseStagingMedia
from meta_publisher import enqueue_post as meta_dispatch_post
from feedback_engine import process_feedback_cycle, load_learned_weights
from data_compressor import DataCompressor

CRON_SECRET = os.environ.get("CRON_SECRET", "haute_luxury_secret_2026")

def validate_bearer_token(auth_header):
    """
    Valida o cabeçalho Authorization: Bearer <CRON_SECRET>.
    """
    if not auth_header:
        return False
    parts = auth_header.strip().split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1] == CRON_SECRET
    return False

def handle_cron_process_queue(auth_header):
    """
    Endpoint POST /api/cron/process-queue
    Processa atômica e simultaneamente os posts da fila usando a RPC claim_next_pending_post (FOR UPDATE SKIP LOCKED)
    e validação prévia de token Meta.
    """
    if not validate_bearer_token(auth_header):
        return 401, {"status": "error", "message": "Unauthorized. Token Bearer CRON_SECRET inválido."}

    from queue_manager import claim_next_post
    qm = ServerlessQueueManager()
    
    processed_count = 0
    failed_count = 0
    results = []

    print(f"=== [Cron Queue Worker Atômico] Iniciando captura de jobs via RPC ===")

    while True:
        # Captura atômica com FOR UPDATE SKIP LOCKED no PostgreSQL
        post, auth_valid = claim_next_post()
        if not post:
            break # Nenhum job pendente

        post_id = post.get("id") or post.get("job_id")

        if not auth_valid:
            failed_count += 1
            results.append({"post_id": post_id, "status": "FAILED_AUTH", "error": "Token Meta expirado ou revogado"})
            continue

        mockup_data = post.get("payload_gemini") or {
            "headline": post.get("mockup_headline", "Mockup Editorial"),
            "caption_ig": post.get("caption", "Quiet Luxury Design")
        }
        schedule_info = post.get("schedule") or {"formatted_datetime": datetime.now().strftime("%d/%m/%Y às %H:%M")}
        
        try:
            print(f"[Cron Worker] Processando post {post_id}...")
            
            # 1. Upload Staging -> Meta Graph API Container -> Auto-Purge
            with SupabaseStagingMedia(b"BINARY_STAGING_MEDIA", file_name=f"cron_{post_id}.jpg") as https_url:
                print(f"[Cron Worker] Staging HTTPS gerado: {https_url}")
                meta_job = meta_dispatch_post(mockup_data, schedule_info, media_url=https_url)
            
            # 2. Marca status como Published no Supabase PostgreSQL
            qm.update_post_status(post_id, "published", score_24h=0.0)
            processed_count += 1
            results.append({"post_id": post_id, "status": "PUBLISHED", "job_id": meta_job.get("job_id")})
            print(f"[Cron Worker] SUCESSO: Post {post_id} publicado!")

        except Exception as e:
            failed_count += 1
            err_details = str(e)
            print(f"[Cron Worker Exception] Falha no post {post_id}: {err_details}. Registrando status 'failed'...")
            qm.update_post_status(post_id, "failed")
            results.append({"post_id": post_id, "status": "FAILED", "error": err_details})
            continue

    summary = {
        "status": "success",
        "timestamp": datetime.now().isoformat(),
        "processed_count": processed_count,
        "failed_count": failed_count,
        "results": results
    }
    return 200, summary


def handle_cron_sync_insights(auth_header):
    """
    Endpoint POST /api/cron/sync-insights
    Sincroniza as métricas de 24h da Meta API, recalibra a matriz EMA e executa o Lazy Purge.
    """
    if not validate_bearer_token(auth_header):
        return 401, {"status": "error", "message": "Unauthorized. Token Bearer CRON_SECRET inválido."}

    print("=== [Cron Insights & Compression Worker] Iniciando Sincronização ===")
    
    # 1. Executa ciclo de feedback em amostra ativa
    qm = ServerlessQueueManager()
    all_jobs = qm.get_all_jobs()
    evaluated_jobs = 0

    for j in all_jobs:
        if j.get("status") == "PUBLISHED":
            try:
                sample = {
                    "job_id": j.get("id"),
                    "schedule": {"business_label": "imoveis_luxo", "formatted_datetime": "28/08/2026 às 21:15"}
                }
                process_feedback_cycle(sample)
                evaluated_jobs += 1
            except Exception as e:
                print(f"[Insights Error] Erro ao sincronizar job {j.get('id')}: {e}")

    # 2. Executa a Síntese Semanal e Lazy Purge
    compressor = DataCompressor()
    compression_report = compressor.run_weekly_synthesis()

    summary = {
        "status": "success",
        "timestamp": datetime.now().isoformat(),
        "jobs_evaluated_24h": evaluated_jobs,
        "compression_report": compression_report
    }
    return 200, summary
