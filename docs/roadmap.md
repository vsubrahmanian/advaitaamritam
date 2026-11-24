# 🪷 अद्वैतामृतम् — Advaitaamritam
## AI Learning & Content Automation Roadmap

*Version 2 — revised 24 Nov 2026 (see Changelog at the end)*

### Project Vision

Build a small, authentic and sustainable content initiative that shares **one profound Advaita Vedanta “Jewel” every day**, and gradually distributes that same core content across WhatsApp, Instagram, YouTube Shorts, X and a blog.

At the same time, use Advaitaamritam as a practical **AI/GenAI learning project**—progressively introducing APIs, structured outputs, source verification, evaluation, RAG, multimodal generation, workflows, agents and publishing automation.

The final result should be a **shareable GitHub portfolio project** demonstrating practical AI engineering.

The roadmap is **provider-neutral**. The current LLM is **Google Gemini** (via the `google-genai` SDK); swapping or comparing providers later is itself a learning exercise.

---

# 1. Core Target

## ONE high-quality Jewel per day

This is the only original-content target.

Everything else is a repurposing of that Jewel.

### Principles

- AI assists with research, drafting, translation, visual concepts and repurposing.
- Human review remains mandatory for scripture, Sanskrit, attribution and interpretation.
- **Valid JSON proves the shape of a response, not the truth of its content.** Every AI-proposed source detail is unverified until checked.
- One approved Jewel becomes the source for all platforms.
- Authenticity and consistency matter more than volume.
- Automation should remove repetitive work—not replace human curation.
- **Not every check needs AI.** Prefer deterministic code (lookups, templates, transliteration) wherever it is reliable.

### Jewel lifecycle

```text
draft → review → approved → published
           └──→ rejected
```

Rejected Jewels are kept — they are valuable evaluation data.

---

# 2. Learning Journey

| Milestone | What we build | What we learn | Status |
|---|---|---|---|
| M0 | Manual Daily Jewel | Prompt engineering | ✅ Done |
| M1 | AI content generator | LLM APIs + structured output | 🔄 In progress (M1.1 done) |
| M2 | Source library + citation verifier | Data curation + deterministic verification | ⏳ |
| M3 | AI reviewer + eval set | LLM-as-judge + evaluation | ⏳ |
| M4 | Advaita knowledge base | Embeddings + RAG | ⏳ |
| M5 | One Jewel → multiple formats | Templates + multimodal AI | ⏳ |
| M6 | Automated workflow | Orchestration (n8n / GitHub Actions) | ⏳ |
| M7 | Human approval + AI agents | Agents + tool calling | ⏳ |
| M8 | Auto-publishing | Social APIs + scheduling | ⏳ |
| M9 | Showcase platform | AI architecture + engineering polish | ⏳ |

---

# 3. Ongoing Practices (every milestone)

These are not milestones — they run through the whole project.

### Golden set (evaluation data)

Keep every approved Jewel **and** every rejected one with the reason. Whenever a prompt or model changes, re-run against this set and compare. This is *prompt regression testing*.

### Prompt versioning

Prompts live as files in `prompts/`, each with a version number. Every generated row records which prompt version produced it.

### Generation metadata

Every row records how it was made: `model`, `prompt_version`, input/output tokens. This makes cost visible and enables later evaluation.

### Learning notes

One note per sub-milestone in `docs/learning/` — what I learned, what I built, what didn't work, what I changed.

---

# 4. M0 — Manual Workflow ✅

### Goal

**1 Jewel → 1 image → WhatsApp post**, using ChatGPT manually.

### Learned

- Prompt engineering (role → task → context → constraints → output)
- System vs user prompts
- Image prompting
- Source attribution and editorial judgement
- Supabase basics: `jewels` table, `jewel-assets` storage bucket

### Deliverable

A consistent manual process, `prompts/daily-jewel.md`, and sample Jewels in `output-samples/`.

---

# 5. M1 — AI Content Generator (current)

Move from manually prompting a chat app to calling an LLM API from Python. **No n8n in M1** — learn what happens underneath an automation tool first.

### Workflow

```text
Python script
   ↓  system instruction (prompts/generator.md) + request
LLM API (Gemini)
   ↓
Structured Jewel JSON
   ↓
Pydantic validation
   ↓
Assemble row in Python (source_verified = false, status = draft)
   ↓
Supabase
```

### Sub-milestones

