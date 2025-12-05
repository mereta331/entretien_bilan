import pandas as pd

def _get_value(df: pd.DataFrame, keyword: str) -> float:
    """Recherche une ligne contenant un mot clé et renvoie la valeur 2024-2025"""
    row = df[df["Postes"].astype(str).str.contains(keyword, case=False, na=False)]
    if not row.empty:
        val = row.iloc[0, 1]
        return float(val) if isinstance(val, (int, float)) else 0.0
    return 0.0

def extract_kpis_compte_resultat(df: pd.DataFrame):
    """Extrait les principaux KPI du compte de résultat"""
    def get_value_year(keyword, year_col):
        row = df[df["Postes"].astype(str).str.contains(keyword, case=False, na=False)]
        if not row.empty:
            val = row.iloc[0][year_col]
            return float(val) if isinstance(val, (int, float)) else 0.0
        return 0.0

    CA_current = get_value_year("Montant net du chiffre d’affaires", "2024-2025")
    CA_previous = get_value_year("Montant net du chiffre d’affaires", "2023-2024")
    resultat_net = get_value_year("Résultat de l’exercice", "2024-2025")

    ca_variation = ((CA_current - CA_previous) / CA_previous * 100) if CA_previous else 0

    return {
        "Chiffre d'affaires": CA_current,
        "Chiffre d'affaires variation (%)": ca_variation,
        "Résultat net": resultat_net
    }

def extract_kpis_bilan(df: pd.DataFrame):
    """Extrait les KPI principaux du Bilan Actif"""
    def get_net_value(keyword):
        row = df[df["Postes"].astype(str).str.contains(keyword, case=False, na=False)]
        if not row.empty:
            return float(row.iloc[0]["Net 2024-2025"])
        return 0.0

    tresorerie = get_net_value("Disponibilités")

    return {
        "Trésorerie": tresorerie
    }

def extract_kpis_capacite_autofinancement(df: pd.DataFrame):
    """Extrait les KPI principaux de la Capacité d'autofinancement"""
    def get_value(keyword):
        row = df[df["Postes"].astype(str).str.contains(keyword, case=False, na=False)]
        if not row.empty:
            val = row.iloc[0, 1]  # Assuming column 1 is the value
            return float(val) if isinstance(val, (int, float)) else 0.0
        return 0.0

    capacite_autofinancement = get_value("Capacité d'autofinancement")
    ebe = get_value("Excédent brut d'exploitation")
    amortissements = get_value("Amortissements")

    return {
        "Capacité d'autofinancement": capacite_autofinancement,
        "Excédent brut d'exploitation": ebe,
        "Amortissements": amortissements
    }

def extract_kpis_soldes_intermediaires(df: pd.DataFrame):
    """Extrait les KPI principaux des Soldes intermédiaires de gestion"""
    def get_value(keyword):
        row = df[df["Postes"].astype(str).str.contains(keyword, case=False, na=False)]
        if not row.empty:
            val = row.iloc[0]["2024-2025"]  # Column 1 is "2024-2025"
            return float(val) if isinstance(val, (int, float)) else 0.0
        return 0.0

    resultat_exploitation = get_value("Résultat d'exploitation")

    return {
        "Résultat d'exploitation": resultat_exploitation
    }
