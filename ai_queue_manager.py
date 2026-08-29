"""
ai_queue_manager.py
-------------------
Gerenciador de Fila e Resiliência da Gemini Free API.
Implementa Exponential Backoff para interceptar erros HTTP 429 (Too Many Requests)
e realiza Fallback Transparente para o motor local sem interromper a experiência do usuário.
"""

import os
import time
import functools
import json
from mockup_generator import (
    generate_class_a_mockups,
    get_fallback_mockups,
    SYSTEM_INSTRUCTION_CLASSE_A,
    HAS_GENAI_LIB
)

if HAS_GENAI_LIB:
    from google import genai
    from google.genai import types

def exponential_backoff_retry(max_retries=4, initial_delay=2, backoff_factor=2):
    """
    Decorator que implementa Exponential Backoff para chamadas de IA.
    Intervalos típicos de espera: 2s -> 4s -> 8s -> 16s.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None

            for attempt in range(1, max_retries + 1):
                try:
                    print(f"[AI Queue Resiliência] Executando chamada Gemini (Tentativa {attempt}/{max_retries})...")
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    err_msg = str(e).lower()
                    is_rate_limit = any(term in err_msg for term in ["429", "rate limit", "resource_exhausted", "too many requests", "quota"])

                    if is_rate_limit and attempt < max_retries:
                        print(f"[AI Queue Rate Limit HTTP 429] Tentativa {attempt} falhou por limite de requisições. "
                              f"Aguardando {delay}s antes de tentar novamente (Exponential Backoff)...")
                        time.sleep(delay)
                        delay *= backoff_factor
                    else:
                        print(f"[AI Queue Error] Tentativa {attempt} interrompida: {e}")
                        if not is_rate_limit:
                            break

            print(f"[AI Queue Resiliência] Esgotadas as {max_retries} tentativas de Exponential Backoff ou cota diária excedida.")
            raise last_exception or RuntimeError("Gemini API Rate Limit Exceeded")
        return wrapper
    return decorator


@exponential_backoff_retry(max_retries=4, initial_delay=2, backoff_factor=2)
def _call_gemini_api_direct(api_key, user_prompt):
    """
    Chamada direta ao Gemini 2.5 Flash envelopada com o decorator de Exponential Backoff.
    """
    if not HAS_GENAI_LIB:
        raise RuntimeError("Biblioteca google-genai não instalada.")
        
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION_CLASSE_A,
            temperature=0.7,
            response_mime_type="application/json"
        )
    )
    parsed = json.loads(response.text)
    if isinstance(parsed, list) and len(parsed) >= 1:
        return parsed
    raise ValueError("Resposta da IA em formato inválido.")


def generate_class_a_mockups_resilient(quiz_data, media_filename="imagem_upload.jpg"):
    """
    Função resiliente de geração de mockups.
    Tenta chamar o Gemini API com Exponential Backoff (429 Retry).
    Se falhar ou exceder cota, aciona Fallback Transparente sem parar o pipeline.
    """
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    nicho = quiz_data.get("nicho", "Imóveis de Luxo & Design")
    estilo_preferido = quiz_data.get("estilo", "Quiet Luxury")
    ancoragem = quiz_data.get("ancoragem", "Exclusividade e Herança")
    regiao = quiz_data.get("regiao", "São Paulo - Jardins / Faria Lima")

    user_prompt = f"""
    Mídia Recebida: {media_filename}
    Respostas do Quiz Visual Classe A:
    1. Nicho do Negócio: {nicho}
    2. Estilo Visual Escolhido no Filtro: {estilo_preferido}
    3. Ancoragem de Valor Desejada: {ancoragem}
    4. Região / Bairro Alvo: {regiao}

    Gere 3 conceitos de mockups visuais editoriais distintos que apliquem essas diretrizes. Retorne APENAS o array JSON.
    """

    if api_key:
        try:
            mockups = _call_gemini_api_direct(api_key, user_prompt)
            print("[AI Queue] Sucesso: Mockups gerados via Gemini API com Exponential Backoff.")
            return mockups, "GEMINI_API"
        except Exception as e:
            print(f"[AI Queue Fallback Transparente] Redirecionando para motor local devido a: {e}")

    # Fallback Transparente Garantido
    fallback_mockups = get_fallback_mockups(nicho, estilo_preferido, ancoragem, regiao)
    return fallback_mockups, "LOCAL_ENGINE_FALLBACK"


if __name__ == "__main__":
    quiz = {"nicho": "Alta Gastronomia", "estilo": "Quiet Luxury", "ancoragem": "Exclusividade", "regiao": "SP"}
    results, engine_used = generate_class_a_mockups_resilient(quiz)
    print(f"Motor Utilizado: {engine_used} | Total Mockups: {len(results)}")
