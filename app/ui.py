import streamlit as st
from pathlib import Path

from retrieval.search_pages import search_pages
from summarization.web_summary import generate_summary
from build_index import build_index_for_pdf

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="PDF Analysis Tool",
    layout="wide"
)

# ---------------- PATHS ----------------
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

# ---------------- STYLES ----------------
st.markdown("""
<style>

/* Header */
.header {
    background: linear-gradient(90deg, #2563eb, #1d4ed8);
    padding: 18px;
    color: white;
    font-size: 26px;
    font-weight: 600;
    border-radius: 10px;
    margin-bottom: 15px;
}

/* Sidebar box */
.sidebar-box {
    background: #ffffff;
    padding: 16px;
    border-radius: 10px;
    margin-bottom: 16px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
}

/* Result cards */
.card {
    background: #ffffff;
    color: #111827;              
    padding: 16px 18px;
    border-radius: 10px;
    margin-bottom: 14px;
    border-left: 4px solid #2563eb;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    line-height: 1.5;
    font-size: 15px;
}


/* Section titles */
.section-title {
    font-size: 18px;
    font-weight: 600;
    margin: 14px 0 8px 0;
}

/* Page chips (THIS IS WHAT YOU ASKED FOR) */
.page-chip {
    display: inline-block;
    background: #e0ecff;
    color: #1e40af;
    padding: 6px 12px;
    margin: 6px 6px 0 0;
    border-radius: 999px;
    font-size: 14px;
    font-weight: 500;
    border: 1px solid #bfdbfe;
}

/* Buttons */
.stButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
}

.stButton button:hover {
    background-color: #1e40af;
}

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown('<div class="header">📄 PDF Analysis Tool</div>', unsafe_allow_html=True)

# ---------------- LAYOUT ----------------
left, center, right = st.columns([1.2, 3, 1.2])

# ================= LEFT PANEL =================
with left:
    st.markdown('<div class="sidebar-box">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Upload PDF</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        label_visibility="collapsed"
    )

    if uploaded_file:
        save_path = DATA_DIR / uploaded_file.name
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.success(f"{uploaded_file.name} uploaded")

        with st.spinner("Indexing document..."):
            build_index_for_pdf(save_path)

        st.success("Indexing complete")

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="sidebar-box">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Documents</div>', unsafe_allow_html=True)

    pdfs = sorted([p.name for p in DATA_DIR.glob("*.pdf")])

    selected_pdf = st.radio(
        "Documents",
        pdfs if pdfs else ["No PDFs found"],
        label_visibility="collapsed"
    )

    st.markdown("</div>", unsafe_allow_html=True)

# ================= CENTER PANEL =================
with center:
    mode = st.radio(
        "Mode",
        ["Search", "Summarize"],
        horizontal=True
    )

    query = st.text_input("Ask a question about the document")

    submit = st.button("Run")

    if submit and query:
        pages, results = search_pages(query)

        if not results:
            st.warning("No relevant content found.")
        else:
            if mode == "Summarize":
                st.markdown('<div class="section-title">Summary</div>', unsafe_allow_html=True)

                context = " ".join(r["text"] for r in results)
                summary = generate_summary(context, query)

                for line in summary.split("\n"):
                    if line.strip():
                        st.markdown(
                            f'<div class="card">{line}</div>',
                            unsafe_allow_html=True
                        )

            else:
                st.markdown('<div class="section-title">Search Results</div>', unsafe_allow_html=True)

                for r in results[:5]:
                    st.markdown(
            f"""
            <div class="card">
                <div style="font-weight:600; color:#2563eb; margin-bottom:6px;">
                    Page {r['page_num']}
                </div>
                <div style="color:#111827;">
                    {r['text'][:300]}...
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


            # -------- RELEVANT PAGES (CLEAN LOOK) --------
            st.markdown('<div class="section-title">Relevant Pages</div>', unsafe_allow_html=True)

            page_html = ""
            for p in sorted(pages):
                page_html += f'<span class="page-chip">Page {p}</span>'

            st.markdown(page_html, unsafe_allow_html=True)

# ================= RIGHT PANEL =================
with right:
    st.markdown('<div class="section-title">Example Queries</div>', unsafe_allow_html=True)

    examples = [
        "What is Big Data?",
        "Explain data warehousing",
        "Benefits of analytics",
        "Key concepts in AI"
    ]

    for ex in examples:
        if st.button(ex):
            st.session_state["query"] = ex
            st.experimental_rerun()
