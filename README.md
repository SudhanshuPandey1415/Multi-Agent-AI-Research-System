# ResearchAI — Multi-Agent Research System

![ResearchAI Project Screenshot](./researchai-project.png)

An AI-powered **multi-agent research workspace** that turns a research question into a structured research report. The system searches the web for reliable information, reads a relevant source, generates a report, evaluates it with an AI critic, and revises it when necessary.

## ✨ Features

- 🔎 **Web Research** — searches for recent and reliable information using Tavily.
- 📖 **Source Reading** — selects a relevant result and extracts useful webpage content with BeautifulSoup.
- ✍️ **AI Report Writer** — generates a structured research report with Introduction, Key Findings, Conclusion, and Sources.
- 🧠 **AI Critic** — evaluates the report for accuracy, relevance, completeness, clarity, structure, and explanation quality.
- 🔄 **Automatic Revision Loop** — revises reports that do not meet the required quality score.
- 📊 **Live Progress** — the frontend receives real backend progress through Server-Sent Events (SSE).
- 💯 **Quality Score** — reports receive a score out of 10.
- 🌐 **Modern Glassmorphism UI** — dark, responsive interface with animated progress and result sections.
- ⚡ **FastAPI Backend** — serves both the API and frontend.
- 🔐 **Environment-based API Keys** — credentials are loaded from `.env`.

## 🏗️ Architecture

```text
User enters research topic
          │
          ▼
      FastAPI API
          │
          ▼
   Research Pipeline
          │
    ┌─────┴─────┐
    ▼           ▼
Search Agent  Reader Agent
    The pipeline allows up to **2 revisions** and accepts a report when the critic score reaches **8/10 or higher**.
    │      Scrape relevant
    │        webpage
    └─────┬─────┘
          ▼
     Research Data
          │
          ▼
      Writer Chain
          │
          ▼
    Research Report
          │
          ▼
      AI Critic
          │
       Score < 8?
       /       \
    The project requirements specify Python 3.10+, LangChain, Gemini integration, Tavily, BeautifulSoup, Requests, python-dotenv, FastAPI, and Uvicorn.
      │          │
      ▼          ▼
   Revise      Complete
      │
      └──► Review again
```

The pipeline allows up to **2 revisions** and accepts a report when the critic score reaches **8/10 or higher**. fileciteturn1file7L13-L15

## 🧩 Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Application runtime |
| FastAPI | Backend API and web server |
| Uvicorn | ASGI server |
| LangChain | Agent and LLM orchestration |
| Google Gemini | Research writing, reasoning, and critique |
| Tavily | Web search |
| BeautifulSoup | Webpage content extraction |
| Requests | HTTP requests for source pages |
| python-dotenv | Environment variable management |
| HTML/CSS/JavaScript | Frontend |
| Server-Sent Events (SSE) | Live research progress |

The project requirements specify Python 3.10+, LangChain, Gemini integration, Tavily, BeautifulSoup, Requests, python-dotenv, FastAPI, and Uvicorn. fileciteturn1file8L1-L25

## 📁 Project Structure
├── config.py
    The agents use Gemini and the custom web-search/scraping tools.
├── pipeline.py
├── tools.py
├── requirements.txt
├── .env.example
├── .gitignore
│   └── style.css
    The search tool returns titles, URLs, and snippets, while the scraper removes unnecessary page elements and extracts visible text.
└── templates/
    └── index.html
