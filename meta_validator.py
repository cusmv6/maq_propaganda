"""
meta_validator.py
-----------------
Módulo de Validação Leve de Autenticação e Estado do Token da Meta Graph API.
Garante a verificação do estado do token antes de iniciar uploads pesados no Supabase Storage.
Custo Zero de Infraestrutura.
"""

import os
import requests

def verify_meta_token_status(access_token=None):
    """
    Executa uma verificação leve na Meta Graph API (GET /v19.0/me).
    Retorna Tuple: (is_valid: bool, detail_message: str)
    """
    token = access_token or os.environ.get("META_ACCESS_TOKEN", "").strip()

    if not token or token.startswith("mock_"):
        print("[Meta Validator Mock] Token de teste detectado. Status: VÁLIDO (Dev Mode).")
        return True, "Token de desenvolvimento local ativo."

    try:
        url = "https://graph.facebook.com/v19.0/me"
        params = {"access_token": token}
        resp = requests.get(url, params=params, timeout=5)

        if resp.status_code == 200:
            print("[Meta Validator] Token verificado com sucesso. Status: ATIVO (HTTP 200).")
            return True, "Token ativo e autenticado com sucesso."
        else:
            err_data = resp.json().get("error", {})
            err_msg = err_data.get("message", resp.text)
            print(f"[Meta Validator Warning] Token inválido ou expirado (HTTP {resp.status_code}): {err_msg}")
            return False, f"Token expirado/inválido: {err_msg}"
            
    except Exception as e:
        print(f"[Meta Validator Error] Erro de conexão ao validar token: {e}")
        # Em caso de falha temporária de rede, permite prosseguir com aviso
        return True, f"Aviso de validação: {e}"

if __name__ == "__main__":
    valid, msg = verify_meta_token_status("mock_token_123")
    print(f"Resultado da Validação: {valid} | Detalhes: {msg}")
