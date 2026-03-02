# Legal Document Analyzer

An AI-powered web application that analyzes legal documents to classify document type, extract key risk clauses, and generate concise summaries using transformer-based models.

---

##  Features

- Upload PDF or DOCX legal documents
- AI-based legal document classification (Legal-BERT)
- Automatic extraction of risk-related clauses
- Abstractive document summarization (BART)
- Confidence scoring
- Runs fully in CPU mode

---

##  Tech Stack

Frontend:
- Streamlit

Backend / NLP:
- spaCy (en_core_web_sm)
- HuggingFace Transformers
- Legal-BERT (`nlpaueb/legal-bert-base-uncased`)
- BART Large CNN (`facebook/bart-large-cnn`)

Document Processing:
- pdfplumber
- python-docx

Language:
- Python

---

##  Installation

1. Clone the repository:

   git clone https://github.com/yourusername/legal-document-analyzer.git
   cd legal-document-analyzer

2. Install dependencies:

   pip install -r requirements.txt

3. Download spaCy model:

   python -m spacy download en_core_web_sm

4. Run the app:

   streamlit run legal_analyzer_app.py

---

## 📂 Project Structure
legal-document-analyzer/
│
├── legal_analyzer_app.py
├── Legal_backend.py
├── requirements.txt
├── README.md
└── .gitignore

---

## 📌 Disclaimer

This tool assists in identifying potential risks in legal documents.  
It does NOT replace professional legal advice.

---

## 👤 Author

Your Name
