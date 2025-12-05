import streamlit as st
import plotly.express as px
import pandas as pd

def show_kpis(kpis: dict):
    """Affiche les indicateurs clés sous forme de métriques"""
    st.subheader("📈 Indicateurs clés")
    cols = st.columns(3)
    keys = list(kpis.keys())
    for i, col in enumerate(cols):
        if i * 2 < len(keys):
            col.metric(keys[i * 2], f"{kpis[keys[i * 2]]:,.0f} €")
        if (i * 2 + 1) < len(keys):
            col.metric(keys[i * 2 + 1], f"{kpis[keys[i * 2 + 1]]:,.2f} %")

def plot_charges(df: pd.DataFrame):
    """Top 10 des charges principales"""
    charges = df[df["Postes"].astype(str).str.contains("charges", case=False, na=False)]
    charges = charges[["Postes", "2024-2025"]].sort_values(by="2024-2025", ascending=False).head(10)

    fig = px.bar(
        charges,
        x="2024-2025",
        y="Postes",
        orientation="h",
        color="2024-2025",
        color_continuous_scale="Reds",
        title="Top 10 des charges principales"
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_comparison(df: pd.DataFrame):
    """Comparaison des principaux agrégats entre 2024-2025 et 2023-2024"""
    subset = df[df["Postes"].isin([
        "Montant net du chiffre d’affaires",
        "Total charges d’exploitation (II)",
        "Résultat d’exploitation (I - II)",
        "Résultat courant avant impôt (I - II + III - IV + V - VI)",
        "Résultat de l’exercice"
    ])]
    if not subset.empty:
        fig = px.bar(
            subset,
            x="Postes",
            y=["2024-2025", "2023-2024"],
            barmode="group",
            title="Évolution des principaux agrégats financiers"
        )
        st.plotly_chart(fig, use_container_width=True)
