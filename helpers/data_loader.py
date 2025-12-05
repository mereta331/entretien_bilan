import pandas as pd
import streamlit as st

def load_excel_file(path):
    """Charge un fichier Excel et le retourne en DataFrame"""
    try:
        if isinstance(path, tuple):
            # Handle files with specific sheet names
            file_path, sheet_name = path
            df = pd.read_excel(file_path, sheet_name=sheet_name)
        else:
            df = pd.read_excel(path)
        df.columns = df.columns.str.strip()
        df = df.fillna(0)
        return df
    except Exception as e:
        st.error(f"Erreur lors du chargement du fichier : {e}")
        return None
