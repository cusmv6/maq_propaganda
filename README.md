# 🏛️ Máquina de Propaganda (Classe A)

**Agente de IA autônomo e _serverless_ de direção de arte, agendamento preditivo e publicação** para marcas de alto padrão (_Quiet Luxury_ & Neo-Clássico) no Instagram.

O sistema fecha um ciclo completo sem intervenção humana: **gera** a peça de arte com IA generativa, **decide** o melhor horário com um motor preditivo próprio, **publica** via Meta Graph API e **aprende** com o engajamento real — recalibrando as próprias decisões a cada rodada.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-art%20direction-8E75B2?logo=googlegemini&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL%20%2B%20Storage-3ECF8E?logo=supabase&logoColor=white)
![Meta Graph API](https://img.shields.io/badge/Meta%20Graph%20API-Instagram-0866FF?logo=meta&logoColor=white)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-orange)

> ⚠️ **Projeto real, em desenvolvimento.** Este repositório documenta a arquitetura e as automações do sistema. Credenciais, tokens e dados sensíveis não são versionados.

---

## ✨ O que ele faz

Manter presença de alto padrão em redes sociais exige constância, senso estético e timing — algo caro e difícil de escalar. Este agente automatiza o ciclo inteiro, **a custo de infraestrutura próximo de zero** (apenas _free tiers_ e _auto-purge_ de storage):

- 🎨 **Direção de arte com IA** — gera conceitos de peças de luxo via LLM (Gemini), com composição gráfica editorial (1080×1350) em molduras e paletas premium;
- 🕐 **Agendamento preditivo** — decide o melhor horário e estilo cruzando perfil de consumo de alta renda, matriz de tráfego por região e aprendizado histórico;
- 📲 **Publicação autônoma** — envia direto ao Instagram (Meta Graph API), com _staging_ temporário de mídia e limpeza automática;
- 📈 **Aprendizado contínuo** — lê o engajamento real 24h após o post e recalibra as próprias decisões.

---

## 🧠 Arquitetura — um agente de ciclo fechado

O núcleo do sistema é um **loop autônomo** de quatro estágios — percepção, decisão, ação e aprendizado — que se retroalimenta:

```mermaid
flowchart LR
    U[Foto do produto] --> G[mockup_generator + ai_queue_manager<br/>Direcao de arte via Gemini<br/>backoff 429 + fallback local]
    G --> C[editorial_compositor<br/>Composicao grafica 1080x1350]
    P[predictive_engine<br/>Melhor horario e estilo] --> Q[queue_manager<br/>Fila serverless PostgreSQL]
    C --> Q
    Q --> S[storage_manager<br/>Staging Supabase + auto-purge]
    S --> M[meta_publisher<br/>Publicacao no Instagram]
    M --> F[feedback_engine<br/>Meta Insights + score ponderado]
    F -->|recalibra matriz EMA 4D| P
```

**Destaques de engenharia:**
- 🔁 **Aprendizado por reforço leve** — o `feedback_engine` calcula um _score_ de engajamento ponderado (salvamentos e compartilhamentos valem mais que curtidas) e recalibra uma **matriz EMA quadridimensional** `[Nicho × Dia × Bloco Horário × Estilo]`;
- 📊 **Estatística aplicada** — suavização Bayesiana + média móvel exponencial (EMA); extração de _gold dataset_ (P95/P05) para _few-shot_;
- 🛡️ **Resiliência** — _exponential backoff_ para o limite HTTP 429 do Gemini, _fallback_ local transparente, validação de token antes de uploads pesados e **isolamento de falhas por item** na fila;
- 💰 **Custo de infraestrutura ≈ zero** — _free tiers_, _staging_ com _auto-purge_ (0 MB ao final) e _cron_ externo (cron-job.org) imune ao _sleep mode_ de Render/Vercel;
- 🔒 **Concorrência segura** — função RPC em PostgreSQL para "reivindicar" um post de forma atômica, evitando publicação duplicada.

---

## 🧩 Principais módulos

| Módulo | Papel |
|---|---|
| **`pipeline_runner.py`** | Orquestra o pipeline assíncrono de ponta a ponta. |
| **`mockup_generator.py`** | Gera a direção de arte via Gemini (Free Tier) com _fallback_ local inteligente. |
| **`ai_queue_manager.py`** | Camada de resiliência: _exponential backoff_ para HTTP 429 e _fallback_ transparente. |
| **`editorial_compositor.py`** | Composição gráfica editorial (1080×1350) — paletas, molduras metálicas, iluminação. |
| **`predictive_engine.py`** | Motor preditivo de agendamento: perfil de alta renda × tráfego regional × aprendizado. |
| **`feedback_engine.py`** | Lê a Meta Insights API, calcula o _score_ Classe A e recalibra a matriz de horários (EMA). |
| **`data_compressor.py`** | Recalibra a matriz EMA 4D, extrai P95/P05 (_gold dataset_) e faz governança de storage. |
| **`meta_publisher.py`** / **`meta_validator.py`** | Publicação no Instagram (Meta Graph API) e validação prévia do token. |
| **`storage_manager.py`** | _Staging_ de mídia no Supabase Storage + _auto-purge_ (consumo final 0 MB). |
| **`queue_manager.py`** | Fila _serverless_ persistida em PostgreSQL (sem arquivos locais). |
| **`routes_cron.py`** / **`server.py`** | Endpoints de _cron_ seguros (Bearer token) e API REST do sistema. |

---

## 🛠️ Stack técnica

- **Python 3** — pipeline, motor preditivo e API REST (`http.server` da stdlib);
- **Google Gemini** — direção de arte / geração de conceitos;
- **Supabase** — PostgreSQL (fila e analytics) + Storage (_staging_ de mídia);
- **Meta Graph API** — publicação no Instagram Business;
- **Pillow (PIL)** — composição gráfica editorial;
- **PL/pgSQL** — funções RPC (ex.: _claim_ atômico de post);
- **HTML / CSS / JS** — painel de controle (`public/`);
- **Deploy _serverless_** — Render / Vercel + cron-job.org.

---

## 📁 Estrutura do repositório

```
.
├── pipeline_runner.py        # Orquestrador do pipeline ponta a ponta
├── predictive_engine.py      # Motor preditivo de agendamento
├── feedback_engine.py        # Loop de aprendizado (Meta Insights + EMA)
├── data_compressor.py        # Recalibração da matriz EMA 4D + gold dataset
├── mockup_generator.py       # Direção de arte via Gemini
├── ai_queue_manager.py       # Resiliência (backoff 429 + fallback)
├── editorial_compositor.py   # Composição gráfica editorial
├── meta_publisher.py         # Publicação (Meta Graph API)
├── meta_validator.py         # Validação de token da Meta
├── storage_manager.py        # Staging de mídia + auto-purge
├── queue_manager.py          # Fila serverless (PostgreSQL)
├── routes_cron.py            # Endpoints de cron seguros
├── server.py                 # API REST
├── schema_*.sql              # Schemas e RPCs do PostgreSQL
└── public/                   # Painel de controle (HTML/CSS/JS)
```

---

## 🗺️ Status

Em desenvolvimento ativo. O ciclo central (geração → agendamento → publicação → aprendizado) está implementado, com foco atual em robustez, consistência estética e refino do motor preditivo.

---

## 👤 Autor

**Marcus Vinícius dos Santos**
[LinkedIn](https://linkedin.com/in/marcusv-santos-tech/) · [GitHub](https://github.com/cusmv6)
