-- ============================================================================
-- schema_bayesian_update.sql
-- Adiciona colunas de controle Bayesiano para Suavização Híbrida (Bayesian Smoothing)
-- Tabela: hourly_ema_matrix
-- ============================================================================

ALTER TABLE hourly_ema_matrix 
ADD COLUMN IF NOT EXISTS real_sample_count INT DEFAULT 0,
ADD COLUMN IF NOT EXISTS sum_real_scores FLOAT DEFAULT 0.0;

-- Atualização dos registros existentes para compatibilidade
UPDATE hourly_ema_matrix 
SET real_sample_count = sample_count,
    sum_real_scores = (ema_score * sample_count)
WHERE real_sample_count = 0;
