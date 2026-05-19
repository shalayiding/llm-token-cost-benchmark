# Does Translation Really Save LLM Token Costs?

[中文版 README](README_zh.md)

[translation.tokenstree.com](https://translation.tokenstree.com) sells a middleware that routes your LLM prompts through "cheaper" languages before sending them to the model. Their published token cost table (`tiktoken cl100k_base BPE`):

![tokenstree.com claimed token costs by language](docs/tokenstree_claims.png)

I built this benchmark to verify whether these numbers are accurate.

---

## The Experiment

### Setup

Take a fixed corpus of English text → translate it into 15 languages via Google Translate → count the BPE tokens each tokenizer produces → compare against English.

**75 chunks** across three sources:
- `data/raw/sample.txt` — 15 paragraphs covering AI, science, business, law, and medicine
- `ag_news` (HuggingFace) — 30 news headlines and summaries
- `wikitext-2` (HuggingFace) — 30 Wikipedia passages

**4 tokenizers** representing the models most people actually pay for:

| Tokenizer | Vocab | Used by |
|-----------|-------|---------|
| `cl100k_base` | 100k | GPT-4, GPT-3.5-turbo |
| `o200k_base` | 200k | GPT-4o, GPT-4.5 |
| `qwen2` (Qwen2-7B) | 152k | Alibaba Qwen family |
| `deepseek` (DeepSeek-V3) | 128k | DeepSeek V3/V4 |

---

## Results

### Plot 1 — Absolute BPE Tokens per Language

![BPE Token Counts](docs/plot1_bpe_counts.png)

Mean tokens per chunk (English baseline ≈ 76 tokens):

| Language | cl100k_base | o200k_base | qwen2 | deepseek |
|----------|------------|-----------|-------|----------|
| **English** | **76** | **76** | **78** | **76** |
| Spanish | 109 | 92 | 110 | 105 |
| French | 116 | 99 | 116 | 111 |
| Chinese | 135 | 91 | 80 | **72** |
| Russian | 182 | 108 | 135 | 121 |
| Arabic | 219 | 102 | 123 | 120 |
| Hindi | **372** | 121 | 350 | 218 |

The standout finding: **Chinese via DeepSeek-V3 uses only 72 tokens vs 76 for English** — it actually is cheaper. For GPT-4's `cl100k_base`, the same Chinese text costs 135 tokens, which is **1.77× English**.

### Plot 2 — Monthly Cost by Language & Model

![Monthly Cost Simulation](docs/plot2_cost_simulation.png)

At 1 million English input-tokens/month (current API pricing, May 2026):

| Language | GPT-4 Turbo | GPT-4o | Qwen2 | DeepSeek V3 |
|----------|------------|--------|-------|-------------|
| **English** | **$10.00** | **$2.50** | **$0.23** | **$0.14** |
| Chinese | $17.72 | $3.00 | $0.24 | **$0.13** |
| Russian | $23.91 | $3.55 | $0.40 | $0.22 |
| Hindi | $48.80 | $4.00 | $1.03 | $0.40 |

For GPT-4 users, routing Chinese costs **$17.72 vs $10.00** — you pay 77% more, not 8% less.

---

## What We Found

**The claim is tokenizer-specific — and the site doesn't say so.**

- **GPT-4 / GPT-4o (cl100k, o200k):** Chinese costs 1.77× and 1.20× English respectively. Every other language also costs more. The 0.92× claim is simply wrong for OpenAI models.
- **DeepSeek V3:** Chinese costs 0.95× English — actually cheaper. This is because DeepSeek's 128k vocab was trained on far more Chinese data, so Chinese characters map to single tokens more often.
- **Qwen2:** Chinese costs 1.03× English — roughly break-even.

The reason `cl100k_base` penalises non-English text is that it was built predominantly on English. Common English subwords are single tokens; CJK characters, Cyrillic, Arabic, and Devanagari scripts are split into multiple tokens per character. `o200k_base` (GPT-4o) is significantly better — Hindi drops from 4.9× to 1.6× English — but still more expensive than English for every language.

**Bottom line:** If you're paying for GPT-4 or GPT-4o, the middleware increases your bill. The only scenario where the claim is valid is DeepSeek V3 with Chinese, and at $0.14/month for English there is nothing meaningful to save.

### When translation *does* save tokens

The data reveals one legitimate use case — but the direction is the **opposite** of what tokenstree.com sells.

If your users write in a high-cost language and you're using GPT-4, translate their input **to English** before sending it to the model:

| User's language | cl100k tokens | After translating to English | Savings |
|----------------|--------------|------------------------------|---------|
| Hindi | 372 | 76 | **−80%** |
| Arabic | 219 | 76 | **−65%** |
| Korean | 168 | 76 | **−55%** |
| Russian | 182 | 76 | **−58%** |

A Hindi-speaking user's 500-token prompt costs the same as a 2 000-token English prompt under `cl100k_base`. Translating to English first before calling GPT-4 cuts that bill by 80%.

The site has the arrow backwards: the savings come from translating **non-English → English**, not English → something else.

---

## Interesting Directions

The data raises a few ideas worth exploring — none of which require buying middleware.

**1. Bilingual hybrid compression (code-switching)**
If the user's input is entirely in Hindi, you don't need to translate the whole thing. Instead, replace only the highest-cost words with their English equivalents while leaving the sentence structure intact — producing a mixed-language hybrid:

```
Original (pure Hindi, ~30 tokens):
"मुझे बताएं कि मशीन लर्निंग में overfitting क्या है और इसे कैसे रोकें।"

Hybrid (Hindi structure + English high-frequency words, ~18 tokens):
"मुझे बताएं कि machine learning में overfitting क्या है और इसे कैसे prevent करें।"
```

The mechanism: Devanagari characters each cost 2–3 tokens in `cl100k_base`, while "machine learning", "overfitting", and "prevent" are already high-frequency entries in the tiktoken vocabulary — single or double tokens. Swapping the expensive Hindi words for their English counterparts keeps the sentence skeleton intact, and modern LLMs handle code-switched text well.

The key insight: **don't translate the meaning, just replace token-inefficient words**. The higher the swap ratio, the more you save — but the higher the risk of semantic drift. Worth benchmarking on real workloads.

**2. Abbreviation and symbol compression**
Tokinensis claims 0.72× via "abbreviation + symbol compression." The idea is real even if their implementation is opaque: tiktoken assigns single tokens to common byte sequences and symbols. A pre-processing pass that replaces high-frequency phrases with short abbreviations (`therefore` → `∴`, `function` → `fn`, `for example` → `eg`) can measurably reduce token count for structured or repetitive text like code, legal docs, and templates — without any translation at all.

**3. Per-model language routing**
The optimal language depends entirely on which tokenizer you're paying for. Based on our measurements:
- **GPT-4 / Claude** (`cl100k_base`) — stay in English, everything else is more expensive
- **GPT-4o** (`o200k_base`) — significantly better than GPT-4 across the board; Chinese is 1.20×, Arabic 1.34×, Spanish/Portuguese only ~20% over
- **DeepSeek V3** — Chinese is actually cheaper (0.95×); route Chinese-language workloads directly without translating to English first
- **Qwen2** — Chinese is near break-even (1.03×); Japanese and Korean are relatively cheap too

A smart router that selects language based on the target model could extract real savings without blanket "translate everything to Chinese" logic.

**4. Structured content vs prose**
BPE ratios vary significantly by content type. Code, JSON, and URLs are largely ASCII and tokenize efficiently in any tokenizer. The penalty for non-English is concentrated in prose. A router that skips translation for structured payloads and only translates prose could reduce both latency and the risk of translation errors corrupting structured data.

---

## Reproduce It

```powershell
uv venv
uv pip install -e ".[all]"
# Open analysis.ipynb → Run All Cells
```

Edit `MODEL_PRICES` and `MONTHLY_VOLUME` in the notebook Config cell to match your model and usage.
Edit `configs/default.yaml` to change languages, tokenizers, or data sources.
