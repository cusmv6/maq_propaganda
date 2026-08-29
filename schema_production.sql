-- ============================================================================
-- schema_production.sql
-- Arquitetura de Banco de Dados Serverless & Aprendizado Estético (Supabase PostgreSQL)
-- ============================================================================

-- 1. Fila de Agendamento Serverless Imune a Restarts de Container
CREATE TABLE IF NOT EXISTS scheduled_queue (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(100) DEFAULT 'default_user',
    nicho VARCHAR(100) NOT NULL,
    estilo_visual VARCHAR(100) NOT NULL,
    media_temp_path TEXT,
    payload_gemini JSONB NOT NULL,
    scheduled_at TIMESTAMP WITH TIME ZONE NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'published', 'failed')),
    score_24h FLOAT DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Matriz Combinada de Inteligência [Nicho + Dia da Semana + Bloco Horário + Estilo Visual]
CREATE TABLE IF NOT EXISTS hourly_ema_matrix (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nicho VARCHAR(100) NOT NULL,
    dia_semana INT NOT NULL CHECK (dia_semana BETWEEN 0 AND 6),
    bloco_horario INT NOT NULL CHECK (bloco_horario BETWEEN 0 AND 23),
    estilo_visual VARCHAR(100) NOT NULL,
    ema_score FLOAT DEFAULT 50.0,
    sample_count INT DEFAULT 1,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT unique_nicho_dia_hora_estilo UNIQUE(nicho, dia_semana, bloco_horario, estilo_visual)
);

-- 3. Gold Dataset: Referências Few-Shot contendo o payload dos 5% TOP e 5% BOTTOM
CREATE TABLE IF NOT EXISTS gold_dataset (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nicho VARCHAR(100) NOT NULL,
    estilo_visual VARCHAR(100) NOT NULL,
    quality_tag VARCHAR(10) NOT NULL CHECK (quality_tag IN ('TOP', 'BOTTOM')),
    payload_gemini JSONB NOT NULL,
    score_24h FLOAT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Índices de Alta Performance
CREATE INDEX IF NOT EXISTS idx_scheduled_queue_status_time ON scheduled_queue(status, scheduled_at);
CREATE INDEX IF NOT EXISTS idx_ema_matrix_nicho_dia ON hourly_ema_matrix(nicho, dia_semana);
CREATE INDEX IF NOT EXISTS idx_gold_dataset_nicho_tag ON gold_dataset(nicho, quality_tag);
