import streamlit as st
from google import genai
from google.genai import types
import datetime
import pypdf
from docx import Document # Pour le Word
from fpdf import FPDF # Pour le PDF

# --- CONFIGURATION ---
st.set_page_config(page_title="SOC Commander", page_icon="🛡️", layout="wide")

# --- FONCTION 1 : LIRE UN PDF (ENTRÉE) ---
def extract_text_from_pdf(file):
    try:
        pdf_reader = pypdf.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        return f"Erreur de lecture PDF : {e}"

# --- FONCTION 2 : GÉNÉRER UN WORD (SORTIE) ---
def create_docx(content, filename):
    doc = Document()
    doc.add_heading('Rapport SOC Commander', 0)
    doc.add_paragraph(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")
    doc.add_paragraph("-" * 50)
    
    # On nettoie un peu le markdown pour que ça passe mieux dans Word
    clean_content = content.replace("**", "").replace("#", "") 
    doc.add_paragraph(clean_content)
    
    doc.save(filename)
    return filename

# --- FONCTION 3 : GÉNÉRER UN PDF (SORTIE) ---
def create_pdf(content, filename):
    class PDF(FPDF):
        def header(self):
            self.set_font('Arial', 'B', 12)
            self.cell(0, 10, 'SOC Commander - Rapport d\'Audit', 0, 1, 'C')

    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Astuce pour gérer les accents français basiques en PDF standard
    # (Note: Pour un support parfait des emojis/symboles, Word est mieux)
    clean_content = content.replace("’", "'").replace("–", "-")
    
    # On écrit ligne par ligne
    for line in clean_content.split('\n'):
        try:
            # Encodage latin-1 pour les accents français
            pdf.multi_cell(0, 10, line.encode('latin-1', 'replace').decode('latin-1'))
        except:
            pdf.multi_cell(0, 10, line) # Fallback
            
    pdf.output(filename)
    return filename

# --- FONCTION D'ANALYSE IA ---
def analyze_with_gemini(api_key, content):
    client = genai.Client(api_key=api_key)
    modeles = ["gemini-2.5-flash", "gemini-exp-1206", "gemini-2.0-flash-exp", "gemini-1.5-flash-8b"]
    
    instructions = """
    Tu es le SOC Commander. Analyse ce document.
    Fais un rapport clair sans trop de mise en forme complexe (évite les tableaux markdown).
    Structure :
    1. SYNTHÈSE GLOBALE
    2. ANALYSE DES RISQUES
    3. RECOMMANDATIONS
    """
    
    my_bar = st.progress(0, text="Démarrage de l'IA...")

    for i, model_name in enumerate(modeles):
        try:
            percent = int((i / len(modeles)) * 100)
            my_bar.progress(percent + 10, text=f"Modèle actif : {model_name}...")
            
            response = client.models.generate_content(
                model=model_name,
                contents=f"Analyse :\n\n{content}",
                config=types.GenerateContentConfig(system_instruction=instructions, temperature=0.2)
            )
            my_bar.progress(100, text="Terminé !")
            return response.text, model_name
        except Exception:
            continue
    return None, None

# --- INTERFACE GRAPHIQUE ---
st.title("🛡️ SOC Commander Pro")
st.markdown("Analysez vos logs/PDF et exportez le rapport en **Word** ou **PDF**.")

with st.sidebar:
    st.header("🔐 Configuration")
    api_key = st.text_input("Clé API Google :", type="password")

uploaded_file = st.file_uploader("Déposez votre fichier ici", type=['txt', 'log', 'pdf', 'php'])

if uploaded_file is not None:
    # Lecture du fichier
    if "pdf" in uploaded_file.type:
        string_data = extract_text_from_pdf(uploaded_file)
        st.info("📄 PDF chargé.")
    else:
        string_data = uploaded_file.getvalue().decode("utf-8")
        st.info("📄 Fichier texte chargé.")

    # Bouton d'action
    if st.button("Lancer l'Analyse", type="primary"):
        if not api_key:
            st.error("Clé API manquante.")
        else:
            with st.spinner('Rédaction du rapport en cours...'):
                resultat, modele = analyze_with_gemini(api_key, string_data)
                
                if resultat:
                    st.success(f"Analyse terminée par {modele}")
                    
                    # On affiche le texte
                    st.markdown("### Aperçu du Rapport")
                    st.markdown(resultat)
                    st.divider()
                    
                    # --- ZONE D'EXPORTATION ---
                    st.header("📥 Télécharger le rapport")
                    col1, col2 = st.columns(2)
                    
                    # Génération des noms de fichiers
                    ts = datetime.datetime.now().strftime("%Y-%m-%d_%Hh%M")
                    
                    # BOUTON 1 : WORD (Le plus robuste)
                    docx_file = f"Rapport_{ts}.docx"
                    create_docx(resultat, docx_file)
                    with open(docx_file, "rb") as f:
                        col1.download_button("🟦 Télécharger en Word (.docx)", f, docx_file)
                    
                    # BOUTON 2 : PDF (Le classique)
                    pdf_file = f"Rapport_{ts}.pdf"
                    create_pdf(resultat, pdf_file)
                    with open(pdf_file, "rb") as f:
                        col2.download_button("🟥 Télécharger en PDF (.pdf)", f, pdf_file)
                        
                else:
                    st.error("Service indisponible.")