| Step | Build | Learn | Status |
|---|---|---|---|
| M1.1 | First Gemini API call with a fixed source packet | API keys, `.env`, SDK, Pydantic schema | ✅ |
| M1.2 | Housekeeping + database migration | `requirements.txt`, SQL migrations, constraints | ⏳ |
| M1.3 | Full Jewel generator (Gemini proposes the whole Jewel) | Schema design, system instructions, prompt files | ⏳ |
| M1.4 | Hallucination baseline + Supabase insert | Measuring model reliability, `supabase-py`, error handling, retries | ⏳ |
| M1.5 | WhatsApp renderer + docs + commit | Templates (Jinja2), documentation | ⏳ |

### Generated fields (Pydantic model)

```text
title
original
transliteration
translation
translation_source      # "Own rendering", translator + edition, or "AI draft – needs review"
author_speaker
source
source_reference
theme                   # Literal[...] of the themes in the prompt
reflection
contemplation
image_prompt
source_confidence       # Literal["high", "medium", "low"]
source_notes            # model states any uncertainty here, e.g. recension differences
```

Uncertainty goes in `source_confidence` / `source_notes` — **never** as a "Needs verification" string inside content fields.

### Set by Python / database, never by the model

```text
id
source_verified   = false      # boolean NOT NULL DEFAULT false (enforced in the database too)
status            = "draft"
generation_meta   = { model, prompt_version, input_tokens, output_tokens }
created_at
date              # assigned at approval, not generation
image_url
```

### Prompt split

- `prompts/generator.md` — role, rules, source pool, themes, image guidelines, uncertainty rule. Sent as the **system instruction**.
- The WhatsApp layout moves out of the prompt and into a Python template (M1.5).

### Avoiding repeats

Pass the last ~30 `source_reference` values from Supabase into the request so the model avoids recently used passages — a first taste of feeding your own data as context.

### Hallucination baseline (M1.4)

Generate 10 Jewels and verify each manually against a trusted edition. Record in `docs/learning/m1.4-hallucination-baseline.md`:

- wrong or invented verse text
- wrong chapter/verse reference
- wrong speaker/attribution
- whether `source_confidence` matched reality

This number is the motivation and benchmark for M2 and M3.

### Learn

- REST APIs, API keys, environment variables
- JSON, schemas, structured outputs, `Literal` and `Field` constraints
- System instructions vs input
- Error handling, retries
- Token/cost awareness
- SQL migrations (`supabase/migrations/`)
- Testing LLM code with pytest and recorded responses (no live API call in tests)

### Definition of done

```bash
python src/generate_jewel.py
```

produces a validated draft Jewel row in Supabase, with metadata, **with zero manual copy/paste**. Images can remain manual.

---

# 6. M2 — Source Library + Citation Verifier

Before asking AI to check AI, check against **trusted text with plain code**.

### Workflow

```text
Generated Jewel ("Bhagavad Gita 13.15", original text)
   ↓
Look up canonical text for that reference in the local source library
   ↓
Normalize (Unicode NFC, punctuation, danda) + fuzzy match
   ↓
match / mismatch / reference not found
   ↓
Stored as verification result → human makes the final call
```

### Build

