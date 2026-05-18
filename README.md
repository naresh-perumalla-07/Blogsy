# BlogAgentic Studio

BlogAgentic Studio is a AI blog generator built with Streamlit, LangGraph, Groq. It keeps the project simple to run while still showing strong full-project thinking: structured generation flow, polished UI, and persistent history.

## Architecture

- `app.py`: Main Streamlit app and UI
- `src/services/blog_service.py`: Blog generation workflow and persistence hooks
- `src/graphs/graph_builder.py`: LangGraph orchestration


## Features

- AI blog generation using Groq + LangGraph
- Tone and length controls
- Optional translation flow
- MongoDB-backed generation history
- Streamlit UI designed for portfolio presentation
- Markdown, PDF, and Word export

## Local Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Add environment variables in `.env`:

```env
GROQ_API_KEY=your_groq_key
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=Blog Post Generator
LANGSMITH_TRACING=true
```

## Run Locally

```bash
uv streamlit run app.py
```

Open the Streamlit URL shown in the terminal, usually `http://localhost:8501`.

## LangSmith Debugging

LangSmith tracing is wired into the LLM setup. If `LANGSMITH_API_KEY` or `LANGCHAIN_API_KEY` is present, the app enables tracing automatically.

Useful local commands:

```bash
streamlit run app.py
langgraph dev
```

`langgraph dev` is useful if you want to inspect the graph flow separately while debugging prompts and execution traces.

## Deploy

### Recommended portfolio deployment

- Deploy the app directly to Streamlit Community Cloud
- Use [`app.py`](</D:/Agentic Ai/AA Proj/Blog-v1/app.py>) as the app entrypoint
- Copy secrets from [`.streamlit/secrets.toml.example`](</D:/Agentic Ai/AA Proj/Blog-v1/.streamlit/secrets.toml.example>) into Streamlit Cloud secrets

### Resume value

This version is strong for a resume because it shows:

- LLM workflow orchestration with LangGraph
- Prompt-driven content generation with Groq
- UI engineering in Streamlit
- Product thinking and deployment readiness

## Portfolio Pitch

Use this project summary in your portfolio or resume:

`Built an AI blog generation studio using Streamlit, LangGraph, Groq, and Langsmith. Designed a polished editorial UI, orchestrated multi-step LLM content generation, and added persistent history for reusable writing workflows.`
