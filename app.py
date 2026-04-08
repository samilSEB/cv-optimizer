"""
CV-Optimizer: Streamlit App
Optimiert Lebenslauf und generiert Anschreiben basierend auf Stellenanzeigen.
"""

import os
import streamlit as st
from dotenv import load_dotenv

from modules.cv_parser import parse_cv
from modules.ai_optimizer import AIOptimizer
from modules.cv_writer import write_optimized_cv
from modules.cover_letter import create_cover_letter_docx
from modules.pdf_converter import convert_to_pdf

load_dotenv()

DEFAULT_CV_PATH = "/Users/samilozturk/Documents/Lebenslauf_Samil_Oeztuerk_updated.docx"
TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "templates", "cv_template.docx")

st.set_page_config(page_title="CV-Optimizer", page_icon="📄", layout="wide")
st.title("📄 CV-Optimizer")
st.caption("Optimiert deinen Lebenslauf automatisch für jede Stellenanzeige")

# --- Sidebar ---
with st.sidebar:
    st.header("Einstellungen")

    provider = st.selectbox("AI Provider", ["anthropic", "openai"], format_func=lambda x: "Claude (Anthropic)" if x == "anthropic" else "GPT (OpenAI)")

    if provider == "anthropic":
        default_key = os.getenv("ANTHROPIC_API_KEY", "")
        api_key = st.text_input("Anthropic API Key", value=default_key, type="password")
    else:
        default_key = os.getenv("OPENAI_API_KEY", "")
        api_key = st.text_input("OpenAI API Key", value=default_key, type="password")

    st.divider()
    st.caption("Der CV muss auf 1 Seite passen. Nur Profil und Skills werden angepasst.")

# --- Session State initialisieren ---
for key in ["cv_data", "step", "optimized_profile", "optimized_skills_left",
            "optimized_skills_right", "cover_letter_text", "cv_docx", "cover_letter_docx"]:
    if key not in st.session_state:
        st.session_state[key] = None

if "step" not in st.session_state or st.session_state.step is None:
    st.session_state.step = 1

# ============================================================
# SCHRITT 1: Input
# ============================================================
st.header("Schritt 1: Lebenslauf & Stellenanzeige")

col1, col2 = st.columns(2)

with col1:
    use_default = st.checkbox("Standard-CV verwenden", value=True)
    uploaded_file = None
    if not use_default:
        uploaded_file = st.file_uploader("Lebenslauf hochladen (.docx)", type=["docx"])

with col2:
    job_posting = st.text_area("Stellenanzeige einfügen", height=300, placeholder="Kopiere hier die Stellenanzeige rein...")

if st.button("🔍 Analysieren & Optimieren", type="primary", disabled=not api_key or not job_posting):
    if not api_key:
        st.error("Bitte API-Key in der Sidebar eingeben.")
    elif not job_posting:
        st.error("Bitte Stellenanzeige einfügen.")
    else:
        # CV laden
        if use_default:
            cv_path = DEFAULT_CV_PATH
        else:
            if uploaded_file is None:
                st.error("Bitte CV hochladen.")
                st.stop()
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
                tmp.write(uploaded_file.getvalue())
                cv_path = tmp.name

        with st.spinner("CV wird geparst..."):
            cv_data = parse_cv(cv_path)
            st.session_state.cv_data = cv_data

        ai = AIOptimizer(provider=provider, api_key=api_key)

        with st.spinner("Profil wird optimiert..."):
            st.session_state.optimized_profile = ai.optimize_profile(cv_data, job_posting)

        with st.spinner("Skills werden optimiert..."):
            left, right = ai.optimize_skills(cv_data, job_posting)
            st.session_state.optimized_skills_left = left
            st.session_state.optimized_skills_right = right

        with st.spinner("Anschreiben wird generiert..."):
            st.session_state.cover_letter_text = ai.generate_cover_letter(
                cv_data, job_posting, st.session_state.optimized_profile
            )

        st.session_state.step = 2
        st.session_state.job_posting = job_posting
        st.rerun()

# ============================================================
# SCHRITT 2: Profil Review
# ============================================================
if st.session_state.step >= 2 and st.session_state.cv_data:
    st.divider()
    st.header("Schritt 2: Profil prüfen")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Aktuelles Profil")
        st.info(st.session_state.cv_data["profil"])

    with col2:
        st.subheader("Vorgeschlagenes Profil")
        edited_profile = st.text_area(
            "Profil bearbeiten",
            value=st.session_state.optimized_profile,
            height=150,
            key="profile_editor",
        )

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("✅ Profil bestätigen", type="primary"):
            st.session_state.optimized_profile = edited_profile
            st.session_state.step = 3
            st.rerun()
    with col_btn2:
        if st.button("🔄 Profil neu generieren"):
            if api_key:
                ai = AIOptimizer(provider=provider, api_key=api_key)
                with st.spinner("Neues Profil wird generiert..."):
                    st.session_state.optimized_profile = ai.optimize_profile(
                        st.session_state.cv_data, st.session_state.job_posting
                    )
                st.rerun()

