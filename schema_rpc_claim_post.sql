-- ============================================================================
-- schema_rpc_claim_post.sql
-- Stored Procedure PostgreSQL para Trava Atômica de Concorrência (Race Condition)
-- Utiliza FOR UPDATE SKIP LOCKED para garantir captura atômica exclusiva por Worker
-- ============================================================================

CREATE OR REPLACE FUNCTION claim_next_pending_post()
RETURNS SETOF scheduled_queue
LANGUAGE plpgsql
AS $$
DECLARE
    target_record scheduled_queue%ROWTYPE;
BEGIN
    -- 1. Busca o próximo post pendente com horário de agendamento vencido
    -- Aplicando trava exclusiva de linha sem bloquear a tabela inteira (SKIP LOCKED)
    SELECT *
    INTO target_record
    FROM scheduled_queue
    WHERE status = 'pending'
      AND scheduled_at <= NOW()
    ORDER BY scheduled_at ASC
    LIMIT 1
    FOR UPDATE SKIP LOCKED;

    -- 2. Se encontrou um registro livre, altera o status atomicamente para 'processing'
    IF FOUND THEN
        UPDATE scheduled_queue
        SET status = 'processing'
        WHERE id = target_record.id;

        target_record.status := 'processing';
        RETURN NEXT target_record;
    END IF;

    RETURN;
END;
$$;
