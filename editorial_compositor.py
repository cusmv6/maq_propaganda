"""
editorial_compositor.py
-----------------------
Motor de Diagramação e Composição Gráfica Editorial (1080x1350 px - Proporção 4:5).
Aplica layouts de alta costura, molduras metálicas, margens amplas e filtros de iluminação
sobre a foto autêntica do produto do cliente sem depender de APIs pagas de IA 3D.
Custo Zero de Infraestrutura.
"""

import os
import io
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1350

# Paletas de Cores de Luxo Classe A
COLOR_PALETTES = {
    "quiet_luxury": {
        "bg": (249, 248, 246),       # Off-White #F9F8F6
        "text_primary": (26, 30, 36),  # Grafite Prussiano #1A1E24
        "accent": (212, 175, 55),     # Champanhe Gold #D4AF37
        "border": (212, 175, 55, 100) # Ouro Translúcido
    },
    "monocromatico": {
        "bg": (18, 21, 25),          # Carvão Profundo #121519
        "text_primary": (230, 228, 223),# Branco Marfim #E6E4DF
        "accent": (44, 62, 53),        # Verde Oliva Escuro #2C3E35
        "border": (255, 255, 255, 40)
    },
    "neo_classico": {
        "bg": (26, 35, 50),          # Azul Marinho Nobre #1A2332
        "text_primary": (249, 248, 246),
        "accent": (197, 155, 118),    # Ouro Rosé Envelhecido #C59B76
        "border": (212, 175, 55, 200) # Moldura Dupla Ouro
    }
}

