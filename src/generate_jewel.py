import json
import random
import time
from datetime import date
from typing import Literal
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field

class Jewel(BaseModel):
    title: str = Field(description="Short title, at most 6 words, drawn from what this verse says, not from the theme name")
    original: str = Field(description="Original verse in Devanagari, exactly as in the source, line breaks preserved")
    transliteration: str = Field(description="IAST transliteration of the original")
    translation: str = Field(description="Clear, accessible English meaning")
    translation_source: str = Field(description="'AI draft – needs review' for your own rendering")
    author_speaker: str = Field(description="Who speaks or composed the passage, and to whom")
    source: str = Field(description="Name of the text, e.g. 'Bhagavad Gītā'")
    source_reference: str = Field(description="Chapter/verse or mantra number only, e.g. '13.15'")
    reflection: str = Field(description="2–4 contemplative sentences")
    contemplation: str = Field(description="One question for quiet reflection")
    image_prompt: str = Field(description="Vertical 4:5 fine-art image prompt, no text in image")
    source_confidence: Literal["high", "medium", "low"]
    source_notes: str = Field(description="Any uncertainty about wording, numbering or attribution; empty string if none")

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "generator.md"
PROMPT_VERSION = "generator-v2"
MODEL = "gemini-3.5-flash-lite"
THINKING_LEVEL = "low"

THEMES = [
    "Nature of the Absolute (Brahman/Ātman)",
    "Brahman and the deities",
    "Guru Tattva",
    "Witness consciousness",
    "Māyā and the appearance of separation",
    "Freedom, ego and equanimity",
    "The ordinary moment",
]

SOURCES = [
    "Principal Upaniṣads",
    "Bhagavad Gītā",
    "Ādi Śaṅkarācārya (stotras and prakaraṇa granthas)",
    "Stotras and Sahasranāmas read Advaitically",
    "Guru Gītā / Avadhūta Gītā / Dattātreya tradition",
    "Classic Advaita treatises (Aṣṭāvakra Gītā, Ribhu Gītā, Yoga Vāsiṣṭha, Pañcadaśī, Gauḍapāda Kārikā)",
]

theme = random.choice(THEMES)
source = random.choice(SOURCES)
today = date.today()

request = f"""
Propose one Daily Jewel.

Today: {today:%d %B %Y} (if this date has festival significance, you may prefer a fitting passage)
Theme: {theme}
Source tradition: {source}
"""

# Load environment variables from the .env file
load_dotenv()

RETRYABLE_STATUS = {429, 500, 502, 503, 504}
MAX_ATTEMPTS = 3

def call_gemini(client, system_prompt: str, request: str):
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return client.interactions.create(
                model=MODEL,
                system_instruction=system_prompt,
                input=request,
                generation_config={"thinking_level": THINKING_LEVEL},
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": Jewel.model_json_schema(),
                },
            )
        except Exception as e:
            status = getattr(e, "status_code", None)
            if status not in RETRYABLE_STATUS or attempt == MAX_ATTEMPTS:
                raise                       # permanent error, or out of attempts: stop
            wait = 2 ** attempt + random.uniform(0, 1)
            print(f"Gemini returned {status} (attempt {attempt}/{MAX_ATTEMPTS}), retrying in {wait:.1f}s…")
            time.sleep(wait)

# Initialize the client. It automatically picks up GEMINI_API_KEY from your environment.
client = genai.Client()
system_prompt = PROMPT_PATH.read_text(encoding="utf-8")

# Test the setup with a basic call
interaction = call_gemini(client, system_prompt, request)

# Printing response for verification
jewel = Jewel.model_validate_json(interaction.output_text)
row = jewel.model_dump()
row.update(
    theme=theme,
    status="draft",
    source_verified=False,
    generation_meta={"model": MODEL, "prompt_version": PROMPT_VERSION, "source_tradition": source, "thinking_level": THINKING_LEVEL},
)

print(json.dumps(row, indent=2, ensure_ascii=False))