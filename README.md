# Agente Fitness

Agente de IA especializado no nicho de **treino e vida fit**, acessível por
um chat web simples. Ele responde dúvidas sobre exercícios, musculação,
corrida e nutrição esportiva, usando busca em tempo real na internet
(grounding com Google Search via API do Gemini) para trazer respostas
atualizadas e citar as fontes usadas.

> ⚠️ As respostas do agente são informativas e não substituem
> acompanhamento de um profissional de saúde (médico, fisioterapeuta,
> nutricionista ou educador físico), especialmente em casos de dor, lesão
> ou condição de saúde específica.

## Como funciona

- **Backend**: FastAPI (Python), com um endpoint `/api/chat` que mantém o
  histórico da conversa por sessão e chama o modelo Gemini com um
  *system prompt* fixado no nicho fitness.
- **Modelo de IA**: [API do Gemini](https://ai.google.dev/) (Google), com a
  ferramenta de grounding via Google Search habilitada, para respostas
  atualizadas e com fontes.
- **Frontend**: página HTML/CSS/JS simples, sem frameworks, servida pelo
  próprio backend.

## Como rodar

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Copie `.env.example` para `.env` e coloque sua chave da API do Gemini
   (disponível gratuitamente em https://aistudio.google.com/apikey):
   ```bash
   cp .env.example .env
   ```
3. Rode o servidor:
   ```bash
   uvicorn server:app --reload
   ```
4. Abra `http://localhost:8000` no navegador e converse com o agente.

## Estrutura

```
server.py         # app FastAPI: rotas e servidor de arquivos estáticos
agent.py          # lógica do agente: system prompt, chamada ao Gemini, grounding
static/           # frontend do chat (HTML/CSS/JS)
requirements.txt  # dependências Python
.env.example      # variáveis de ambiente necessárias
```
