import tkinter as tk
from tkinter import messagebox, ttk
import json
import os
import nltk
from nltk.tokenize import RegexpTokenizer
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from deep_translator import GoogleTranslator

# Download NLTK data if not already present
nltk.download('stopwords')
nltk.download('wordnet')

# Tokenizer, stopwords, and lemmatizer
tokenizer = RegexpTokenizer(r'\w+')
stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()

# Resolve data files relative to THIS script's folder, so it works
# no matter what folder VS Code's terminal is pointed at.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Supported languages: display name -> Google Translate language code
LANG_CODES = {
    "English": "en",
    "Hindi": "hi",
    "Telugu": "te",
}

# ---------- Load and merge all law data ----------
law_data = []
files = ["ipc__2_.json", "crpc__1_.json", "cpc__1_.json"]
for fname in files:
    fpath = os.path.join(BASE_DIR, fname)
    if os.path.exists(fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
            for law in data:
                section = law.get("Section") or law.get("section") or law.get("section_number", "")
                title = law.get("section_title") or law.get("title", "")
                desc = law.get("section_desc") or law.get("description", "")
                law_data.append({
                    "Section": section,
                    "section_title": title,
                    "section_desc": desc,
                })
    else:
        print(f"Warning: {fpath} not found, skipping.")

# ---------- Preprocess and index keywords (English only — the source data is English) ----------
for law in law_data:
    content = f"{law['section_title']} {law['section_desc']}".lower()
    tokens = tokenizer.tokenize(content)
    tokens = [lemmatizer.lemmatize(token) for token in tokens if token not in stop_words]
    law["keywords"] = set(tokens)

# ---------- Translation helpers ----------
# Cache so the same section/language pair is never translated twice
# in one run (keeps repeat searches fast and avoids hammering the
# translation service).
_translation_cache = {}

def translate_text(text, target_lang):
    """Translate `text` into `target_lang` (a Google Translate code).
    Falls back to the original text if translation fails (e.g. no
    internet connection)."""
    if target_lang == "en" or not text:
        return text

    cache_key = (text, target_lang)
    if cache_key in _translation_cache:
        return _translation_cache[cache_key]

    try:
        # Google Translate has a ~5000 character limit per call.
        if len(text) <= 4500:
            translated = GoogleTranslator(source="auto", target=target_lang).translate(text)
        else:
            chunks = [text[i:i + 4500] for i in range(0, len(text), 4500)]
            translated = " ".join(
                GoogleTranslator(source="auto", target=target_lang).translate(c) for c in chunks
            )
        _translation_cache[cache_key] = translated
        return translated
    except Exception as e:
        print(f"Translation error ({target_lang}): {e}")
        return text  # fall back to original English text


def translate_to_english(text):
    """Translate the user's typed description (Hindi/Telugu/English)
    into English so it can be matched against the English keyword
    index. If it's already English, or translation fails, the
    original text is returned."""
    if not text:
        return text
    try:
        return GoogleTranslator(source="auto", target="en").translate(text)
    except Exception as e:
        print(f"Input translation error: {e}")
        return text

# ---------- Search logic ----------
def search_sections():
    user_input = entry.get("1.0", tk.END).strip()
    if not user_input:
        messagebox.showwarning("Input Required", "Please enter a problem description.")
        return

    target_lang_name = output_lang_var.get()
    target_lang = LANG_CODES.get(target_lang_name, "en")

    # The user can type in English, Hindi, or Telugu — translate to
    # English first since that's the language the keyword index is
    # built in.
    english_input = translate_to_english(user_input).lower()

    user_tokens = tokenizer.tokenize(english_input)
    user_tokens = [lemmatizer.lemmatize(token) for token in user_tokens if token not in stop_words]
    user_keywords = set(user_tokens)

    matches = []
    for section in law_data:
        matched_keywords = user_keywords & section["keywords"]
        if matched_keywords:
            matches.append((len(matched_keywords), section))

    output.delete("1.0", tk.END)

    if not matches:
        output.insert(tk.END, translate_text("No relevant sections found.", target_lang))
        return

    matches.sort(key=lambda r: r[0], reverse=True)

    # Cap how many results get translated/displayed — each extra
    # result is an extra translation call, so this keeps things fast.
    MAX_RESULTS = 15
    top_matches = matches[:MAX_RESULTS]

    blocks = []
    for _, section in top_matches:
        title = translate_text(section["section_title"], target_lang)
        desc = translate_text(section["section_desc"], target_lang)
        blocks.append(f"Section {section['Section']}: {title}\n{desc}\n")

    output.insert(tk.END, "\n\n".join(blocks))

    if len(matches) > MAX_RESULTS:
        note = translate_text(
            f"...and {len(matches) - MAX_RESULTS} more matching sections not shown.",
            target_lang,
        )
        output.insert(tk.END, f"\n\n{note}")

# ---------- GUI setup ----------
root = tk.Tk()
root.title("Court App: A Legal Awareness to the Public")

tk.Label(root, text="Court App: A LEGAL AWARENESS TO THE PUBLIC", font=("Arial", 16, "bold")).pack(pady=10)

lang_frame = tk.Frame(root)
lang_frame.pack(pady=5)
tk.Label(lang_frame, text="Show results in:", font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
output_lang_var = tk.StringVar(value="English")
lang_dropdown = ttk.Combobox(
    lang_frame,
    textvariable=output_lang_var,
    values=list(LANG_CODES.keys()),
    state="readonly",
    width=12,
)
lang_dropdown.pack(side=tk.LEFT)

tk.Label(
    root,
    text="Describe your legal problem below (English, Hindi, or Telugu):",
    font=("Arial", 12),
).pack()
entry = tk.Text(root, height=5, width=80)
entry.pack(pady=5)

tk.Button(root, text="Find Relevant Sections", command=search_sections, bg="green", fg="white").pack(pady=10)

tk.Label(root, text="Relevant Sections:", font=("Arial", 12)).pack()
output = tk.Text(root, height=20, width=100)
output.pack(pady=5)

root.mainloop()
