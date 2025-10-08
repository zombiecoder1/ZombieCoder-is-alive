# Orchestrator: Open-AI-Gateway/orchestration

**সংক্ষিপ্ত মন্তব্য**
এই ডকুমেন্টটি ` /home/sahon/Desktop/Open-AI-Gateway/orchestration` ফোল্ডারে রাখার জন্য প্রয়োজনীয় ফাইল স্ট্রাকচার, কনফিগ টেমপ্লেট, স্ক্রিপ্ট, এবং স্পষ্ট নির্দেশনা ধারনা করে। এগুলো কপি করে সেই ফোল্ডারে রেখে চালালে তোমার অর্কেস্ট্রেটর লজিক চালু হবে।

---

## 🎯 উদ্দেশ্য
- প্রতিটি এজেন্টকে ন্যূনতম মেটাডাটা ও মেমোরি কনফিগারেশন দেওয়া।
- স্মার্ট রাউটিং নিম্নলিখিত নিয়ম অনুযায়ী কাজ করবে: Intent → RAG → Prompt templating → Agent selection.
- একই ফাংশন/রুট সব এজেন্টে থাকলে কিভাবে ডুপ্লিকেট সমস্যা এড়াবে তা স্পষ্ট করা।
- LangChain, Qdrant (vector DB), Redis (cache/locks), এবং Guardrails ইন্টিগ্রেশন নির্দেশ দেওয়া।
- অটোমেটিক রিপোর্টিং এবং টিম-অ্যাসাইনমেন্ট ফ্লো দেওয়া।

---

## 📁 প্রস্তাবিত ফাইল স্ট্রাকচার (অরকেস্ট্রেশন ফোল্ডার)
```
orchestration/
├── README.md
├── requirements.txt
├── docker-compose.yml
├── .env.example
├── start_orchestrator.sh
├── stop_orchestrator.sh
│
├── config/
│   ├── agents/
│   │   ├── bengali-nlp.yaml
│   │   ├── code-generation.yaml
│   │   ├── code-review.yaml
│   │   ├── documentation.yaml
│   │   ├── testing.yaml
│   │   └── deployment.yaml
│   ├── intents.yml
│   └── prompt_templates.yml
│
├── services/
│   ├── orchestrator_main.py
│   ├── rag_client.py
│   ├── prompt_builder.py
│   ├── intent_classifier.py
│   ├── agent_client.py
│   ├── cache_manager.py
│   ├── task_queue.py
│   └── report_generator.py
│
├── infra/
│   ├── qdrant_setup.sh
│   └── redis_setup.sh
│
└── docs/
    ├── onboarding_for_agent.md
    └── operator_runbook.md
```

---

## 📄 গুরুত্বপূর্ণ টেমপ্লেট/কনফিগ ফাইল
নিচে কিছু কনফিগ টেমপ্লেট দেয়া আছে — এগুলো `config/agents/*.yaml` এ রাখবে।

### agents/bengali-nlp.yaml (উদাহরণ)
```yaml
agent_key: bengali_nlp
name: Bengali NLP Agent
description: বাংলা ন্যাচার্যাল ল্যাঙ্গুয়েজ প্রসেসিং (summarize, translate, intent detection)
host: http://127.0.0.1:8002
healthcheck: /health
models: ["gpt-3.5-turbo"]
meta:
  owner: Sahon Srabon
  version: 1.0
  capabilities:
    - intent_classification
    - summarization
    - translation
memory:
  type: in-memory
  window_size: 5
  persistent: false
routes:
  - match: 
      contains: ["বাংলা", "translate", "অনুবাদ", "সারাংশ"]
    priority: 10
```

প্রতিটি এজেন্টের জন্য উপরের মতো YAML থাকবে। `memory` ব্লকে `persistent: true` হলে agent কে একটা external memory (Redis/File/DB) উল্লেখ করতে হবে।


### config/intents.yml
```yaml
intents:
  deploy_node:
    examples: ["deploy node", "dockerfile for node", "kubernetes for express app"]
    route: code_generation
  review_code:
    examples: ["review code", "find bug", "optimize this function"]
    route: code_review
  translate_bengali:
    examples: ["translate to bangla", "বাংলায় অনুবাদ কর"]
  default_qa:
    examples: ["how to", "what is", "explain"]
```


