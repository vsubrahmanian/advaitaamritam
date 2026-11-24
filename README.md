# 🪷 अद्वैतामृतम् — Advaitaamritam

**One profound Advaita Vedanta “Jewel” every day** — a verse, its meaning, a short reflection and a question for contemplation.

This repository is also a **hands-on AI engineering learning project**. Step by step it grows from manual prompting into a human-in-the-loop pipeline: LLM APIs → structured output → source verification → evaluation → RAG → multimodal content → workflow automation → agents.

> **Advaitaamritam is the product. AI is the learning journey. This repository is the record of that journey.**

---

## Principles

- **AI proposes, a human verifies.** Every AI-proposed verse, translation and attribution is treated as *unverified* until checked against a trusted edition.
- **Valid JSON ≠ true content.** Structured output proves the shape of a response, not that a quote or citation is real.
- **Nothing is published automatically.** The database itself enforces that a Jewel can't be `approved` or `published` unless its source is verified.
- **Authenticity over volume.** One good Jewel a day; everything else is repurposed from it.

---

## Status

| Milestone | Focus | Status |
|---|---|---|
| M0 | Manual Daily Jewel (prompting) | ✅ Done |
| M1 | AI content generator (LLM API + structured output) | 🔄 In progress |
| M2 | Source library + citation verifier | ⏳ |
| M3 | AI reviewer + evaluation | ⏳ |
| M4 | Knowledge base + RAG | ⏳ |
| M5–M9 | Repurposing, orchestration, agents, publishing, showcase | ⏳ |

Full plan: [docs/roadmap.md](docs/roadmap.md)

---

## Tech stack (current)

- **Python 3** with a virtual environment
- **Google Gemini API** via the [`google-genai`](https://ai.google.dev/gemini-api/docs/get-started) SDK
- **Pydantic** for structured output schemas and validation
- **Supabase** (PostgreSQL) for storing Jewels and image assets
- **python-dotenv** for loading API keys from `.env`

---

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd advaitaamritam
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate        # your prompt now starts with (.venv)
pip install -r requirements.txt
```

Without activating, the same works as:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

> Run `source .venv/bin/activate` in every new terminal. If you see `zsh: command not found: pip`, the environment isn't active.

### 3. Add your API key

```bash
cp .env.example .env
```

Open `.env` and set `GEMINI_API_KEY` (create one in [Google AI Studio](https://aistudio.google.com)).
`.env` is git-ignored — never commit real keys.

### 4. Set up the database (optional for now)

Run the SQL files in `supabase/migrations/` in order, in the Supabase SQL Editor.

### 5. Run

```bash
python src/generate_test.py
```

Generates the reflection, contemplation and image prompt for a fixed sample verse and prints validated JSON.
(`src/generate_jewel.py` — the full Jewel generator — is being built in M1.3.)

### Updating dependencies

After installing a new package:

```bash
.venv/bin/python -m pip freeze > requirements.txt
```

and commit `requirements.txt`.

---

## Project structure

```text
advaitaamritam/
├── README.md
├── requirements.txt        # pinned Python dependencies
├── .env.example            # which keys are needed (no values)
├── docs/
│   ├── roadmap.md          # milestones and learning plan
│   └── learning/           # one note per milestone: learned / built / didn't work / changed
├── prompts/                # prompts kept as versioned files
├── src/                    # Python code
├── supabase/
│   ├── migrations/         # database schema changes (SQL)
│   └── advaitaamritam_jewels_template.csv
├── output-samples/         # example Jewels (text + image)
└── branding/
```

---

## Jewel lifecycle

```text
draft → review → approved → published
           └──→ rejected
```

New Jewels are always created as `draft` with `source_verified = false`.

---

## Learning notes

- [M0 — Prompting](docs/learning/m0-prompting.md)
- [Content prompting](docs/learning/content-prompting.md) · [Image prompting](docs/learning/image-prompting.md)
- [M1 — AI content generator (plan)](docs/learning/m1-ai-content-generator.md)
- [M1.1 — Gemini API integration](docs/learning/m1.1-gemini-llm-api-integration.md) · [Why a virtual environment](docs/learning/m1.1-notes.md)
- [M1.2 — Schema, types & constraints](docs/learning/m1.2-schema-and-constraints.md)

---

## License

[MIT](LICENSE)

*For the sincere seeker. For the love of Truth.* 🪷
