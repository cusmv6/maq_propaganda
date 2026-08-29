"""
pipeline_runner.py
------------------
Pipeline Assíncrono Automatizado Ponta a Ponta para a Máquina de Propaganda Gratuita.
Integra:
[Upload] -> [AI Queue / Resiliência 429 / Fallback] -> [Motor Preditivo Horário Ótimo] ->
[Supabase Staging HTTPS Upload] -> [Meta Graph API Container Dispatch] -> [Auto-Purge Supabase (0 MB)].
"""

import time
import os
import json
from datetime import datetime
from ai_queue_manager import generate_class_a_mockups_resilient
from predictive_engine import calculate_optimal_schedule
from storage_manager import SupabaseStorageManager, SupabaseStagingMedia
from meta_publisher import enqueue_post

def run_automated_pipeline(user_media_input, quiz_data, business_type="imoveis_luxo", region_key="sp_jardins_faria_lima"):
    """
    Executa todo o pipeline de forma automatizada e assíncrona, encadeando todas as etapas sem intervenção humana.
    """
    pipeline_id = f"pipe_{int(time.time())}"
    logs = []
    
    def log_step(step_name, detail):
        msg = f"[{datetime.now().strftime('%H:%M:%S')}] {step_name}: {detail}"
        print(msg)
        logs.append(msg)

    log_step("01_START", f"Iniciando Pipeline Automatizado ID {pipeline_id}")

    # 1. ETAPA 1 & 2: Geração de Mockups com Resiliência IA (Exponential Backoff + Fallback)
    log_step("02_AI_QUEUE", "Processando diretrizes Classe A via Gemini Free Tier API com Exponential Backoff...")
    mockups, engine_source = generate_class_a_mockups_resilient(quiz_data, media_filename="midia_usuario.jpg")
    selected_mockup = mockups[0] # Seleciona automaticamente o primeiro mockup editorial
    log_step("02_AI_SUCCESS", f"Mockup selecionado: '{selected_mockup['headline']}' (Engine: {engine_source})")

    # 2. ETAPA 3: Cálculo do Horário Ótimo pelo Motor Preditivo de Tráfego Local
    log_step("03_PREDICTIVE", f"Calculando horário de menor ruído corporativo para {region_key}...")
    schedule_info = calculate_optimal_schedule(business_type, region_key)
    log_step("03_PREDICTIVE_SUCCESS", f"Horário de Impacto Máximo: {schedule_info['formatted_datetime']} (Score: {schedule_info['confidence_score']}%)")

    # 3. Composição Gráfica Editorial 1080x1350 px (Proporção 4:5)
    log_step("04_EDITORIAL_COMPOSITION", "Renderizando diagramação de alta costura (1080x1350 px — 4:5) com Pillow...")
    from editorial_compositor import EditorialCompositor
    compositor = EditorialCompositor()
    editorial_png_bytes = compositor.compose_editorial_piece(user_media_input, selected_mockup)
    log_step("04_EDITORIAL_SUCCESS", f"Mídia editorial renderizada com sucesso ({len(editorial_png_bytes)} bytes)")

    # 4. ETAPA 4 & 5: Upload Temporário Supabase -> Payload Meta API -> Auto-Purge Imediato
    log_step("05_STAGING_UPLOAD", "Criando Staging HTTPS no Supabase Storage para Meta Graph API...")
    
    meta_job = None
    staging_https_url = None

    # Utiliza o Context Manager para garantir Auto-Purge (0 MB consumo de storage)
    with SupabaseStagingMedia(editorial_png_bytes, file_name=f"{pipeline_id}.png") as https_url:
        staging_https_url = https_url
        log_step("05_STAGING_URL", f"Public HTTPS URL gerada: {https_url}")

        # Envia o container para a Meta Graph API com o link público temporário
        log_step("05_META_DISPATCH", "Enviando Container Object para a Meta Graph API (/v19.0/ig_user/media)...")
        meta_job = enqueue_post(selected_mockup, schedule_info, media_url=https_url)
        log_step("05_META_SUCCESS", f"Agendamento confirmado no Meta Queue! ID: {meta_job['job_id']}")

    log_step("06_AUTO_PURGE", "Auto-Purge executado com sucesso no Supabase. Storage utilizado final: 0 MB.")

    return {
        "status": "COMPLETED",
        "pipeline_id": pipeline_id,
        "engine_source": engine_source,
        "selected_mockup": selected_mockup,
        "schedule": schedule_info,
        "staging_url_used": staging_https_url,
        "meta_job": meta_job,
        "storage_consumed": "0 MB (Auto-Purged)",
        "logs": logs
    }


if __name__ == "__main__":
    test_quiz = {
        "nicho": "Imóveis de Luxo",
        "estilo": "Quiet Luxury",
        "ancoragem": "Exclusividade",
        "regiao": "SP - Jardins / Faria Lima"
    }
    result = run_automated_pipeline(b"BINARY_IMAGE_DATA", test_quiz, "imoveis_luxo", "sp_jardins_faria_lima")
    print(json.dumps(result, indent=2, ensure_ascii=False))