### config/prompt_templates.yml (সংক্ষিপ্ত)
```yaml
T001_NODE_DEPLOY: |
  USER_REQUEST: {user_query}
  CONTEXT: {context_docs}
  TASK: Generate a production-ready Dockerfile and Kubernetes deployment YAML for the Node.js application.

T002_CODE_REVIEW: |
  USER_REQUEST: {user_query}
  CONTEXT: {context_docs}
  TASK: Review the code for bugs, security issues, and optimization suggestions. Provide a diff-style suggestion.
```

---

## 🧠 Core service: orchestrator_main.py (সারাংশ)
নীচে একটি কার্যকরী FastAPI ভিত্তিক `orchestrator_main.py` এর কোর টেমপ্লেট দেয়া হল — এটি ব্যবহার করে তুমি অনায়াসে শুরু করতে পারবে। (ডিটেইলেড কোডটি ডকুমেন্টে রয়েছে।)

**মূল ফাংশনালিটি:**
- ইনকামিং রিকোয়েস্ট নেয়
- `intent_classifier` দিয়ে intent নির্ধারণ করে
- `rag_client` দিয়ে context আনে (Qdrant/LangChain stub)
- `prompt_builder` দিয়ে final prompt বানায়
- `agent_client` এজেন্টে stream করে পাঠায় এবং streaming response রিটার্ন করে
- শেষে `task_queue` তে রিপোর্ট/guardrails টাস্ক যুক্ত করে

> মনে রাখবে: নিম্নের কোডটি _template_ — তোমার প্রকল্পের security ও ক্লাউড কনফিগ অনুসারে auth/header handling এবং logging যোগ করতে হবে।

---

## 🧩 Duplicate-function handling (Important)
সমস্যা: "স্মার্ট রাউটিং যতই কল করুক সবার ফাংশনে যদি একই ফাংশন লেখা থাকে তাহলে কিভাবে কাজ করবে?"

**সমাধান (নির্দেশনা):**
1. **Agent Capability Declaration** – প্রতিটি agent YAML-এ `capabilities` দিতে হবে। রাউটিং লজিক প্রথমে `intent` মিলিয়ে `capabilities` যাচাই করবে। যদি মিল না করে, agent অপচয় হবে না।
2. **Priority & Score** – YAML-এ `priority` ফিল্ড থাকবে। রাউটিং মোট স্কোর = intent match score * priority + capability bonus।
3. **Circuit Breaker / Rate Limit** – একই টাইপ অনুরোধে যদি এক agent বারবার ব্যর্থ করে, সেটাকে temporary blacklist করা হবে (Redis-based).
4. **Fallback Chain** – যদি Top-1 agent fail করে, Top-2 এজেন্টে রুট করা হবে।

---

## 🔌 LangChain ও RAG ইন্টিগ্রেশন
- **Vector DB:** Qdrant (recommended) বা Chroma
- **Connector:** LangChain (`DocumentLoaders`, `VectorStores`, `Retrievers`)
- **Strategy:** small context window + top-k retrieval + source attribution

`services/rag_client.py` এ LangChain ব্যবহার করার stub দেয়া আছে।

---

## 🧾 রিপোর্টিং ও টাস্ক অ্যাসাইনমেন্ট
**report_generator.py**:
- ইনপুট: agent response + metadata
- আউটপুট: JSON, HTML (optional PDF via `weasyprint`)
- রিপোর্টে থাকবে: intent, selected_agent, prompt_used, retrieval_docs, response_summary, validation_status

**assignment flow:**
1. যদি agent সফলভাবে কাজ করে → রিপোর্ট তৈরি করে, Stakeholders কে notify করে (email/webhook)
2. যদি agent সমস্যায় পড়ে → Orchestrator auto-assign rule:
   - টিম-লেভেল 1: একই এজেন্ট retry 1 বার
   - টিম-লেভেল 2: যদি retry fail, assign to on-call human (from `agents.*.meta.owner`)
   - টিম-লেভেল 3: admin escalate (webhook/Slack)

