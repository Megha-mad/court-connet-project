# court-connet-project
# Court App — A Legal Awareness Tool for the Public

A desktop app that helps people find relevant sections of Indian law —
**IPC**, **CrPC**, and **CPC** — just by describing their problem in
plain language, in **English, Hindi, or Telugu**. No legal knowledge
or exact terminology required.

##  Features
- Plain-language search over 1,270+ sections (IPC, CrPC, CPC combined)
- Results ranked by keyword relevance
- Multilingual: type and view results in English, Hindi, or Telugu
- Simple Tkinter desktop GUI, no server or browser needed

##  How It Works
1. **Normalize** — IPC/CrPC/CPC JSON datasets merged into one schema
2. **Preprocess** — tokenize → remove stopwords → lemmatize (NLTK),
   building a keyword index per section
3. **Match & rank** — user query goes through the same pipeline;
   sections are ranked by keyword overlap with the query
4. **Translate** (multilingual version) — non-English input is
   translated to English for matching, then results are translated
   back to the chosen display language, with in-session caching

##  Libraries Used
| Library | Purpose |
|---|---|
| `tkinter` | GUI |
| `nltk` | Tokenization, stopwords, lemmatization |
| `deep-translator` | English ↔ Hindi/Telugu translation |
| `json`, `os` | Data loading, file paths |

##  Structure
```
csp.py               # English-only version
csp_multilang.py      # English/Hindi/Telugu version
ipc__2_.json / crpc__1_.json / cpc__1_.json
```

##  Run It
```bash
pip install nltk deep-translator
python csp_multilang.py
```

## Example
**Input:** "someone stole my bike"
**Output:** Ranked IPC theft-related sections with number, title,
and description — translatable to Hindi/Telugu.

##  Disclaimer
For general legal awareness only — not a substitute for professional
legal advice.

## 📄 License
MIT (or your preferred license)
