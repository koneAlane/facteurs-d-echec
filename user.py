print("Importation des differents modules python .....")
import streamlit as st
import pandas as pd
from joblib import load
print("Importation des modules reussie !")

# Configuration Streamlit
st.set_page_config(
    page_title="Chance de reussite ?",
    page_icon=":smiley:"
)

print("chargemement du modele")
model = load("random_forest_model.pkl")
print("Modele chargée")

print("Construction de la zone de formulaire")
# Interface utilisateur
st.title( "Prédiction de la décision académique d'un étudiant")

with st.form("Formulaire de chance de reussite"):
    age = st.slider("Âge", 15, 22, 17)
    studytime=st.slider("Temps d'étude",0,50,10)
    failures = st.number_input("Échecs passés", 0, 10, 0)
    higher = st.selectbox("Souhaite suivre des études supérieures ?", ["Oui", "Non"])
    famrel = st.slider("Qualité des relations familiales (1-5)", 1, 5, 4)
    goout = st.slider("Sorties avec des amis (1-5) ex: 1 =>tres faible 5 => tres eleve", 1, 5, 3)
    walc = st.slider("Consommation d'alcool le week-end (1-5)ex: 1 =>Ne consomme pas 5 => tres eleve", 1, 5, 2)
    health = st.slider("État de santé (1-5) ex: 1 =>tres faible 5 => tres eleve", 1, 5, 4)
    absences = st.number_input("Nombre d'absences", 0, 93, 3)
    romantic = st.selectbox("Relation amoureuse ?", ["Oui", "Non"])
    internet = st.selectbox("Accès à Internet ?", ["Oui", "Non"])
    school = st.selectbox("École fréquentée", ["Gabriel Pereira", "Mousinho da Silveira"])
    activities=st.selectbox("Pratiques-tu des activites extra-scolaire ?",["oui","non"])
    freetime=st.slider("Temps libre apres l'ecole (1-5)", 1, 5, 3)
    famsup=st.selectbox("Soutient scolaire familiale?", ["Oui", "Non"])
    submitted = st.form_submit_button("Prédire")
print("Formulaire construit")

print("Recuperation et conversion des entrees du formulaire")
# Mapping des champs catégoriels
def convert_inputs():
    return {
        "age":age,
        "studytime":studytime,
        "failures":failures,
        "higher":1 if higher == "Oui" else 0,
        "famrel":famrel,
        "goout":goout,
        "Walc":walc,
        "health":health,
        "absences":absences,
        "romantic":1 if romantic == "Oui" else 0,
        "internet":1 if internet == "Oui" else 0,
        "school":1 if school == "Gabriel Pereira" else 0,
        "activities":1 if activities=="oui" else 0,
        "freetime":freetime,
        "famsup":1 if famsup=="oui" else 0
    }

print("Valeurs recuperees")
# Traitement & prédiction
if submitted:
    # Création DataFrame Spark
    input_row = convert_inputs()
    inputCols=["age", "studytime","failures","higher","famrel","goout","Walc","health","absences","romantic","internet","school","activities","freetime","famsup"]
    df = pd.DataFrame(input_row, index=[0])
    # Prédiction
    prediction = model.predict(df)[0]
    admis =model.predict_proba(df)[0][1]
    refus=model.predict_proba(df)[0][0]

    # Affichage du résultat
    st.subheader( "Résultat de la prédiction")
    label=f"l'apprenant a une probabilite de reussite de {round(admis*100,2)}%" if prediction == 1 else f"l'apprenant a une probabilite d'echec de {round(refus*100,2)}%"
    st.write(label)
    # Pour un affichage plus lisible
    if prediction == 1:
        st.progress(int(admis*100), text="Probabilité d'admission")  
    else:
         st.progress(int(refus*100), text="Probabilité d'echec")
