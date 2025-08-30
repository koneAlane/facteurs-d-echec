import streamlit as st

# Configuration Streamlit
st.set_page_config(
    page_title="Analyse des performances academiques",
    page_icon=":smiley:",
    #layout="wide"
)

# Importation des modules (une seule fois)
import pandas as pd
from pyspark.sql import SparkSession
from style import styleText
from pages import page_accueil, page_donnees, page_visualisation, page_usemodel

styleText()

#  Chargement de Spark et Dataset une seule fois
if 'spark' not in st.session_state:
    print("Création de la session Spark et chargement du dataset...")
    st.session_state.spark = SparkSession.builder.appName("Analyse des performances academiques").getOrCreate()
    st.session_state.data = st.session_state.spark.read.csv("students_numeric.csv", header=True, inferSchema=True)
    st.session_state.data.createOrReplaceTempView("vue")
    st.session_state.data_pd = st.session_state.data.toPandas()
    print("Dataset chargé avec succès !")
else:
    print("Dataset déjà chargé.")

# Récupération des données depuis la session
spark = st.session_state.spark
data = st.session_state.data
data_pd = st.session_state.data_pd

# Onglets
tab1, tab2, tab3, tab4 = st.tabs(["Accueil", "Données", "Visualisation", "Test du modèle"])

with tab1:
    page_accueil()

with tab2:
    page_donnees(spark, data, data_pd)

with tab3:
    page_visualisation(data, data_pd, spark)

with tab4:
    page_usemodel(st, pd)
