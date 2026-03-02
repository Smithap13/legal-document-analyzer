# -------------------------
# Legal_backend.py (Final Version — Backend Logic)
# -------------------------

import pdfplumber
import docx
import spacy
from transformers import pipeline

# -------------------------
# Load spaCy model
nlp = spacy.load("en_core_web_sm")

# Load Legal-BERT classifier (CPU)
classifier = pipeline(
    "text-classification",
    model="nlpaueb/legal-bert-base-uncased",
    device=-1  # CPU
)

# Load summarization model
summarizer = pipeline(
    "summarization",
    model="facebook/bart-large-cnn",
    tokenizer="facebook/bart-large-cnn",
    device=-1
)

# -------------------------
# Extract text functions
def extract_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def extract_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])

# -------------------------
# Preprocess text
def preprocess_text(text):
    doc = nlp(text)
    tokens = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct]
    return " ".join(tokens)

# -------------------------
# Filter relevant sentences
def filter_relevant_sentences(text):
    keywords = [
        "liability", "termination", "risk", "breach", "indemnification",
        "penalty", "default", "obligation", "damages", "responsibility"
    ]
    sentences = [sent.text.strip() for sent in nlp(text).sents]
    filtered = [s for s in sentences if any(k.lower() in s.lower() for k in keywords)]
    return filtered if filtered else sentences

# -------------------------
# Split text into chunks
def split_text(sentences, chunk_size=250):
    return [" ".join(sentences[i:i + chunk_size]) for i in range(0, len(sentences), chunk_size)]

# -------------------------
# Analyze text with Legal-BERT
def analyze_text(text):
    sentences = filter_relevant_sentences(text)
    chunks = split_text(sentences)

    aggregated = {}
    for chunk in chunks:
        results = classifier(chunk)
        for res in results:
            label = res["label"]
            score = res["score"]

            # Boost slightly for risk-heavy content
            risk_keywords = [
                "liability", "termination", "risk", "breach", "indemnification",
                "penalty", "default", "obligation", "damages", "responsibility"
            ]
            if any(k.lower() in chunk.lower() for k in risk_keywords):
                score = min(score * 1.15, 0.99)

            aggregated.setdefault(label, []).append(score)

    final_results = [{"label": l, "score": sum(s)/len(s)} for l, s in aggregated.items()]
    final_results.sort(key=lambda x: x["score"], reverse=True)
    return final_results

# -------------------------
# Extract key risk sentences + disclaimer
def extract_risks(text, top_n=5):
    risk_keywords = [
        "risk", "liability", "termination", "breach", "indemnification",
        "penalty", "default", "obligation", "damages", "responsibility"
    ]

    sentences = [sent.text.strip() for sent in nlp(text).sents]
    flagged = [
        f"{s}\n   ⚠️ (Review this clause carefully — it may indicate a potential legal or operational risk.)"
        for s in sentences if any(word in s.lower() for word in risk_keywords)
    ]

    if not flagged:
        flagged = ["No explicit risk-related clauses found."]

    disclaimer = (
    "###DISCL### ℹ️ Note: Every legal document contains some level of risk. "
    "The goal is to identify and manage it — not to remove it entirely."
)


    return flagged[:top_n] + [disclaimer]

# -------------------------
# Summarize text
def summarize_text(text, num_sents=2):
    relevant_text = " ".join(filter_relevant_sentences(text))
    try:
        summary = summarizer(
            relevant_text,
            max_length=180,
            min_length=20,
            do_sample=False
        )[0]["summary_text"]
        return summary
    except Exception as e:
        return f"Summarization failed: {e}"
