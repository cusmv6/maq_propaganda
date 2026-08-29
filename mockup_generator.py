"""
mockup_generator.py
-------------------
Gerador de Ideias de Mockups com estética focada no Público Classe A / Alta Renda.
Utiliza a API do Google Gemini Free Tier com Fallback Local Inteligente.
"""

import os
import json
import re

try:
    from google import genai
    from google.genai import types
    HAS_GENAI_LIB = True
except ImportError:
    HAS_GENAI_LIB = False

# Prompt de Sistema rígido com as diretrizes estéticas Classe A / High-Net-Worth
SYSTEM_INSTRUCTION_CLASSE_A = """
Você é o Diretor de Criação executivo de uma agência de luxo global especializada em marcas de altíssimo valor (Quiet Luxury, High Net Worth Individual, Haute Couture).
Sua missão é transformar a oferta do cliente e o quiz visual em 3 conceitos de MOCKUP VISUAL EDITORIAL com estética rigorosa de ALTA RENDA (Classe A).

Regras de Estética de Luxo Obrigatórias:
1. Estilos Visuais Permitidos:
   - Quiet Luxury: Minimalismo absoluto, amplo uso de espaço em branco, tipografia serifada fina, acabamento fosco.
   - Monocromático Texturizado: Paletas ultra restritas, efeitos de relevo em papel de alta gramatura, iluminação dramática sutil.
   - Neo-Clássico com Metais: Simetria europeia, detalhes em ouro envelhecido, champanhe ou prata escovada.
2. Cores e Tipografia:
   - Cores: Off-white (#F9F8F6), Champanhe (#D4AF37), Verde-Oliva Escuro (#2C3E35), Azul-Marinho Profundo (#1A2332), Marrom Terroso (#3D2E28), Ouro Rosé (#C59B76).
   - Tipografia: Serifadas finas de Alta Costura com alto kerning (espaçamento de letras expandido, ex: Cormorant Garamond, Bodoni, Cinzel Fine).
3. Ancoragem de Valor:
   - Fotografia em estilo editorial (Vogue, Architectural Digest, Robb Report).
   - Iconografia abstrata e minimalista. Nunca use elementos chamativos, botões gigantes ou cores neon.

Você DEVE responder exclusivamente em formato JSON VÁLIDO com a seguinte estrutura de 3 mockups:
[
  {
    "id": "mockup-1",
    "style_name": "Nome do Estilo (ex: Quiet Luxury Minimal)",
    "headline": "Título Editorial Curto e Elegante",
    "visual_concept": "Descrição detalhada do cenário visual, iluminação, textura e composição do mockup",
    "color_palette": ["#Hex1", "#Hex2", "#Hex3"],
    "typography": "Nome da fonte recomendada (ex: Cormorant Garamond Serif + Inter Sans)",
    "caption_ig": "Legenda completa do Instagram em tom sofisticado, sem apelos comerciais apelativos, focada em exclusividade e status.",
    "value_anchor": "Frase curta de ancoragem de valor",
    "layout": {
      "aspect_ratio": "4:5",
      "bg_style": "radial-gradient ou solid hex",
      "accent_color": "#D4AF37"
    }
  }, ... 2 outros mockups
]
"""

def generate_class_a_mockups(quiz_data, media_filename="imagem_upload.jpg"):
    """
    Processa as respostas do quiz e chama o Gemini API ou gera resposta calibrada.
    """
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    
    nicho = quiz_data.get("nicho", "Imóveis de Luxo & Design")
    estilo_preferido = quiz_data.get("estilo", "Quiet Luxury")
    ancoragem = quiz_data.get("ancoragem", "Exclusividade e Herança")
    regiao = quiz_data.get("regiao", "São Paulo - Jardins / Faria Lima")

    # Busca de Exemplos Few-Shot do Gold Dataset para injeção de contexto na IA
    from data_compressor import fetch_gold_examples
    top_ex, bottom_ex = fetch_gold_examples(nicho, estilo_preferido)
    
    few_shot_context = ""
    if top_ex:
        few_shot_context += f"\n--- EXEMPLO DE REFERÊNCIA DE ALTO ENGAJAMENTO (TOP 5%) ---\n{json.dumps(top_ex.get('payload_gemini', {}), ensure_ascii=False)}\n"
    if bottom_ex:
        few_shot_context += f"\n--- EXEMPLO A EVITAR / BAIXO ENGAJAMENTO (BOTTOM 5%) ---\n{json.dumps(bottom_ex.get('payload_gemini', {}), ensure_ascii=False)}\n"

    user_prompt = f"""
    Mídia Recebida: {media_filename}
    Respostas do Quiz Visual Classe A:
    1. Nicho do Negócio: {nicho}
    2. Estilo Visual Escolhido no Filtro: {estilo_preferido}
    3. Ancoragem de Valor Desejada: {ancoragem}
    4. Região / Bairro Alvo: {regiao}

    {few_shot_context}

    Gere 3 conceitos de mockups visuais editoriais distintos que apliquem as diretrizes Classe A e sigam a qualidade do exemplo TOP, evitando os padrões do exemplo BOTTOM. Retorne APENAS o array JSON.
    """

    if api_key and HAS_GENAI_LIB:
        try:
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
        except Exception as e:
            print(f"[Gemini API Warning] Falha na chamada da API ({e}). Usando gerador local otimizado.")

    # Fallback Local Determinístico Otimizado (Garante funcionamento 100% gratuito sem chave API se necessário)
    return get_fallback_mockups(nicho, estilo_preferido, ancoragem, regiao)


