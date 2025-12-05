import streamlit as st
import pandas as pd
import re
import plotly.graph_objects as go

# --- CONFIGURATION PAGE ---
st.set_page_config(page_title="Tableau de bord financier", layout="wide")

# --- FONCTION POUR FORMATTER LES NOMBRES AVEC ESPACES ---
def format_number(n):
    return "{: ,.0f}".format(n).replace(",", " ").replace(".", ",")

# --- STYLE CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* Variables de couleurs */
:root {
    --primary-blue: #1e3a8a;
    --accent-green: #10b981;
    --accent-red: #ef4444;
    --light-gray: #f8fafc;
    --medium-gray: #f3f4f6;
    --text-dark: #1e293b;
    --text-medium: #64748b;
}

/* Reset et fond général */
.stApp {
    background: linear-gradient(135deg, #f8fafc 0%, #eff6ff 100%);
}

/* Réduction des marges du header */
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
}

/* Style du titre */
h1 {
    font-family: 'Inter', sans-serif;
    color: var(--text-dark);
    font-weight: 700;
    margin-bottom: 1.5rem !important;
}

/* Cache les éléments Streamlit par défaut */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Style de l'uploader */
.uploadedFile {
    display: none;
}

section[data-testid="stFileUploader"] {
    background-color: white;
    border: 2px dashed #d1d5db;
    border-radius: 0.5rem;
    padding: 1rem 1.5rem;
    transition: all 0.3s ease;
}

section[data-testid="stFileUploader"]:hover {
    border-color: #60a5fa;
    background-color: #eff6ff;
}

section[data-testid="stFileUploader"] label {
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    color: var(--text-dark);
    font-size: 0.9rem;
}

/* Style des messages */
.stSuccess, .stInfo, .stWarning {
    display: none !important;
}

/* Cartes bleues */
.metric-card-blue {
    background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%);
    color: white;
    border-radius: 0.75rem;
    padding: 1.25rem;
    text-align: center;
    margin-bottom: 1rem;
    box-shadow: 0 4px 12px rgba(30, 58, 138, 0.15);
    height: 180px;
    border: 1px solid rgba(255,255,255,0.15);
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

/* Cartes blanches */
.metric-card-white {
    background-color: white;
    color: var(--primary-blue);
    border-radius: 0.75rem;
    padding: 1.25rem;
    text-align: center;
    margin-bottom: 1rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    height: 180px;
    border: 1px solid #e5e7eb;
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.metric-title {
    font-weight: 600;
    font-size: 1rem;
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    font-family: 'Inter', sans-serif;
}

.metric-value {
    font-size: 1.8rem;
    font-weight: 700;
    margin: 0.5rem 0;
    font-family: 'Inter', sans-serif;
}

.metric-sub {
    font-size: 0.85rem;
    color: rgba(255,255,255,0.75);
    margin-bottom: 0.3rem;
}

.metric-sub-white {
    font-size: 0.85rem;
    color: var(--text-medium);
    margin-bottom: 0.3rem;
}

.metric-variation-pos {
    color: #86efac;
    font-weight: 600;
    font-size: 0.95rem;
}

.metric-variation-neg {
    color: #fca5a5;
    font-weight: 600;
    font-size: 0.95rem;
}

.metric-variation-pos-white {
    color: #16a34a;
    font-weight: 600;
    font-size: 0.95rem;
}

.metric-variation-neg-white {
    color: #dc2626;
    font-weight: 600;
    font-size: 0.95rem;
}

/* Style des onglets */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    background-color: transparent;
}

.stTabs [data-baseweb="tab"] {
    background-color: white;
    border-radius: 0.5rem;
    padding: 0.5rem 1rem;
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    border: none;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%);
    color: white !important;
    box-shadow: 0 4px 8px rgba(30, 58, 138, 0.25);
}

/* Marges ajustées */
.first-row-container {
    margin-top: 1.5rem !important;
    margin-bottom: 1.5rem !important;
}

.second-row-container {
    margin-bottom: 2rem !important;
}