class EditorialCompositor:
    def __init__(self, width=CANVAS_WIDTH, height=CANVAS_HEIGHT):
        self.width = width
        self.height = height

    def compose_editorial_piece(self, user_image_input, mockup_data):
        """
        Recebe a foto do usuário e a direção de arte do Gemini/Quiz.
        Retorna os bytes PNG da peça diagramada no formato 1080x1350 (4:5).
        """
        style_name = str(mockup_data.get("style_name", "Quiet Luxury")).lower()
        headline = mockup_data.get("headline", "O Ápice da Exclusividade")
        value_anchor = mockup_data.get("value_anchor", "Curadoria Editorial & Herança")

        # 1. Carrega e prepara a imagem original do produto do usuário
        product_img = self._load_user_image(user_image_input)

        # 2. Seleciona o pipeline estético
        if "mono" in style_name:
            canvas = self._render_monochromatic_style(product_img, headline, value_anchor)
        elif "neo" in style_name or "metal" in style_name:
            canvas = self._render_neoclassic_style(product_img, headline, value_anchor)
        else:
            canvas = self._render_quiet_luxury_style(product_img, headline, value_anchor)

        # 3. Exporta em alta definição (Bytes PNG)
        output_buffer = io.BytesIO()
        canvas.save(output_buffer, format="PNG", quality=95)
        print(f"[Editorial Compositor] Peça 1080x1350 (4:5) gerada com sucesso no estilo: {style_name}")
        return output_buffer.getvalue()

    def _load_user_image(self, user_image_input):
        try:
            if isinstance(user_image_input, str) and os.path.exists(user_image_input):
                img = Image.open(user_image_input).convert("RGB")
            elif isinstance(user_image_input, bytes) and len(user_image_input) > 100:
                img = Image.open(io.BytesIO(user_image_input)).convert("RGB")
            else:
                # Imagem padrão de alta definição caso não haja mídia
                img = Image.new("RGB", (800, 800), color=(30, 35, 42))
                draw = ImageDraw.Draw(img)
                draw.rectangle([100, 100, 700, 700], outline=(212, 175, 55), width=3)
                draw.text((250, 380), "HAUTE PRODUCT", fill=(249, 248, 246))
            return img
        except Exception:
            return Image.new("RGB", (800, 800), color=(30, 35, 42))

    def _render_quiet_luxury_style(self, product_img, headline, value_anchor):
        palette = COLOR_PALETTES["quiet_luxury"]
        canvas = Image.new("RGB", (self.width, self.height), palette["bg"])
        draw = ImageDraw.Draw(canvas)

        # Margens Off-White Amplas
        margin_x = 90
        margin_top = 160
        img_target_w = self.width - (margin_x * 2)
        img_target_h = 780

        # Redimensiona a foto mantendo proporção
        resized_img = ImageOps.fit(product_img, (img_target_w, img_target_h), Image.Resampling.LANCZOS)
        
        # Filtro de Iluminação Fosco Suave
        enhancer = ImageEnhance.Contrast(resized_img)
        resized_img = enhancer.enhance(0.95)

        # Cola no Canvas
        canvas.paste(resized_img, (margin_x, margin_top))

        # Moldura sutil
        draw.rectangle(
            [margin_x - 1, margin_top - 1, margin_x + img_target_w + 1, margin_top + img_target_h + 1],
            outline=palette["accent"],
            width=1
        )

        # Cabeçalho Editorial & Tagline (Tipografia de Alta Costura)
        draw.text((margin_x, 80), "HAUTE AUTOMATION • EDITORIAL", fill=palette["accent"])
        draw.text((margin_x, 1000), headline[:38], fill=palette["text_primary"])
        draw.text((margin_x, 1060), value_anchor[:50], fill=(130, 135, 142))
        
        # Linha Divisória Fina Ouro
        draw.line([margin_x, 1140, margin_x + 120, 1140], fill=palette["accent"], width=2)
        draw.text((margin_x, 1170), "COUTURE EDITION — PRIVÉ", fill=palette["accent"])

        return canvas

    def _render_monochromatic_style(self, product_img, headline, value_anchor):
        palette = COLOR_PALETTES["monocromatico"]
        canvas = Image.new("RGB", (self.width, self.height), palette["bg"])
        draw = ImageDraw.Draw(canvas)

        # Converte a imagem do usuário para Monocromático Contrastado
        gray_img = ImageOps.grayscale(product_img)
        contrast = ImageEnhance.Contrast(gray_img)
        gray_img = contrast.enhance(1.25)
        mono_img = ImageOps.colorize(gray_img, black="#0D1013", white="#E6E4DF")

        img_w, img_h = 920, 820
        pos_x = (self.width - img_w) // 2
        pos_y = 140

        resized_img = ImageOps.fit(mono_img, (img_w, img_h), Image.Resampling.LANCZOS)
        canvas.paste(resized_img, (pos_x, pos_y))

        # Vinheta e Borda Fina Grafite
        draw.rectangle([pos_x, pos_y, pos_x + img_w, pos_y + img_h], outline=(255, 255, 255, 60), width=2)

        draw.text((pos_x, 70), "MONOCHROME LUXURY GALLERY", fill=(160, 165, 175))
        draw.text((pos_x, 1020), headline[:36], fill=palette["text_primary"])
        draw.text((pos_x, 1080), f"♦ {value_anchor[:45]}", fill=palette["accent"])
        draw.line([pos_x, 1160, pos_x + img_w, 1160], fill=(50, 55, 65), width=1)

        return canvas

    def _render_neoclassic_style(self, product_img, headline, value_anchor):
        palette = COLOR_PALETTES["neo_classico"]
        canvas = Image.new("RGB", (self.width, self.height), palette["bg"])
        draw = ImageDraw.Draw(canvas)

        # Moldura Dupla em Ouro Envelhecido
        offset = 40
        draw.rectangle([offset, offset, self.width - offset, self.height - offset], outline=palette["accent"], width=2)
        draw.rectangle([offset + 12, offset + 12, self.width - offset - 12, self.height - offset - 12], outline=palette["accent"], width=1)

        img_w, img_h = 840, 740
        pos_x = (self.width - img_w) // 2
        pos_y = 180

        resized_img = ImageOps.fit(product_img, (img_w, img_h), Image.Resampling.LANCZOS)
        canvas.paste(resized_img, (pos_x, pos_y))

        draw.rectangle([pos_x - 2, pos_y - 2, pos_x + img_w + 2, pos_y + img_h + 2], outline=palette["accent"], width=2)

        # Tipografia Neo-Clássica
        draw.text((pos_x, 110), "NEO-CLASSICAL HERITAGE", fill=palette["accent"])
        draw.text((pos_x, 980), headline[:34], fill=palette["text_primary"])
        draw.text((pos_x, 1040), value_anchor[:50], fill=palette["accent"])

        return canvas

if __name__ == "__main__":
    compositor = EditorialCompositor()
    sample_data = {
        "style_name": "Quiet Luxury",
        "headline": "Mansão Suspença em Jardins",
        "value_anchor": "Arquitetura Atemporal & Herança Privada"
    }
    png_bytes = compositor.compose_editorial_piece(None, sample_data)
    print(f"Bytes PNG gerados: {len(png_bytes)} bytes (1080x1350 px)")