def get_fallback_mockups(nicho, estilo, ancoragem, regiao):
    return [
        {
            "id": "mockup-1",
            "style_name": f"{estilo} — Curadoria Minimalista",
            "headline": f"O Ápice da Exclusividade em {regiao.split('-')[0].strip()}",
            "visual_concept": "Cenário editorial com luz solar indireta filtrada por cortinas de linho off-white. O produto é repousado sobre mármore calacatta com sombras suaves e alto espaço negativo.",
            "color_palette": ["#F9F8F6", "#D4AF37", "#1A1E24"],
            "typography": "Cormorant Garamond (Serif Fina) & Inter (Sans)",
            "caption_ig": f"A verdadeira sofisticação não exige alarde. Ela se manifesta nos detalhes impecáveis e na escolha consciente de viver o extraordinário.\n\nDescubra uma perspectiva refinada para {nicho}.\n\n#QuietLuxury #{regiao.replace(' ', '')} #HighNetWorth #EditorialDesign",
            "value_anchor": f"Ancoragem: {ancoragem} — Atemporalidade & Distinção",
            "layout": {
                "aspect_ratio": "4:5",
                "bg_gradient": "linear-gradient(135deg, #1A1E24 0%, #2A2E36 100%)",
                "accent_color": "#D4AF37",
                "border_color": "rgba(212, 175, 55, 0.3)"
            }
        },
        {
            "id": "mockup-2",
            "style_name": "Monocromático Texturizado — Relevo & Luz",
            "headline": "Texturas Nobres & Geometria Pura",
            "visual_concept": "Composição monocromática em tons de verde-oliva escuro e carvão. Relevos táticos de papel de alta gramatura com iluminação lateral dramática no estilo galeria de arte privada.",
            "color_palette": ["#2C3E35", "#3D2E28", "#E6E4DF"],
            "typography": "Bodoni Moda & Montserrat (Light Kerning)",
            "caption_ig": f"Quando a arquitetura das formas encontra a perfeição da matéria. Uma experiência singular desenhada sob medida para quem reconhece a essência da excelência.\n\n#MonochromaticLuxury #DesignEditorial #{nicho.split()[0]}",
            "value_anchor": "Ancoragem: Valor Intínseco & Estética Arquitetônica",
            "layout": {
                "aspect_ratio": "4:5",
                "bg_gradient": "linear-gradient(135deg, #2C3E35 0%, #15221C 100%)",
                "accent_color": "#E6E4DF",
                "border_color": "rgba(230, 228, 223, 0.25)"
            }
        },
        {
            "id": "mockup-3",
            "style_name": "Neo-Clássico com Metais — Ouro Envelhecido",
            "headline": "Patrimônio, Tradição & Visão Futurista",
            "visual_concept": "Enquadramento simétrico europeu com molduras finas em ouro envelhecido e reflexos de prata escovada sobre fundo azul-marinho profundo. Atmosfera de private club aristocrático.",
            "color_palette": ["#1A2332", "#C59B76", "#F9F8F6"],
            "typography": "Cinzel Fine Display & Cormorant Garamond",
            "caption_ig": f"Legado não se improvisa; se constrói com precisão e maestria. Apresentamos um novo marco em {nicho} reservado para seletos apreciadores.\n\n#HauteLuxury #{ancoragem.replace(' ', '')} #PrivateClub",
            "value_anchor": "Ancoragem: Tradição Aristocrática & Prestígio",
            "layout": {
                "aspect_ratio": "4:5",
                "bg_gradient": "linear-gradient(135deg, #1A2332 0%, #0D131C 100%)",
                "accent_color": "#C59B76",
                "border_color": "rgba(197, 155, 118, 0.4)"
            }
        }
    ]

if __name__ == "__main__":
    test_quiz = {"nicho": "Imóveis de Luxo", "estilo": "Quiet Luxury", "ancoragem": "Exclusividade", "regiao": "SP - Jardins / Faria Lima"}
    print(json.dumps(generate_class_a_mockups(test_quiz), indent=2, ensure_ascii=False))