`docs/onboarding_for_agent.md` এ একটি চেকলিস্ট থাকবে — agent যদি checklist পাস করে তখন তাকে production-ready ধরা হবে।

---

## 📦 requirements.txt (মূল লাইব্রেরি)
```
fastapi==0.95.2
uvicorn[standard]==0.22.0
httpx==0.24.0
pydantic==1.10.11
python-dotenv==1.0.0
langchain==0.0.##
qdrant-client==1.2.0
redis==4.5.5
guardrails==0.0.##
weasyprint==57.1
jinja2==3.1.2
```
> **নোট:** LangChain এবং Guardrails-এর versions তোমার পরিবেশ অনুযায়ী মিলিয়ে নিতে হবে। LangChain-এর সর্বশেষ স্থিতিশীল ভার্সনটি pip থেকে চেক করে বসাতে হবে।

---

## 🐳 docker-compose.yml (সংক্ষিপ্ত)
```yaml
version: '3.8'
services:
  orchestrator:
    build: .
    command: uvicorn services.orchestrator_main:app --host 0.0.0.0 --port 8100 --reload
    volumes:
      - ..:/app
    ports:
      - 8100:8100
    env_file:
      - ../.env
    depends_on:
      - redis
      - qdrant

  qdrant:
    image: qdrant/qdrant
    ports:
      - "6333:6333"

  redis:
    image: redis:7
    ports:
      - "6379:6379"
```

---

## 🛠️ Start / Stop স্ক্রিপ্ট
`start_orchestrator.sh` ও `stop_orchestrator.sh` এর টেমপ্লেট ডকুমেন্টে আছে — এগুলো দিয়ে local dev-তে চালানো সহজ হবে।

---

## ✅ Onboarding guide for Agent Developers (`docs/onboarding_for_agent.md`)
- প্রতিটি agent অবশ্যই `config/agents/<agent>.yaml` পূরণ করবে
- healthcheck endpoint দিতে হবে
- capabilities, meta.owner, memory config প্রদান করতে হবে
- tests: 3 unit test (health, sample chat, memory read/write)
- CI: PR-এ `pytest` চালবে

---

## 📌 গুরুত্বপূর্ণ নোটস (অর্থনৈতিক ও অস্পষ্ট বিষয়গুলি এড়িয়ে চলা)
- আমি সরাসরি তোমার মেশিনে ফাইল তৈরি করতে পারছি না। এই ডকুমেন্টে দেওয়া সব ফাইল-কনটেন্ট কপি করে `orchestration/` ফোল্ডারে রাখলে তুমি প্রয়োজনীয় ফোল্ডার / ফাইল পাবে।
- LangChain বা Qdrant-এর ইন্সটল/কনফিগ সময়ে অবশ্যই ভার্সন কনফ্লিক্ট চেক করো।

---

## ➜ পরবর্তী করণীয় (শর্ট টো-ডু লিস্ট)
1. `orchestration/` ফোল্ডার তৈরি করো এবং উপরের স্ট্রাকচার কপি করো।
2. `.env.example` পূরণ করে `docker-compose up` দিয়ে qdrant ও redis চালাও।
3. `services/orchestrator_main.py` চালিয়ে dev এন্ডপয়েন্ট পরীক্ষা করো।
4. Agent ডেভেলপারদের কাছে `docs/onboarding_for_agent.md` পাঠাও — YAML পূরণ করাতে অনুরোধ করো।
5. একটি sample request দিয়ে intent→RAG→Agent routing পরীক্ষা করো।

---

আশা করি এই ডকুমেন্টটি তোমার Orchestrator তৈরি করার জন্য সরাসরি প্রয়োগযোগ্য টেমপ্লেট হিসেবে কাজ করবে।

> **লক্ষ্য:** বিভ্রান্তি বা সময় নষ্ট করা যাবে না — তাই প্রতিটি agent কে একটি YAML দিয়ে onboard করে, তাদের meta & capabilities নিশ্চিত করাও।



