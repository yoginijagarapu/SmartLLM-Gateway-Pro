# SmartLLM Gateway Pro



**Intelligent Multi-Provider LLM Gateway**



SmartLLM Gateway Pro is an LLM gateway that connects multiple Large Language Model providers through a unified API. It provides intelligent request routing, provider health monitoring, reliability mechanisms, usage tracking, cost estimation, AI Agent tools, and automated response evaluation.



## Features



- **Multi-provider integration:** Connect Groq and OpenAI.

- **Intelligent routing:** Manual and automatic provider selection.

- **Load balancing:** Distribute requests across available providers.

- **Reliability:** Retry handling, circuit breakers, and provider fallback.

- **Response caching:** Reduce repeated API calls.

- **Provider monitoring:** Track provider health and circuit-breaker status.

- **Usage analytics:** Monitor requests, tokens, latency, and estimated API costs.

- **AI Agent:** Execute calculation, text analysis, and date/time tools.

- **LLM evaluations:** Run automated tests against a five-case evaluation dataset.

- **Interactive dashboard:** Monitor gateway performance and usage.

- **Chat Playground:** Test providers, routing modes, and model responses.



## Technology Stack



### Backend

- Python

- FastAPI

- Uvicorn

- Pydantic

- SQLite

- Pytest



### Frontend

- React 19

- TypeScript

- Vite

- Recharts

- Lucide React

- React Markdown

- Remark GFM



### LLM Providers

- Groq

- OpenAI



## Project Architecture



```text

SmartLLM-Gateway-Pro/

â”‚

â”œâ”€â”€ app/

â”‚   â”œâ”€â”€ agent/           # AI Agent functionality

â”‚   â”œâ”€â”€ api/             # Gateway and usage APIs

â”‚   â”œâ”€â”€ cache/           # Response caching

â”‚   â”œâ”€â”€ core/            # Core application components

â”‚   â”œâ”€â”€ dashboard/       # Dashboard APIs

â”‚   â”œâ”€â”€ evaluation/      # LLM evaluation functionality

â”‚   â”œâ”€â”€ evaluation\_data/# Evaluation data

â”‚   â”œâ”€â”€ monitoring/      # Usage and provider monitoring

â”‚   â”œâ”€â”€ providers/       # LLM provider integrations

â”‚   â”œâ”€â”€ reliability/     # Retry and circuit breaker

â”‚   â”œâ”€â”€ routing/         # Request routing and load balancing

â”‚   â”œâ”€â”€ tools/           # Agent tools

â”‚   â”œâ”€â”€ config.py        # Application configuration

â”‚   â”œâ”€â”€ main.py          # FastAPI entry point

â”‚   â””â”€â”€ schemas.py       # Data schemas

â”‚

â”œâ”€â”€ evaluation\_data/     # Evaluation datasets

â”œâ”€â”€ evaluation\_reports/  # Generated evaluation reports

â”œâ”€â”€ tests/               # Backend tests

â”œâ”€â”€ web/                 # React frontend

â”œâ”€â”€ .env.example         # Environment variable template

â”œâ”€â”€ .gitignore

â”œâ”€â”€ requirements.txt

â””â”€â”€ README.md

```



## Getting Started



### Prerequisites



- Python 3.12 or later

- Node.js and npm

- Git

- Groq API key

- OpenAI API key (optional)



### 1. Clone the repository



```bash

git clone https://github.com/yoginijagarapu/SmartLLM-Gateway-Pro.git

cd SmartLLM-Gateway-Pro

```



### 2. Set up the backend



Create and activate a Python virtual environment.



**Windows PowerShell:**



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```powershell

pip install -r requirements.txt

```



### 3. Configure environment variables



Create your local environment file:



```powershell

Copy-Item .env.example .env

```



Open `.env` and configure your provider credentials:



```env

APP\_NAME="SmartLLM Gateway Pro"

APP\_VERSION="1.0.0"

DEBUG=false



GROQ\_API\_KEY=your\_groq\_api\_key

GROQ\_MODEL="openai/gpt-oss-120b"



OPENAI\_API\_KEY=your\_openai\_api\_key

OPENAI\_MODEL="gpt-4o-mini"

```



Use your own API keys. OpenAI configuration is optional if you only want to use Groq.



**Important:** Never commit your `.env` file or expose API keys publicly.



### 4. Start the backend



From the project root:



```powershell

python -m uvicorn app.main:app --reload

```



Backend URL:



`http://127.0.0.1:8000`



Interactive API documentation:



`http://127.0.0.1:8000/docs`



Health check:



`http://127.0.0.1:8000/health`



Provider health:



`http://127.0.0.1:8000/health/providers`



### 5. Set up the frontend



Open a second terminal:



```powershell

cd web

npm install

```



Start the development server:



```powershell

npm run dev

```



Frontend URL:



`http://localhost:5173`



The Vite development proxy forwards `/api` requests to the local FastAPI backend.



Keep both backend and frontend servers running while using the application.



## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | `/` | Application information |

| GET | `/health` | Backend health check |

| GET | `/health/providers` | Provider health status |

| POST | `/v1/chat/completions` | Generate LLM responses |

| GET | `/v1/usage/history` | Retrieve usage history |

| GET | `/v1/usage/statistics` | Usage statistics |

| POST | `/v1/agent/run` | Execute AI Agent requests |

| POST | `/v1/evaluation/run` | Run evaluations |

| POST | `/v1/evaluation/report` | Generate evaluation reports |



Additional API endpoints are available through Swagger documentation at `/docs`.



## Testing



### Backend tests



From the project root:



```powershell

python -m pytest -q

```



### Frontend TypeScript check



From the `web` directory:



```powershell

npx tsc --noEmit

```



### Frontend production build



```powershell

npm run build

```



### Frontend lint



```powershell

npm run lint

```



## Evaluation Dataset



The project includes five automated evaluation cases covering:



1\. Mathematics

2\. Programming

3\. General knowledge

4\. Science

5\. Technology



Evaluation reports can be generated and reviewed through the Evaluations page.



## Usage Monitoring



The dashboard tracks:



- Total API requests

- Input and output tokens

- Estimated API costs

- Provider request distribution

- Successful and failed requests

- Average request latency

- Usage trends over time



Usage records are stored in SQLite.



## Security



- API keys are stored in environment variables.

- `.env` is excluded from Git.

- Virtual environments and local database files are excluded from Git.

- Provider credentials should never be committed to the repository.



## Project Status



The project has completed its core backend and frontend implementation, integration testing, automated evaluation, and local verification.



The application has been tested locally with Groq.



Live cloud deployment is planned for a later stage.



## Author



**Yogini Jagarapu**



GitHub: https://github.com/yoginijagarapu



## License



Add a license before distributing the project under specific open-source terms.
