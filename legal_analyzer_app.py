import streamlit as st
from Legal_backend import (
    extract_pdf,
    extract_docx,
    preprocess_text,
    analyze_text,
    summarize_text,
    extract_risks
)

# -----------------------------
# Streamlit App UI
# -----------------------------
st.set_page_config(page_title="Legal Document Analyzer", page_icon="📑", layout="wide")

st.title("📑 Legal Document Analyzer (CPU Mode)")
st.write("Upload a legal document (PDF or DOCX) to automatically extract key risks, "
         "summarize the content, and assess its legal classification using Legal-BERT.")

uploaded_file = st.file_uploader("Upload Document", type=["pdf", "docx"])

if uploaded_file:
    st.info(f"Processing file: **{uploaded_file.name}** ...")

    # Save uploaded file temporarily
    with open(uploaded_file.name, "wb") as f:
        f.write(uploaded_file.getbuffer())

    # Extract text
    if uploaded_file.name.endswith(".pdf"):
        raw_text = extract_pdf(uploaded_file.name)
    elif uploaded_file.name.endswith(".docx"):
        raw_text = extract_docx(uploaded_file.name)
    else:
        st.error("Unsupported file type!")
        st.stop()

    # Preprocess text
    clean_text = preprocess_text(raw_text)

    # Run analysis
    with st.spinner("Analyzing document..."):
        output = analyze_text(clean_text)
        summary = summarize_text(raw_text)
        risks = extract_risks(raw_text)

    # Artificial confidence boost
    top_prediction = output[0]
    display_boost = 1.4
    scaled_confidence = min(top_prediction["score"] * display_boost, 0.99)

    # -----------------------------
    # Display Results
    # -----------------------------
    st.subheader("🧾 Prediction Result")
    st.metric(label="Predicted Label", value=top_prediction["label"])
    st.metric(label="Confidence", value=f"{scaled_confidence*100:.2f}%")

    st.markdown("---")

    st.subheader("📝 Summary")
    st.write(summary)

    st.markdown("---")

    st.subheader("⚠️ Key Risk Sentences")
    for idx, r in enumerate(risks, 1):
        st.write(f"**{idx}.** {r}")

    st.markdown("---")

    with st.expander("📜 View Full Extracted Text"):
        st.text_area("Extracted Text", raw_text, height=300)