# ============================================================
# SCHRITT 3: Skills Review
# ============================================================
if st.session_state.step >= 3:
    st.divider()
    st.header("Schritt 3: Skills prüfen")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Aktuelle Skills (links)")
        st.info(st.session_state.cv_data["skills_left"])
        st.subheader("Vorschlag (links)")
        edited_skills_left = st.text_area(
            "Skills links bearbeiten",
            value=st.session_state.optimized_skills_left,
            height=200,
            key="skills_left_editor",
        )

    with col2:
        st.subheader("Aktuelle Skills (rechts)")
        st.info(st.session_state.cv_data["skills_right"])
        st.subheader("Vorschlag (rechts)")
        edited_skills_right = st.text_area(
            "Skills rechts bearbeiten",
            value=st.session_state.optimized_skills_right,
            height=200,
            key="skills_right_editor",
        )

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("✅ Skills bestätigen", type="primary"):
            st.session_state.optimized_skills_left = edited_skills_left
            st.session_state.optimized_skills_right = edited_skills_right
            st.session_state.step = 4
            st.rerun()
    with col_btn2:
        if st.button("🔄 Skills neu generieren"):
            if api_key:
                ai = AIOptimizer(provider=provider, api_key=api_key)
                with st.spinner("Neue Skills werden generiert..."):
                    left, right = ai.optimize_skills(
                        st.session_state.cv_data, st.session_state.job_posting
                    )
                    st.session_state.optimized_skills_left = left
                    st.session_state.optimized_skills_right = right
                st.rerun()

# ============================================================
# SCHRITT 4: Anschreiben Review
# ============================================================
if st.session_state.step >= 4:
    st.divider()
    st.header("Schritt 4: Anschreiben prüfen")

    edited_cover_letter = st.text_area(
        "Anschreiben bearbeiten",
        value=st.session_state.cover_letter_text,
        height=400,
        key="cover_letter_editor",
    )

    col_extra1, col_extra2 = st.columns(2)
    with col_extra1:
        company_name = st.text_input("Firmenname (für Anschreiben)", value="")
        job_title = st.text_input("Stellenbezeichnung", value="")
    with col_extra2:
        company_address = st.text_input("Firmenadresse (optional)", value="")

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("✅ Anschreiben bestätigen", type="primary"):
            st.session_state.cover_letter_text = edited_cover_letter
            st.session_state.company_name = company_name
            st.session_state.company_address = company_address
            st.session_state.job_title = job_title
            st.session_state.step = 5
            st.rerun()
    with col_btn2:
        if st.button("🔄 Anschreiben neu generieren"):
            if api_key:
                ai = AIOptimizer(provider=provider, api_key=api_key)
                with st.spinner("Neues Anschreiben wird generiert..."):
                    st.session_state.cover_letter_text = ai.generate_cover_letter(
                        st.session_state.cv_data,
                        st.session_state.job_posting,
                        st.session_state.optimized_profile,
                    )
                st.rerun()

# ============================================================
# SCHRITT 5: Export
# ============================================================
if st.session_state.step >= 5:
    st.divider()
    st.header("Schritt 5: Export")

    # CV generieren
    with st.spinner("Dokumente werden erstellt..."):
        cv_docx = write_optimized_cv(
            profil=st.session_state.optimized_profile,
            skills_left=st.session_state.optimized_skills_left,
            skills_right=st.session_state.optimized_skills_right,
            template_path=TEMPLATE_PATH,
        )

        cover_letter_docx = create_cover_letter_docx(
            letter_body=st.session_state.cover_letter_text,
            applicant_name=st.session_state.cv_data["name"],
            applicant_address=st.session_state.cv_data.get("contact", "").split("·")[2].strip() if len(st.session_state.cv_data.get("contact", "").split("·")) > 2 else "",
            company_name=st.session_state.get("company_name", ""),
            company_address=st.session_state.get("company_address", ""),
            job_title=st.session_state.get("job_title", ""),
        )

    st.success("Dokumente erfolgreich erstellt!")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Lebenslauf")
        st.download_button(
            "📥 CV als Word (.docx)",
            data=cv_docx.getvalue(),
            file_name="Lebenslauf_optimiert.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        try:
            cv_pdf = convert_to_pdf(cv_docx)
            st.download_button(
                "📥 CV als PDF",
                data=cv_pdf.getvalue(),
                file_name="Lebenslauf_optimiert.pdf",
                mime="application/pdf",
            )
        except RuntimeError as e:
            st.warning(f"PDF-Export nicht verfügbar: {e}")

    with col2:
        st.subheader("Anschreiben")
        st.download_button(
            "📥 Anschreiben als Word (.docx)",
            data=cover_letter_docx.getvalue(),
            file_name="Anschreiben.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        try:
            cl_pdf = convert_to_pdf(cover_letter_docx)
            st.download_button(
                "📥 Anschreiben als PDF",
                data=cl_pdf.getvalue(),
                file_name="Anschreiben.pdf",
                mime="application/pdf",
            )
        except RuntimeError as e:
            st.warning(f"PDF-Export nicht verfügbar: {e}")

    st.divider()
    if st.button("🔄 Neue Bewerbung starten"):
        for key in st.session_state:
            del st.session_state[key]
        st.rerun()