/* Style des graphiques */
.graph-section-title {
    font-family: 'Inter', sans-serif;
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--text-dark);
    margin-top: 2rem;
    margin-bottom: 1rem;
}

/* Container pour le header */
.header-container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.5rem;
}
</style>
""", unsafe_allow_html=True)

# --- ICÔNES (en Unicode) ---
ICONS = {
    "Chiffre d'affaires": "💰",
    "Résultat": "📈",
    "Trésorerie": "🏦",
    "Marge brute": "📊",
    "Capacité d'autofinancement": "🔄",
    "Excédent brut d'exploitation": "💼",
    "Seuil de rentabilité": "🎯"
}

# --- FONCTIONS D'EXTRACTION ---
def find_header_row(df, keywords):
    for i, row in df.iterrows():
        row_text = " ".join([str(x) for x in row if pd.notnull(x)])
        if all(re.search(k, row_text, re.IGNORECASE) for k in keywords):
            return i
    return None

def get_column_indices(header_row, keywords):
    col_indices = {}
    for j, val in enumerate(header_row):
        if isinstance(val, str):
            for k in keywords:
                if re.search(k, val, re.IGNORECASE):
                    col_indices[k] = j
    return col_indices

def extract_financial_data(df, keywords):
    header_idx = find_header_row(df, keywords)
    if header_idx is None:
        return {}
    header_row = df.iloc[header_idx]
    cols = get_column_indices(header_row, keywords)
    data = {}
    for i in range(header_idx + 1, len(df)):
        row = df.iloc[i]
        row_text = " ".join(str(x) for x in row if pd.notnull(x)).lower().strip()
        row_text = re.sub(r"\s+", " ", row_text)
        if re.search(r"n.?en.?€", row_text):
            for key, j in cols.items():
                if j < len(row):
                    val = row[j]
                    if pd.notnull(val):
                        data.setdefault(key, {})["N"] = float(str(val).replace(" ", "").replace(",", "."))
        elif re.search(r"n.?-?1.?en.?€", row_text):
            for key, j in cols.items():
                if j < len(row):
                    val = row[j]
                    if pd.notnull(val):
                        data.setdefault(key, {})["N-1"] = float(str(val).replace(" ", "").replace(",", "."))
        elif re.search(r"variation", row_text):
            for key, j in cols.items():
                if j < len(row):
                    val = row[j]
                    if pd.notnull(val):
                        try:
                            data.setdefault(key, {})["var"] = float(str(val).replace("%", "").strip())
                        except:
                            pass
        elif re.search(r"%.?du.?ca", row_text):
            for key, j in cols.items():
                if j < len(row):
                    val = row[j]
                    if pd.notnull(val):
                        try:
                            data.setdefault(key, {})["pct_CA"] = float(str(val).replace("%", "").strip())
                        except:
                            pass
    return data

def extract_charges_externes(df):
    """Extrait les données du TOP 5 des charges externes"""
    charges = {}
    found_section = False
    
    for i in range(len(df)):
        row = df.iloc[i]
        row_text = " ".join([str(x) for x in row if pd.notnull(x)])
        
        # Chercher la section "TOP 5 des charges externes"
        if re.search(r"top.?5.?des.?charges.?externes", row_text, re.IGNORECASE):
            found_section = True
            continue
        
        if found_section:
            # Chercher les lignes de charges (commence par un code à 5 chiffres)
            if re.search(r"^\d{5}", row_text.strip()):
                parts = row_text.split()
                if len(parts) >= 2:
                    # Le code est le premier élément
                    code = parts[0]
                    
                    # Chercher le montant (colonne "Montant en €")
                    for j, val in enumerate(row):
                        if pd.notnull(val) and isinstance(val, (int, float)) and val > 0:
                            montant = float(val)
                            
                            # Le libellé est entre le code et le montant
                            libelle_parts = []
                            for k, cell in enumerate(row):
                                if k > 0 and pd.notnull(cell) and isinstance(cell, str):
                                    if not re.match(r'^\d+', str(cell)):
                                        libelle_parts.append(str(cell))
                            
                            if libelle_parts:
                                libelle = " ".join(libelle_parts).strip()
                                # Nettoyer le libellé du code s'il y est
                                libelle = libelle.replace(code, "").strip()
                                libelle = re.sub(r'-\s*', '', libelle).strip()
                                charges[libelle] = montant
                            break
            
            # Arrêter après avoir trouvé 5 charges ou section vide
            if len(charges) >= 5:
                break
            if row_text.strip() == "" and len(charges) > 0:
                break
    
    return charges

# --- DONNÉES D'EXEMPLE ---
def generate_sample_data():
    return {
        "Chiffre d'affaires": {"N": 1250000, "N-1": 1100000, "var": 13.64},
        "Marge brute": {"N": 562500, "N-1": 500000, "pct_CA": 45},
        "Résultat": {"N": 280000, "N-1": 250000, "var": 12.0},
        "Trésorerie": {"N": 375000, "N-1": 320000, "var": 17.19},
        "Capacité d'autofinancement": {"N": 480000, "N-1": 420000, "var": 14.29},
        "Excédent brut d'exploitation": {"N": 620000, "N-1": 550000, "var": 12.73},
        "Seuil de rentabilité": {"N": 950000}
    }

def generate_sample_charges():
    return {
        "Locations mobilières": 20593.34,
        "Honoraires": 6105.00,
        "Voyages et déplacements": 9869.16,
        "Missions": 16472.63,
        "Réceptions": 13639.32
    }

# --- HEADER AVEC TITRE ET UPLOAD ---
col_title, col_upload = st.columns([3, 1])
with col_title:
    st.title("📊 Tableau de bord financier")
with col_upload:
    uploaded_file = st.file_uploader("", type=["xlsx", "xls"], label_visibility="collapsed")

# --- TRAITEMENT DES DONNÉES ---
if uploaded_file:
    try:
        df = pd.read_excel(uploaded_file, header=None)
        financial_data = extract_financial_data(df, [
            "Chiffre d'affaires", "Marge brute", "Résultat", "Trésorerie",
            "Capacité d'autofinancement", "Excédent brut d'exploitation", "Seuil de rentabilité"
        ])
        charges_externes = extract_charges_externes(df)
        
        if not financial_data:
            financial_data = generate_sample_data()
        if not charges_externes:
            charges_externes = generate_sample_charges()
    except Exception as e:
        st.error(f"Erreur lors de la lecture du fichier: {e}")
        financial_data = generate_sample_data()
        charges_externes = generate_sample_charges()
else:
    financial_data = generate_sample_data()
    charges_externes = generate_sample_charges()

# --- ONGLETS ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📘 Compte de Résultat",
    "📗 Charges externes",
    "📙 Liquidité",
    "📈 Solvabilité"
])

with tab1:
    # --- PREMIÈRE LIGNE : 3 cases bleues ---
    st.markdown('<div class="first-row-container">', unsafe_allow_html=True)
    cols_top = st.columns(3)
    
    top_card_data = [
        ("Chiffre d'affaires", financial_data.get("Chiffre d'affaires", {})),
        ("Résultat", financial_data.get("Résultat", {})),
        ("Trésorerie", financial_data.get("Trésorerie", {})),
    ]
    
    for i, (label, vals) in enumerate(top_card_data):
        with cols_top[i]:
            n = vals.get("N", 0)
            n1 = vals.get("N-1", 0)
            var = vals.get("var", 0)
            var_class = "metric-variation-pos" if var >= 0 else "metric-variation-neg"
            arrow = "↗" if var >= 0 else "↘"
            
            st.markdown(f"""
            <div class="metric-card-blue">
                <div class="metric-title">
                    {ICONS.get(label, "📊")} {label}
                </div>
                <div class="metric-value">{format_number(n)} €</div>
                <div class="metric-sub">N-1 : {format_number(n1)} €</div>
                <div class="{var_class}">{arrow} {var:.1f}%</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # --- DEUXIÈME LIGNE : 4 cases blanches ---
    st.markdown('<div class="second-row-container">', unsafe_allow_html=True)
    cols_bottom = st.columns(4)
    
    bottom_card_data = [
        ("Marge brute", financial_data.get("Marge brute", {})),
        ("Capacité d'autofinancement", financial_data.get("Capacité d'autofinancement", {})),
        ("Excédent brut d'exploitation", financial_data.get("Excédent brut d'exploitation", {})),
        ("Seuil de rentabilité", financial_data.get("Seuil de rentabilité", {})),
    ]
    
    for i, (label, vals) in enumerate(bottom_card_data):
        with cols_bottom[i]:
            n = vals.get("N", 0)
            n1 = vals.get("N-1", 0)
            pct_marge = vals.get("pct_CA", 0)
            
            if label == "Marge brute":
                st.markdown(f"""
                <div class="metric-card-white">
                    <div class="metric-title">
                        {ICONS.get(label, "📊")} {label}
                    </div>
                    <div class="metric-value">{format_number(n)} €</div>
                    <div class="metric-sub-white">{pct_marge:.1f}% du CA</div>
                </div>
                """, unsafe_allow_html=True)
            elif label == "Seuil de rentabilité":
                st.markdown(f"""
                <div class="metric-card-white">
                    <div class="metric-title">
                        {ICONS.get(label, "🎯")} {label}
                    </div>
                    <div class="metric-value">{format_number(n)} €</div>
                    <div style="height: 24px;"></div>
                </div>
                """, unsafe_allow_html=True)
            else:
                var = vals.get("var", 0)
                var_class = "metric-variation-pos-white" if var >= 0 else "metric-variation-neg-white"
                arrow = "↗" if var >= 0 else "↘"
                
                st.markdown(f"""
                <div class="metric-card-white">
                    <div class="metric-title">
                        {ICONS.get(label, "💼")} {label}
                    </div>
                    <div class="metric-value">{format_number(n)} €</div>
                    <div class="metric-sub-white">N-1 : {format_number(n1)} €</div>
                    <div class="{var_class}">{arrow} {var:.1f}%</div>
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # --- GRAPHIQUES COMPARATIFS ---
    st.markdown('<h3 class="graph-section-title">Évolution des indicateurs clés</h3>', unsafe_allow_html=True)
    
    graph_cols = st.columns(3)
    
    with graph_cols[0]:
        ca_data = financial_data.get("Chiffre d'affaires", {})
        fig_ca = go.Figure()
        fig_ca.add_trace(go.Bar(
            x=['N-1', 'N'],
            y=[ca_data.get("N-1", 0), ca_data.get("N", 0)],
            marker_color=['#e5e7eb', '#1e3a8a'],
            text=[f"{format_number(ca_data.get('N-1', 0))}", f"{format_number(ca_data.get('N', 0))}"],
            textposition='inside',
            textfont=dict(size=13, family='Inter', color=['#1e293b', 'white']),
            insidetextanchor='middle'
        ))
        fig_ca.update_layout(
            title=dict(text='Chiffre d\'affaires', font=dict(size=14, family='Inter', color='#1e293b')),
            xaxis=dict(title='', showgrid=False),
            yaxis=dict(title='', showgrid=False, showticklabels=False),
            margin=dict(l=20, r=20, t=40, b=20),
            height=220,
            plot_bgcolor='white',
            paper_bgcolor='white',
            showlegend=False
        )
        st.plotly_chart(fig_ca, use_container_width=True)
    
    with graph_cols[1]:
        res_data = financial_data.get("Résultat", {})
        fig_res = go.Figure()
        fig_res.add_trace(go.Bar(
            x=['N-1', 'N'],
            y=[res_data.get("N-1", 0), res_data.get("N", 0)],
            marker_color=['#e5e7eb', '#1e3a8a'],
            text=[f"{format_number(res_data.get('N-1', 0))}", f"{format_number(res_data.get('N', 0))}"],
            textposition='inside',
            textfont=dict(size=13, family='Inter', color=['#1e293b', 'white']),
            insidetextanchor='middle'
        ))
        fig_res.update_layout(
            title=dict(text='Résultat net', font=dict(size=14, family='Inter', color='#1e293b')),
            xaxis=dict(title='', showgrid=False),
            yaxis=dict(title='', showgrid=False, showticklabels=False),
            margin=dict(l=20, r=20, t=40, b=20),
            height=220,
            plot_bgcolor='white',
            paper_bgcolor='white',
            showlegend=False
        )
        st.plotly_chart(fig_res, use_container_width=True)
    
    with graph_cols[2]:
        ebe_data = financial_data.get("Excédent brut d'exploitation", {})
        fig_ebe = go.Figure()
        fig_ebe.add_trace(go.Bar(
            x=['N-1', 'N'],
            y=[ebe_data.get("N-1", 0), ebe_data.get("N", 0)],
            marker_color=['#e5e7eb', '#1e3a8a'],
            text=[f"{format_number(ebe_data.get('N-1', 0))}", f"{format_number(ebe_data.get('N', 0))}"],
            textposition='inside',
            textfont=dict(size=13, family='Inter', color=['#1e293b', 'white']),
            insidetextanchor='middle'
        ))
        fig_ebe.update_layout(
            title=dict(text='Excédent brut d\'exploitation', font=dict(size=14, family='Inter', color='#1e293b')),
            xaxis=dict(title='', showgrid=False),
            yaxis=dict(title='', showgrid=False, showticklabels=False),
            margin=dict(l=20, r=20, t=40, b=20),
            height=220,
            plot_bgcolor='white',
            paper_bgcolor='white',
            showlegend=False
        )
        st.plotly_chart(fig_ebe, use_container_width=True)

with tab2:
    st.markdown('<h3 class="graph-section-title">TOP 5 des charges externes</h3>', unsafe_allow_html=True)
    
    if charges_externes:
        # Trier les charges par montant décroissant
        sorted_charges = dict(sorted(charges_externes.items(), key=lambda x: x[1], reverse=True))
        
        labels = list(sorted_charges.keys())
        values = list(sorted_charges.values())
        
        # Inverser l'ordre pour l'affichage (du plus grand en haut au plus petit en bas)
        labels_reversed = labels[::-1]
        values_reversed = values[::-1]
        
        # Créer le graphique horizontal
        fig_charges = go.Figure()
        
        fig_charges.add_trace(go.Bar(
            y=labels_reversed,
            x=values_reversed,
            orientation='h',
            marker=dict(
                color='#1e3a8a',
                line=dict(color='#1e40af', width=1)
            ),
            text=[f"{format_number(v)} €" for v in values_reversed],
            textposition='inside',
            textfont=dict(size=14, family='Inter', color='white'),
            insidetextanchor='middle'
        ))
        
        fig_charges.update_layout(
            xaxis=dict(
                title='',
                showgrid=True,
                gridcolor='#f3f4f6',
                showticklabels=False
            ),
            yaxis=dict(
                title='',
                showgrid=False,
                tickfont=dict(size=14, family='Inter', color='#1e293b')
            ),
            margin=dict(l=220, r=80, t=20, b=40),
            height=450,
            plot_bgcolor='white',
            paper_bgcolor='white',
            showlegend=False
        )
        
        st.plotly_chart(fig_charges, use_container_width=True)
        
        # Afficher le total
        total_charges = sum(values)
        st.markdown(f"""
        <div style="background-color: white; border-radius: 0.75rem; padding: 1.5rem; 
                    box-shadow: 0 2px 8px rgba(0,0,0,0.08); margin-top: 1.5rem; text-align: center;">
            <div style="font-size: 1rem; color: #64748b; margin-bottom: 0.5rem; font-family: 'Inter', sans-serif;">
                Total des charges externes
            </div>
            <div style="font-size: 2rem; font-weight: 700; color: #1e3a8a; font-family: 'Inter', sans-serif;">
                {format_number(total_charges)} €
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Aucune donnée de charges externes trouvée dans le fichier")

with tab3:
    st.markdown("### Liquidité")
    st.info("Section en développement - Affichera les ratios de liquidité")

with tab4:
    st.markdown("### Solvabilité")
    st.info("Section en développement - Affichera les ratios de solvabilité")