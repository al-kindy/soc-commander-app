# SOC Commander

Application d'aide à l'investigation SOC : Threat Intelligence et IA générative.

## Fonctionnalités
- Analyse via les API VirusTotal, AbuseIPDB et Shodan, avec score de réputation
- Recommandations de réponse aux incidents avec Google Gemini
- Chatbot pédagogique en cybersécurité
- Rapports PDF, Word et audio
- Interface en français, anglais et wolof

## Technologies
Python, Streamlit, API REST, python-docx, ReportLab, gTTS

## Lancement
pip install -r requirements.txt
streamlit run app_soc.py

Des clés API personnelles sont nécessaires. Ne les publiez jamais.
