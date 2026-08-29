-- ============================================================================
-- schema_post_analytics.sql
-- Tabela de Acompanhamento de Performance & Feedback Loop (Supabase PostgreSQL)
-- ============================================================================

CREATE TABLE IF NOT EXISTS post_analytics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    post_id_meta VARCHAR(100) UNIQUE NOT NULL,
    user_id VARCHAR(100) DEFAULT 'default_user',
    timestamp_disparo TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    nicho VARCHAR(100) NOT NULL,
    regiao VARCHAR(100) NOT NULL,
    horario_disparo_hora INT NOT NULL CHECK (horario_disparo_hora BETWEEN 0 AND 23),
    score_inicial INT NOT NULL,
    
    -- Métricas de 24h capturadas via Meta Insights API
    impressions INT DEFAULT 0,
    reach INT DEFAULT 0,
    saved INT DEFAULT 0,
    shares INT DEFAULT 0,
    comments INT DEFAULT 0,
    likes INT DEFAULT 0,
    
    -- Pontuação de Engajamento Ponderada para a Classe A
    weighted_engagement_score FLOAT DEFAULT 0.0,
    
    -- Status do ciclo de aprendizado
    status VARCHAR(30) DEFAULT 'PENDING_EVALUATION', -- PENDING_EVALUATION, EVALUATED, FAILED
    evaluated_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Índices para otimização do cálculo de Média Móvel Exponencial (EMA)
CREATE INDEX IF NOT EXISTS idx_post_analytics_nicho_hora ON post_analytics(nicho, horario_disparo_hora);
CREATE INDEX IF NOT EXISTS idx_post_analytics_status ON post_analytics(status);