- Start with **one text**: the Bhagavad Gita (~700 verses), stored with metadata (text, chapter, verse, recension notes).
- Add more texts gradually (principal Upanishads, Shankara's stotras and prakarana granthas, etc.).
- Record provenance and license for each source (e.g. GRETIL e-texts — check each text's terms).
- Generate IAST transliteration deterministically from Devanagari (`indic-transliteration`) and compare with the model's.

### Learn

- Data curation and provenance
- Unicode and Sanskrit text handling (NFC, combining marks, why identical-looking strings differ)
- Fuzzy string matching
- Deterministic vs probabilistic checks

### Important principle

The library built here becomes the RAG corpus in M4 — no wasted work.

---

# 7. M3 — AI Reviewer + Evaluation

The citation verifier covers the *source*. The AI reviewer covers the *interpretation*.

### Workflow

```text
              ┌── PASS ───→ Human Review
Generator ───→ Citation Verifier ───→ AI Reviewer
              └── FAIL ───→ Regenerate / Human Review
```

### Reviewer checks (rubric)

- Is the translation reasonable?
- Is the reflection faithful to the verse?
- Is the interpretation genuinely Advaitic?
- Is it clear for a beginner without losing rigour?
- Is it preachy or generic-motivational?

### Example output

```json
{
  "status": "needs_review",
  "scores": { "faithfulness": 4, "advaitic": 5, "clarity": 4, "tone": 3 },
  "issues": ["Reflection drifts into self-help phrasing"],
  "suggestions": ["Remove 'unlock your potential'"]
}
```

### Evaluation

- Run the reviewer against the golden set: does it agree with my human approve/reject decisions?
- Track agreement over time; compare models.

### Learn

- LLM-as-judge and rubric design
- Evaluation datasets and metrics
- Prompt regression testing

### Important principle

**AI checks → human approves.** The AI reviewer is never an unquestionable authority.

---

# 8. M4 — Advaita Knowledge Base + RAG

Use the M2 source library for **selection and grounding**, not just verification.

```text
Theme / occasion of the day
   ↓
Semantic search over the source library
   ↓
Candidate passages (with metadata)
   ↓
LLM writes reflection grounded in the retrieved passage
   ↓
Daily Jewel
```

### Learn

- Embeddings
- Vector databases
- Semantic search + metadata filtering (by text, chapter, theme)
- Retrieval Augmented Generation (RAG)
- Grounded generation and citation of retrieved sources

### Possible technologies

- PostgreSQL + pgvector (already available in Supabase)
- Qdrant (interesting alongside local models via Ollama)

---

# 9. M5 — One Jewel → Many Formats

The approved Jewel becomes the source for all other formats.

**The model writes content; code does layout.**

| Format | How |
|---|---|
| WhatsApp | Deterministic template from the Jewel row |
| Instagram quote card / carousel | AI background image + **text overlaid in code** (Pillow/HTML, Devanagari font such as Noto Serif Devanagari) |
| Instagram caption, X post | Short LLM transformation + template |
| YouTube Shorts | Hook → verse → simple explanation → contemplation; TTS for narration |
| Blog | Title → introduction → verse → context → reflection → contemplation → references |

Image models render Devanagari unreliably — never rely on them for the verse text.

### Learn

- Templating (Jinja2)
- Prompt chaining / content transformation
- Image generation
- Text overlay and typography in code
- Audio/TTS
- Video generation concepts

---

# 10. M6 — Orchestration Layer

Automate the pipeline. Keep business logic in Python; the orchestrator schedules and connects.

```text
              DAILY SCHEDULE
                    │
                    ▼
        Select theme / occasion
                    │
                    ▼
            Retrieve sources (RAG)
                    │
                    ▼
              AI Generator
                    │
                    ▼
            Citation Verifier
                    │
                    ▼
               AI Reviewer
                    │
              ┌─────┴─────┐
            FAIL         PASS
              │            │
         Regenerate        ▼
                     Human Review
                           │
                           ▼
                    Approved Jewel
                           │
                           ▼
                     Repurposing
                           │
             ┌─────────┬───┴────┬─────────┐
             ▼         ▼        ▼         ▼
         WhatsApp  Instagram    X     YouTube / Blog
```

### Options to compare

- **GitHub Actions cron** — simplest scheduler for Python scripts
- **n8n** — visual orchestration, webhooks, integrations

Comparing them teaches what an orchestrator actually adds.

### Learn

- Workflow orchestration and scheduling
- Webhooks and API integrations
- Conditional branches and error handling
- Secrets management
- Supabase security: anon vs service-role keys, Row Level Security
- Observability (e.g. Langfuse) once there is a pipeline worth tracing

---

# 11. M7 — Human Approval + AI Agents

Do not begin with agents.

First deterministic workflows. Then AI workflows. Then agents.

### Eventually

```text
Advaita Agent
│
├── Search Source Library
├── Verify Citation
├── Generate Jewel
├── Review Jewel
├── Generate Image
├── Generate Social Posts
├── Save to Database
└── Request Human Approval
```

The agent decides which tool to use and when; the human approval tool is mandatory before anything public.

### Learn

- Tool / function calling
- Agent loops
- Human-in-the-loop systems
- Guardrails

---

# 12. M8 — Publishing Automation

Only after the content workflow is reliable should publishing be automated.

```text
Approved Jewel
       │
       ▼
Content Pack
       │
 ┌─────┼─────┬──────┐
 ▼     ▼     ▼      ▼
IG     X   YouTube  Blog
```

### Learn

- OAuth and API authentication
- Social APIs and rate limits
- Scheduling and webhooks
- Idempotency and retries
- Publishing status tracking

Keep a human approval gate before public publishing.

---

# 13. M9 — Showcase GitHub Project

The final repository can look approximately like:

```text
advaitaamritam/
│
├── README.md
├── requirements.txt
│
├── docs/
│   ├── architecture.md
│   ├── content-pipeline.md
│   ├── ai-evaluation.md
│   └── learning/
│
├── prompts/
│   ├── generator.md
│   ├── reviewer.md
│   ├── instagram.md
│   ├── youtube.md
│   └── blog.md
│
├── templates/
│   ├── whatsapp.txt.j2
│   └── blog.md.j2
│
├── workflows/
│
├── src/
│   ├── ai/
│   ├── verify/
│   ├── rag/
│   ├── render/
│   └── models/
│
├── supabase/
│   └── migrations/
│
├── knowledge/
│   ├── sources.md
│   └── texts/
│
├── evals/
│   └── golden-set/
│
├── tests/
│
└── output-samples/
```

---

# 14. Recommended Pace

This is a hobby project at approximately **2–3 hours/week**. Plan for roughly **6 months**; M8–M9 are optional stretch goals.

| Period | Focus |
|---|---|
| Weeks 1–3 | M1 — generator, migration, baseline, Supabase insert, WhatsApp template |
| Weeks 4–7 | M2 — Gita source library, Unicode, citation verifier |
| Weeks 8–10 | M3 — AI reviewer, golden set, evaluation |
| Weeks 11–14 | M4 — embeddings, pgvector, RAG |
| Weeks 15–18 | M5 — repurposing, image overlay, TTS |
| Weeks 19–22 | M6 — GitHub Actions vs n8n, security, observability |
| Weeks 23–26 | M7 — agents; M8/M9 as time allows |

---

# 15. Document the Learning

Do not hide the learning process.

```text
docs/learning/m2-citation-verifier.md
```

Example:

> ## What I learned
>
> Why an LLM alone isn't sufficient for authoritative scripture retrieval.
>
> ## What I built
>
> A Gita source library and a citation verifier with fuzzy matching.
>
> ## What didn't work
>
> Exact string comparison failed on identical-looking Devanagari because of Unicode normalization differences.
>
> ## What I changed
>
> Normalized all text to NFC and stripped danda/punctuation before matching.

This demonstrates actual engineering learning rather than simply assembling AI tools.

---

# 16. Resume / Portfolio Positioning

The project should eventually demonstrate:

> **Designed and implemented a human-in-the-loop, source-verified RAG pipeline for grounded Advaita content generation — including structured LLM outputs, deterministic citation verification, LLM-as-judge evaluation with a golden set, multimodal generation and multi-platform distribution.**

This is significantly stronger than:

> “Built an AI content generator.”

---

# 17. What NOT to Build Yet

Avoid over-engineering the hobby project.

- No complex custom app initially.
- No fully autonomous publishing.
- No need for multiple original pieces every day.
- No elaborate analytics dashboard initially.
- No need to support every social platform immediately.
- No custom frontend until the workflow proves useful.
- No n8n or agents until the Python pipeline works end-to-end.

---

# 18. Guiding Principle

### The public-facing goal is simple:

**One Jewel per day. 🪷**

### The engineering underneath can progressively become sophisticated:

```text
Prompt
  ↓
LLM API
  ↓
Structured Output
  ↓
Deterministic Source Verification
  ↓
AI Evaluation
  ↓
RAG
  ↓
Multimodal Generation
  ↓
Workflow Automation
  ↓
Human Approval
  ↓
Agents
  ↓
Multi-platform Publishing
  ↓
Analytics
```

The project should grow in complexity **only when that complexity teaches something useful or removes real manual work**.

**Advaitaamritam is the product.  
AI is the learning journey.  
The GitHub repository is the record of that journey.**

---

# Changelog

### v2 — 24 Nov 2026

- Made the roadmap provider-neutral; current LLM is Gemini.
- Added status column to the milestone table (M0 done, M1.1 done).
- Removed n8n from M1; M1 is Python-only.
- Expanded M1 into sub-milestones M1.1–M1.5 with the full Jewel schema, `source_verified` (DB-enforced default false), `translation_source`, `source_confidence`/`source_notes`, generation metadata and a hallucination baseline.
- Inserted new **M2 — Source Library + Citation Verifier** (deterministic checking before AI review); later milestones renumbered (now M0–M9).
- AI reviewer (M3) now focuses on interpretation, with a rubric and golden-set evaluation.
- Added "Ongoing Practices": golden set, prompt versioning, generation metadata, learning notes.
- Added `rejected` to the Jewel lifecycle.
- M5: model writes content, code does layout; verse text overlaid in code, not by the image model.
- M6: compare GitHub Actions and n8n; added Supabase security and observability.
- Pace changed from 12 weeks to ~6 months.
- Updated repo structure (templates, migrations, evals, tests) and portfolio statement.

### v1

- Original roadmap (M0–M8, 12-week pace).