```

### Main Components

**`agents.py`**

Defines the research agents and chains:

- Search Agent
- Reader Agent
- Writer Chain
    The pipeline exposes a progress callback so the backend can send actual pipeline stages to the frontend.
- Critic Chain

The agents use Gemini and the custom web-search/scraping tools. fileciteturn1file4L1-L12

**`tools.py`**
    Runs the FastAPI application, serves the frontend, and exposes the research endpoints. The streaming endpoint runs the research pipeline in a background thread and streams progress using SSE.
Provides:

- `web_search()` using Tavily
- `scrape_url()` using Requests + BeautifulSoup

    Contains the ResearchAI interface, including the research input, live workflow, report results, quality score, critic feedback, and "Research another topic" controls.

**`pipeline.py`**

Controls the complete research workflow:

    Provides the glassmorphism design, dark background, ambient effects, responsive layout, animated progress bar, workflow cards, and result styling.
2. Read the selected source
3. Combine research
4. Generate the initial report
5. Critique the report
6. Revise when required
7. Return the final report

The pipeline exposes a progress callback so the backend can send actual pipeline stages to the frontend. fileciteturn1file7L27-L41

**`main.py`**

Runs the FastAPI application, serves the frontend, and exposes the research endpoints. The streaming endpoint runs the research pipeline in a background thread and streams progress using SSE. 

**`templates/index.html`**

Contains the ResearchAI interface, including the research input, live workflow, report results, quality score, critic feedback, and "Research another topic" controls.

**`static/style.css`**

Provides the glassmorphism design, dark background, ambient effects, responsive layout, animated progress bar, workflow cards, and result styling. 

## 🔄 Research Workflow

### 1. Search

The system searches for reliable and recent information using Tavily.

Progress starts at **5%** and reaches **25%** after relevant sources are found. 

### 2. Read

The Reader Agent identifies the most relevant URL and scrapes the webpage for useful factual information.

Progress moves from **28% to 48%** during this stage.

### 3. Write

The gathered research is passed to the Writer Chain, which creates a structured report containing:

- Introduction
- Key Findings
- Conclusion
- Sources

The report-generation stage moves from **52% to 70%**. 

### 4. Review

The Critic evaluates:

1. Accuracy
2. Relevance
3. Completeness
4. Clarity
5. Structure
6. Quality of explanation

It returns a score from 1–10. 

### 5. Revise

If the score is below **8/10**, the Reviser uses the critic feedback to improve the report. The system can perform up to two revisions. 

## 🔐 Environment Setup

Create a `.env` file in the project root.

Required variables:

```env
TAVILY_API_KEY=your_tavily_api_key
GEMINI_API_KEY=your_gemini_api_key
```

The application validates both required variables during startup and instructs the user to copy `.env.example` to `.env` when credentials are missing. 

Optional browser origins can be configured with:

```env
ALLOWED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
```

Local origins are used by default when no custom value is supplied.

> **Security:** Never commit your real `.env` file or API keys to GitHub. The project `.gitignore` excludes `.env` files and secret/key files. 

## 📦 Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd ResearchAI
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

The supplied requirements file includes the project's LangChain, Gemini, Tavily, scraping, environment, FastAPI, and Uvicorn dependencies. 

### 4. Configure API keys

Copy:

```text
.env.example → .env
```

Then add your API keys.

## ▶️ Running the Application

Start the FastAPI server with:

```bash
uvicorn main:app --reload
```

Then open:

```text
http://127.0.0.1:8000
```

The FastAPI application serves the frontend at `/` and exposes a health endpoint at `/health`.

## 🔌 API Endpoints

### Streaming Research

```text
POST /research/stream
```

Request:

```json
{
  "topic": "Impact of generative AI on software engineering in 2026"
}
```

This endpoint streams progress events using SSE and finally returns the report, score, feedback, and revision count. 

### Normal Research API

```text
POST /research
```

This synchronous endpoint is available for API testing and clients that do not require streaming progress. 

### Health Check

```text
GET /health
```

Returns the service status.

## 📊 Live Progress

The frontend displays real backend progress rather than using a fake timer. The pipeline sends progress updates whenever an actual research stage changes, including:

```text
5%   Searching
25%  Search completed
28%  Reading source
48%  Source extracted
52%  Writing report
70%  Report generated
73%  Reviewing
82%  Revising
90%  Revision completed
100% Complete
```

These progress updates are sent through the `/research/stream` SSE endpoint and handled by the frontend's SSE reader. 

## 🖥️ Frontend

The interface provides:

- Research topic input with a 500-character limit
- Start Research button
- Live percentage indicator
- Animated progress bar
- Search → Read → Write → Review workflow
- Generated research report
- Quality score
- Revision count
- Critic feedback
- Copy Report button
- Research another topic button

The HTML defines these sections and controls, while JavaScript updates the progress and displays the completed report. 

## 🧠 Gemini Model

The project configures `ChatGoogleGenerativeAI` with:

```text
gemini-3.5-flash-lite
```

and uses it for the research agents, report generation, revision, and criticism. 

## ⚠️ Notes

- The application requires valid Gemini and Tavily API keys.
- Webpage scraping depends on the target website being accessible.
- The scraper limits extracted page content to protect the LLM context. 
- The current system is designed as a local/student research project.
- Do not expose API keys in source code or commit them to version control.

## 🚀 Future Improvements

Possible extensions include:

- Multiple-source research instead of selecting one primary webpage
- PDF/document research
- Citation verification
- Persistent research history
- User authentication
- Database-backed reports
- Export to PDF/DOCX
- More advanced source ranking
- Parallel research agents
- Deployment to a cloud platform

## 👨‍💻 Project

**ResearchAI — Multi-Agent Research System**

Built with:

**LangChain • Gemini • Tavily • BeautifulSoup • FastAPI • JavaScript**

