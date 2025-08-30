import pandas as pd
import numpy as np
import matplotlib.pyplot as plt 
import streamlit as st
import plotly.express as px
import plotly.subplots as sp

def page_accueil():
    st.title("Accueil")
    st.title("Tableau de bord : Analyse des performances academiques")
    st.write("Bienvenue sur la plateforme d'analyse des performances academiques des apprenants !")
    st.image("images/image1.jpeg")

def page_donnees(spark,data,data_pd):
    st.title("Visualisation des donnees")
    print("chargement de la dataset sur streamlit")
    #Affichage de la dataset
    if st.checkbox('Afficher les donnees'):
        st.dataframe(data_pd)
    print("chargement effectue !")
    #Analyse des admis par colonne
    cols=data.columns[:10]
    option=st.selectbox("choisissez une variable pour voir son impact sur les performances academiques",cols)
    #Graphique dynamique : Scatterplot
    fig=px.scatter(data_pd,x='decision',y=option,color='decision',
               title=f'Influence de la colonne {option} sur la decision finale',
               hover_data=['sex','internet','activities',"famsize","absences"])
    st.plotly_chart(fig)

    #Visualisation des statistiques des differents ecoles presentes dans la dataset
    print("Visualisation des statistiques des etablissements de la dataset")
    st.subheader("Statistiques des differentes ecoles de notre dataset")
    ecoles=["Gabriel Pereira","Mousinho da Silveira"]
    nbr_f1=spark.sql("select count(*) as count from vue where sex=1 and school=1")
    nbr_m1=spark.sql("select count(*) as count from vue where sex=0 and school=1")
    nbr_t1=spark.sql("select count(*) as count from vue where school=1")
    nbr_a1=spark.sql("select count(*) as count from vue where decision=1 and school=1")
    nbr_e1=spark.sql("select count(*) as count from vue where decision=0 and school=1")
    nbr_f2=spark.sql("select count(*) as count from vue where sex=1 and school=0")
    nbr_m2=spark.sql("select count(*) as count from vue where sex=0 and school=0")
    nbr_t2=spark.sql("select count(*) as count from vue where school=0")
    nbr_a2=spark.sql("select count(*) as count from vue where decision=1 and school=0")
    nbr_e2=spark.sql("select count(*) as count from vue where decision=0 and school=0")
    nbr_f=[np.array(nbr_f1.select("count").rdd.collect()[0]),np.array(nbr_f2.select("count").rdd.collect()[0])]
    nbr_m=[np.array(nbr_m1.select("count").rdd.collect()[0]),np.array(nbr_m2.select("count").rdd.collect()[0])]
    nbr_a=[np.array(nbr_a1.select("count").rdd.collect()[0]),np.array(nbr_a2.select("count").rdd.collect()[0])]
    nbr_e=[np.array(nbr_e1.select("count").rdd.collect()[0]),np.array(nbr_e2.select("count").rdd.collect()[0])]
    pa=[round((nbr_a[0]/(nbr_m[0]+nbr_f[0]))[0]*100,2),round((nbr_a[1]/(nbr_m[1]+nbr_f[1]))[0]*100,2)]
    pe=[round((nbr_e[0]/(nbr_m[0]+nbr_f[0]))[0]*100,2),round((nbr_e[1]/(nbr_m[1]+nbr_f[1]))[0]*100,2)]
    stats=pd.DataFrame({"ecoles":ecoles,"nombre de garcons":nbr_m,"nombre de filles":nbr_f,"Nombre d'admis":nbr_a,"Nombre d'echec":nbr_e,"Pourcentage d'admis %":pa,"Pourcentage d'echec %":pe})
    st.dataframe(stats)
    print("Visualisation terminee")

    #Correlation entre les differentes variables
    print("Visualisation du niveau de relation entre les differentes donnees")
    st.subheader("Correlation entre les differentes variables")
    cols=data.columns
    corr=data_pd[cols].corr()
    fig3=px.imshow(corr,text_auto=True,aspect="auto",title="Matrice de correlation")
    st.plotly_chart(fig3)
    print("Graphe charge")

    st.write("A la suite de l'analyse de ces donnees, les variables retenues comme features sont:")
    features=["age", "studytime","failures","higher","famrel","goout","Walc","health","absences","romantic","internet","school","traveltime","freetime","famsup"]
    caracs=[text for text in features]
    st.write(caracs)
    st.write("La variable de decision de la performance est la variable: decision")


def page_visualisation(data,d_pd,spark):
    st.title("Visualisation des differentes donnees")
    option=st.selectbox("Choisissez sur quel plan vous souhaitez Visualisez les donnees",["Plan personnel","Plan sociale","Plan scolaire"])
    if option == "Plan personnel":

        print("Visualisation des performances en fonction du genre")
        admis=d_pd[["sex","decision"]][d_pd["decision"]==1]
        refus=d_pd[["sex","decision"]][d_pd["decision"]==0]
        a=np.unique(admis["sex"],return_counts=True)
        r=np.unique(refus["sex"],return_counts=True)
        stats={"fille admise":a[1][0],"garcon admis":a[1][1],"fille en echec":r[1][0],"garcon en echec":r[1][1]}
        cles=[a for a in stats.keys()]
        values=[a for a in stats.values()]
        st.subheader("Influence du genre sur les performances academiques")
        donnees=pd.DataFrame({"cles":cles,"valeur":values})
        # Création de la figure
        fig=px.pie(donnees, names='cles', values='valeur',hole=0,)
        # Affichage avec Streamlit
        st.plotly_chart(fig)
        print("Graphe charge")
        st.markdown(f"<section class='genre'>Notre dataset contient au total {a[1][1]+r[1][1]} apprenants de sexe masculin et {a[1][0]+r[1][0]} apprenants de sexe feminin </section>",unsafe_allow_html=True)

        #Boxplot de reason
        print("Visualisation des performances en fonction de la raison du choix d'ecole")
        admis=spark.sql("select reason,count(*) as count from vue where decision=1 group by reason")
        refus=spark.sql("select reason,count(*) as count from vue where decision=0 group by reason")

        raisons={0:"proximité du domicile",1:"réputation de l'école",2:"préférence pour les cours",3:"autres"}
        raisons1=np.array(admis.select("reason").rdd.collect())
        r1=[raisons[a[0]] for a in raisons1]
        a1=np.array(admis.select("count").rdd.collect())
        a1=[str(a[0]) for a in a1]
        raisons2=np.array(refus.select("reason").rdd.collect())
        r2=[raisons[a[0]] for a in raisons2]
        a2=np.array(refus.select("count").rdd.collect())
        a2=[str(a[0]) for a in a2]

        st.subheader("Influence de la raison du choix d'ecole sur les performances academiques")
        d1=pd.DataFrame({"legends":r1,"valeur":a1})
        d2=pd.DataFrame({"legends":r2,"valeur":a2})
        # Création de la figure
        fig1=px.pie(d1, names='legends', values='valeur',hole=0,)
        fig2=px.pie(d2, names='legends', values='valeur',hole=0,)
        # Affichage avec Streamlit
        st.plotly_chart(fig1)
        st.plotly_chart(fig2)
        print("Graphe charge")

        #Boxplot de la famsup
        print("Visualisation des performances en fonction du soutient educatif familiale ")
        st.subheader("Influence du soutient scolaire familiale sur les performances academiques")
        admis_w=d_pd["famsup"][(d_pd["decision"]==1) & (d_pd["famsup"]==1)]
        admis_s=d_pd["famsup"][(d_pd["decision"]==1) & (d_pd["famsup"]==0)]
        refus_w=d_pd["famsup"][(d_pd["decision"]==0) & (d_pd["famsup"]==1)]
        refus_s=d_pd["famsup"][(d_pd["decision"]==0) & (d_pd["famsup"]==0)]
        stats=pd.DataFrame({'labels':["admis avec famsup","admis sans famsup","refuse avec famsup","refuse sans famsup"],'valeurs':[admis_w.count(),admis_s.count(),refus_w.count(),refus_s.count()]})
        fig2=px.histogram(stats,x='labels',y='valeurs',color='valeurs',labels={"labels":"Nombre d'etudiants","valeurs":"categories"})
        fig2.update_layout(yaxis_title="Nombre d'apprenants",xaxis_title="Categories")
        st.plotly_chart(fig2)
        print("Graphe charge")

        #Boxplot de higher
        print("Visualisation des performances en fonction d'un souhait de poursuivre des etudes superieurs ")
        st.subheader("Influence des performances en fonction de la poursuite des etudes superieurs")
        admis_w=d_pd["higher"][(d_pd["decision"]==1) & (d_pd["higher"]==1)]
        admis_s=d_pd["higher"][(d_pd["decision"]==1) & (d_pd["higher"]==0)]
        refus_w=d_pd["higher"][(d_pd["decision"]==0) & (d_pd["higher"]==1)]
        refus_s=d_pd["higher"][(d_pd["decision"]==0) & (d_pd["higher"]==0)]
        stats=pd.DataFrame({'labels':["admis avec higher","admis sans higher","refuse avec higher","refuse sans higher"],'valeurs':[admis_w.count(),admis_s.count(),refus_w.count(),refus_s.count()]})
        fig2=px.histogram(stats,x='labels',y='valeurs',color='valeurs',labels={"labels":"Nombre d'etudiants","valeurs":"categories"})
        fig2.update_layout(yaxis_title="Nombre d'apprenants",xaxis_title="Categories")
        st.plotly_chart(fig2)
        print("Graphe charge")

        #Visualisation de l'impact de l'age sur nos donnees
        print("Visualisation des performances academiques en fonction de la relation familiale")
        st.subheader("Visualisation de l'impact de la famille sur les performances academiques")
        result1=spark.sql("select famrel,count(*) as count from vue where decision=1 group by famrel")
        result2=spark.sql("select famrel,count(*) as count from vue where decision=0 group by famrel")
        age1=np.array(result1.select("famrel").rdd.collect())
        age1=[str(a[0]) for a in age1]
        age2=np.array(result2.select("famrel").rdd.collect())
        age2=[str(a[0]) for a in age2]
        count1=np.array(result1.select("count").rdd.collect())
        count2=np.array(result2.select("count").rdd.collect())
        count1=[a[0] for a in count1]
        count2=[a[0] for a in count2]
        data1=pd.DataFrame({"legends":age1,"valeurs":count1})
        data2=pd.DataFrame({"legends":age2,"valeurs":count2})
        fig=sp.make_subplots(rows=1,cols=2)
        fig1=px.histogram(data1,"legends","valeurs",nbins=10,title="Histogramme des admis en fonction du niveau de la relation familiale",color_discrete_sequence=['lightblue'])
        fig2=px.histogram(data2,"legends","valeurs",nbins=10,title="Histogramme des echecs en fonction du niveau de la relation familiale",color_discrete_sequence=['tomato'])
        fig.add_trace(fig1.data[0],row=1,col=1)
        fig.add_trace(fig2.data[0],row=1,col=2)
        fig.update_layout(xaxis_title="Niveau de la relation familiale",yaxis_title="Nombre d'apprenants",margin=dict(l=20,r=20,t=30,b=50),width=1500,height=500)
        st.plotly_chart(fig)
        print("Graphe charge")

        print("Visualisation des performances en fonction de la taille de la famille")
        admis=d_pd[["famsize","decision"]][d_pd["decision"]==1]
        refus=d_pd[["famsize","decision"]][d_pd["decision"]==0]
        a=np.unique(admis["famsize"],return_counts=True)
        r=np.unique(refus["famsize"],return_counts=True)
        stats={"admis avec famille <= 3":a[1][0],"admis avec famille > 3":a[1][1],"echec avec famille <= 3":r[1][0],"refus avec famille > 3":r[1][1]}
        cles=[a for a in stats.keys()]
        values=[a for a in stats.values()]
        st.subheader("Influence de la taille de la famille sur les performances academiques")
        donnees=pd.DataFrame({"cles":cles,"valeur":values})
        # Création de la figure
        fig=px.pie(donnees, names='cles', values='valeur',hole=0,)
        # Affichage avec Streamlit
        st.plotly_chart(fig)
        print("Graphe charge")

        #Boxplot de la Pstatus
        print("Visualisation des performances en fonction du soutient educatif familiale ")
        st.subheader("Influence du soutient scolaire familiale sur les performances academiques")
        admis_w=d_pd["Pstatus"][(d_pd["decision"]==1) & (d_pd["Pstatus"]==1)]
        admis_s=d_pd["Pstatus"][(d_pd["decision"]==1) & (d_pd["Pstatus"]==0)]
        refus_w=d_pd["Pstatus"][(d_pd["decision"]==0) & (d_pd["Pstatus"]==1)]
        refus_s=d_pd["Pstatus"][(d_pd["decision"]==0) & (d_pd["Pstatus"]==0)]
        stats=pd.DataFrame({'labels':["admis avec famille couple","admis avec famille separee","refuse avec famille en couple","refuse avec famille separee"],'valeurs':[admis_w.count(),admis_s.count(),refus_w.count(),refus_s.count()]})
        fig2=px.histogram(stats,x='labels',y='valeurs',color='valeurs',labels={"labels":"Nombre d'etudiants","valeurs":"categories"})
        fig2.update_layout(yaxis_title="Nombre d'apprenants",xaxis_title="Categories")
        st.plotly_chart(fig2)
        print("Graphe charge")


    elif option =="Plan sociale":
        #Boxplot acces Internet
        print("Visualisation des performances en fonction de la disponibilite d'internet")
        st.subheader("Influence de l'acces a Internet sur les performances academiques")
        admis_w=d_pd["internet"][(d_pd["decision"]==1) & (d_pd["internet"]==1)]
        admis_s=d_pd["internet"][(d_pd["decision"]==1) & (d_pd["internet"]==0)]
        refus_w=d_pd["internet"][(d_pd["decision"]==0) & (d_pd["internet"]==1)]
        refus_s=d_pd["internet"][(d_pd["decision"]==0) & (d_pd["internet"]==0)]
        stats=pd.DataFrame({'labels':["admis avec internet","admis sans internet","refuse avec internet","refuse sans internet"],
                            'valeurs':[admis_w.count(),admis_s.count(),refus_w.count(),refus_s.count()]})
        fig2=px.histogram(stats,x='labels',y='valeurs',color='valeurs',labels={"labels":"Nombre d'etudiants","valeurs":"categories"})
        fig2.update_layout(yaxis_title="Nombre d'apprenants",xaxis_title="Categories")
        st.plotly_chart(fig2)
        print("Graphe charge")


        #Boxplot de romantic
        print("Visualisation des performances en fonction de la relation amoureuse ")
        st.subheader("Influence des performances en fonction de la relation amoureuse")
        admis_w=d_pd["romantic"][(d_pd["decision"]==1) & (d_pd["romantic"]==1)]
        admis_s=d_pd["romantic"][(d_pd["decision"]==1) & (d_pd["romantic"]==0)]
        refus_w=d_pd["romantic"][(d_pd["decision"]==0) & (d_pd["romantic"]==1)]
        refus_s=d_pd["romantic"][(d_pd["decision"]==0) & (d_pd["romantic"]==0)]
        stats=pd.DataFrame({'labels':["admis en couple","admis celibataire","refuse en couple","refuse celibataire"],'valeurs':[admis_w.count(),admis_s.count(),refus_w.count(),refus_s.count()]})
        fig2=px.histogram(stats,x='labels',y='valeurs',color='valeurs',labels={"labels":"Nombre d'etudiants","valeurs":"categories"})
        fig2.update_layout(yaxis_title="Nombre d'apprenants",xaxis_title="Categories")
        st.plotly_chart(fig2)

        #Visualisation de l'impact de l'age sur nos donnees
        print("Visualisation des performances academiques en fonction de l'age")
        st.subheader("Visualisation de l'impact de l'age sur les performances academiques")
        result1=spark.sql("select age,count(*) as count from vue where decision=1 group by age")
        result2=spark.sql("select age,count(*) as count from vue where decision=0 group by age")
        age1=np.array(result1.select("age").rdd.collect())
        age1=[str(a[0]) for a in age1]
        age2=np.array(result2.select("age").rdd.collect())
        age2=[str(a[0]) for a in age2]
        st.markdown(f"<section class='age'><div>Age Min: 15 ans</div><div>Age Max: 22 ans</div></section>",unsafe_allow_html=True)
        count1=np.array(result1.select("count").rdd.collect())
        count2=np.array(result2.select("count").rdd.collect())
        count1=[a[0] for a in count1]
        count2=[a[0] for a in count2]
        data1=pd.DataFrame({"legends":age1,"valeurs":count1})
        data2=pd.DataFrame({"legends":age2,"valeurs":count2})
        fig=sp.make_subplots(rows=2,cols=1)
        fig1=px.histogram(data1,"legends","valeurs",nbins=10,title="Histogramme des admis en fonction de l'age",color_discrete_sequence=['lightblue'])
        fig2=px.histogram(data2,"legends","valeurs",nbins=10,title="Histogramme des echecs en fonction de l'age",color_discrete_sequence=['tomato'])
        fig.add_trace(fig1.data[0],row=1,col=1)
        fig.add_trace(fig2.data[0],row=2,col=1)
        fig.update_layout(xaxis_title="Age",yaxis_title="Nombre d'apprenants",margin=dict(l=20,r=20,t=30,b=50),width=1500,height=800)
        st.plotly_chart(fig)
        print("Graphe charge")

        st.subheader("Quel est l'impact des relations amoureuses dans les resultats academiques d'un apprenant ?")
        result1=spark.sql("select romantic,count(*) as count from vue where decision=1 group by romantic order by romantic asc")
        result2=spark.sql("select romantic,count(*) as count from vue where decision=0 group by romantic order by romantic asc")
        count1=np.array(result1.select("count").rdd.collect())
        count2=np.array(result2.select("count").rdd.collect())
        count1=[a[0] for a in count1]
        count2=[a[0] for a in count2]
        st.markdown(f"<section class='romantic'><div class='bleu'> Dans notre dataset, on a au total {count1[1]} apprenants qui entretiennent des relations amoureuses qui sont admis et {count1[0]} qui n'entretiennent aucune relation amoureuse et sont admis.</div><div class='rouge'>Par contre, nous avons {count2[1]} apprenants qui entretiennent une relation amoureuse ayant echoué et {count2[0]} qui n'entretiennent aucune mais ont echoué également. </div></section>  ",unsafe_allow_html=True)



    elif option =="Plan scolaire": 

        print("Visualisation des performances academique en fonction du temps d'etude")
        st.subheader("Influence du temps d'etude sur les performances academiques")
        req1=spark.sql("select ROUND(studytime,0) as study,count(*) as count from vue where decision=1 group by ROUND(studytime,0) order by count")
        req2=spark.sql("select ROUND(studytime,0) as study,count(*) as count from vue where decision=0 group by ROUND(studytime,0) order by count")
        heure=sorted(np.array(req1.select("study").rdd.collect()))
        heure=[str(a[0]) for a in heure]
        ch1=np.array(req1.select("count").rdd.collect())
        ch2=np.array(req2.select("count").rdd.collect())
        ch1=[float(a[0]) for a in ch1]
        ch2=[float(a[0]) for a in ch2]
        data1=pd.DataFrame({"legends":heure,"valeurs":ch1})
        data2=pd.DataFrame({"legends":heure,"valeurs":ch2})
        figures=sp.make_subplots(rows=1,cols=1)
        fig5=px.scatter(data1,"legends","valeurs",title="Etudiants ayant reussi",labels={"legends": "Heures d’étude", "valeurs": "Nombre d’apprenants"},template="plotly_white",color_discrete_sequence=["blue"])
        fig6=px.scatter(data2,"legends","valeurs",title="Etudiants ayant reussi",labels={"legends": "Heures d’étude", "valeurs": "Nombre d’apprenants"},template="plotly_white",color_discrete_sequence=["tomato"])
        figures.add_trace(fig5.data[0],row=1,col=1)
        figures.add_trace(fig6.data[0],row=1,col=1)
        figures.update_layout(xaxis_title="Heure d'etudes",yaxis_title="Nombre d'apprenants")
        st.plotly_chart(figures)
        print("Graphe charge")
        fig=plt.figure(figsize=(12,6))
        plt.plot(heure,ch1,color="blue")
        plt.plot(heure,ch2,color="red")
        plt.tight_layout()
        st.pyplot(fig)

        #Visualisation des performances academiques en fonction des heures d'absences
        st.subheader("Impact des heures d'absences sur les performances academiques")
        reussite=spark.sql("select absences,count(*) as count from vue where decision=1 group by absences order by absences asc")
        echec=spark.sql("select absences,count(*) as count from vue where decision=0 group by absences order by absences asc")
        r_tab=np.array(reussite.select("count").rdd.collect())
        e_tab=np.array(echec.select("count").rdd.collect())
        l_tab1=np.array(echec.select("absences").rdd.collect())
        l_tab2=np.array(reussite.select("absences").rdd.collect())
        label1=[str(a[0]) for a in l_tab1]
        label2=[str(a[0]) for a in l_tab2]
        r_h=[a[0] for a in r_tab]
        e_h=[a[0] for a in e_tab]
        frame1=pd.DataFrame({"labels":label1,"valeurs":e_h})
        frame2=pd.DataFrame({"labels":label2,"valeurs":r_h})
        fig=sp.make_subplots(rows=2,cols=1)
        fig1=px.histogram(frame1,"labels","valeurs",nbins=10,color_discrete_sequence=['pink'],labels={"labels":"Heures d'ansences","valeurs":"nombre d'apprenants"})
        fig2=px.histogram(frame2,"labels","valeurs",nbins=10,color_discrete_sequence=['blue'])
        fig.add_trace(fig1.data[0],row=1,col=1)
        fig.add_trace(fig2.data[0],row=2,col=1)
        fig.update_layout(xaxis_title="Heure d'absences (en H)",yaxis_title="Nombre de reussite/echec",margin=dict(l=20,r=20,t=30,b=50),width=2000,height=600)
        st.plotly_chart(fig)
        print("Graphe charge")

        #Boxplot soutient academique
        print("Visualisation des performances en fonction du soutient educatif supplementaire ")
        st.subheader("Influence du soutient scolaire supplementaire sur les performances academiques")
        admis_w=d_pd["schoolsup"][(d_pd["decision"]==1) & (d_pd["schoolsup"]==1)]
        admis_s=d_pd["schoolsup"][(d_pd["decision"]==1) & (d_pd["schoolsup"]==0)]
        refus_w=d_pd["schoolsup"][(d_pd["decision"]==0) & (d_pd["schoolsup"]==1)]
        refus_s=d_pd["schoolsup"][(d_pd["decision"]==0) & (d_pd["schoolsup"]==0)]
        stats=pd.DataFrame({'labels':["admis avec schoolsup","admis sans schoolsup","refuse avec schoolsup","refuse sans schoolsup"],'valeurs':[admis_w.count(),admis_s.count(),refus_w.count(),refus_s.count()]})
        fig2=px.histogram(stats,x='labels',y='valeurs',color='valeurs',labels={"labels":"Nombre d'etudiants","valeurs":"categories"})
        fig2.update_layout(yaxis_title="Nombre d'apprenants",xaxis_title="Categories")
        st.plotly_chart(fig2)
        print("Graphe charge")

        #Boxplot de paid
        print("Visualisation des performances en fonction de cours suplementaire payant pour une matiere specifique ")
        st.subheader("Influence des cours suplementaire payant pour une matiere specifique")
        admis_w=d_pd["paid"][(d_pd["decision"]==1) & (d_pd["paid"]==1)]
        admis_s=d_pd["paid"][(d_pd["decision"]==1) & (d_pd["paid"]==0)]
        refus_w=d_pd["paid"][(d_pd["decision"]==0) & (d_pd["paid"]==1)]
        refus_s=d_pd["paid"][(d_pd["decision"]==0) & (d_pd["paid"]==0)]
        stats=pd.DataFrame({'labels':["admis avec paid","admis sans paid","refuse avec paid","refuse sans paid"],'valeurs':[admis_w.count(),admis_s.count(),refus_w.count(),refus_s.count()]})
        fig2=px.histogram(stats,x='labels',y='valeurs',color='valeurs',labels={"labels":"Nombre d'etudiants","valeurs":"categories"})
        fig2.update_layout(yaxis_title="Nombre d'apprenants",xaxis_title="Categories")
        st.plotly_chart(fig2)
        print("Graphe charge")

        print("Visualisation des performances academique en fonction du temps pour aller a l'ecole")
        st.subheader("Influence du temps pour aller a l'ecole sur les performances academiques")
        req1=spark.sql("select ROUND(traveltime,0) as study,count(*) as count from vue where decision=1 group by ROUND(traveltime,0) order by count")
        req2=spark.sql("select ROUND(traveltime,0) as study,count(*) as count from vue where decision=0 group by ROUND(traveltime,0) order by count")
        heure=sorted(np.array(req1.select("study").rdd.collect()))
        heure=[str(a[0]) for a in heure]
        ch1=np.array(req1.select("count").rdd.collect())
        ch2=np.array(req2.select("count").rdd.collect())
        ch1=[float(a[0]) for a in ch1]
        ch2=[float(a[0]) for a in ch2]
        data1=pd.DataFrame({"legends":heure,"valeurs":ch1})
        data2=pd.DataFrame({"legends":heure,"valeurs":ch2})
        figures=sp.make_subplots(rows=1,cols=1)
        fig5=px.scatter(data1,"legends","valeurs",title="Etudiants ayant reussi",labels={"legends": "temps de deplacement", "valeurs": "Nombre d’apprenants"},template="plotly_white",color_discrete_sequence=["blue"])
        fig6=px.scatter(data2,"legends","valeurs",title="Etudiants ayant reussi",labels={"legends": "temps de deplacement", "valeurs": "Nombre d’apprenants"},template="plotly_white",color_discrete_sequence=["tomato"])
        figures.add_trace(fig5.data[0],row=1,col=1)
        figures.add_trace(fig6.data[0],row=1,col=1)
        figures.update_layout(xaxis_title="temps de deplacement",yaxis_title="Nombre d'apprenants")
        st.plotly_chart(figures)
        print("Graphe charge")
        fig=plt.figure(figsize=(12,6))
        plt.plot(heure,ch1,color="blue")
        plt.plot(heure,ch2,color="red")
        plt.tight_layout()
        st.pyplot(fig)

        #Boxplot de activities
        print("Visualisation des performances en fonction de la pratique des activites extra-scolaire ou pas ")
        st.subheader("Influence des performances en fonction d'une activite extra-scolaire")
        admis_w=d_pd["activities"][(d_pd["decision"]==1) & (d_pd["activities"]==1)]
        admis_s=d_pd["activities"][(d_pd["decision"]==1) & (d_pd["activities"]==0)]
        refus_w=d_pd["activities"][(d_pd["decision"]==0) & (d_pd["activities"]==1)]
        refus_s=d_pd["activities"][(d_pd["decision"]==0) & (d_pd["activities"]==0)]
        stats=pd.DataFrame({'labels':["admis avec activities","admis sans activities","refuse avec activities","refuse sans activities"],'valeurs':[admis_w.count(),admis_s.count(),refus_w.count(),refus_s.count()]})
        fig2=px.histogram(stats,x='labels',y='valeurs',color='valeurs',labels={"labels":"Nombre d'etudiants","valeurs":"categories"})
        fig2.update_layout(yaxis_title="Nombre d'apprenants",xaxis_title="Categories")
        st.plotly_chart(fig2)
        print("Graphe charge")

        print("Visualisation des performances academique en fonction des absences cumulees")
        st.subheader("Influence des absences cumulees sur les performances academiques")
        req1=spark.sql("select ROUND(absences,0) as study,count(*) as count from vue where decision=1 group by ROUND(absences) order by count")
        req2=spark.sql("select ROUND(absences,0) as study,count(*) as count from vue where decision=0 group by ROUND(absences,0) order by count")
        heure1=sorted(np.array(req1.select("study").rdd.collect()))
        heure1=[str(a[0]) for a in heure1]
        heure2=sorted(np.array(req2.select("study").rdd.collect()))
        heure2=[str(a[0]) for a in heure2]
        ch1=np.array(req1.select("count").rdd.collect())
        ch2=np.array(req2.select("count").rdd.collect())
        ch1=[float(a[0]) for a in ch1]
        ch2=[float(a[0]) for a in ch2]
        data1=pd.DataFrame({"legends":heure1,"valeurs":ch1})
        data2=pd.DataFrame({"legends":heure2,"valeurs":ch2})
        figures=sp.make_subplots(rows=1,cols=1)
        fig5=px.scatter(data1,"legends","valeurs",title="Etudiants ayant reussi",labels={"legends": "Heures d’étude", "valeurs": "Nombre d’apprenants"},template="plotly_white",color_discrete_sequence=["blue"])
        fig6=px.scatter(data2,"legends","valeurs",title="Etudiants ayant reussi",labels={"legends": "Heures d’étude", "valeurs": "Nombre d’apprenants"},template="plotly_white",color_discrete_sequence=["tomato"])
        figures.add_trace(fig5.data[0],row=1,col=1)
        figures.add_trace(fig6.data[0],row=1,col=1)
        figures.update_layout(xaxis_title="Heure d'absences (en H)",yaxis_title="Nombre d'apprenants")
        st.plotly_chart(figures)
        print("Graphe charge")
    




def page_usemodel(st,pd):
        print("Importation des differents modules python .....")
        
        from joblib import load
        print("Importation des modules reussie !")


        print("chargemement du modele")
        model = load("random_forest_model.pkl")
        print("Modele chargée")

        print("Construction de la zone de formulaire")
        #Interface utilisateur
        st.title("🎓 Prédiction de la décision académique d'un étudiant")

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
        #Mapping des champs catégoriels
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
        #Traitement & prédiction
        if submitted:
            #Création DataFrame Spark
            input_row = convert_inputs()
            inputCols=["age", "studytime","failures","higher","famrel","goout","Walc","health","absences","romantic","internet","school","activities","freetime","famsup"]
            df = pd.DataFrame(input_row, index=[0])
            #Prédiction
            prediction = model.predict(df)[0]
            admis =model.predict_proba(df)[0][1]
            refus=model.predict_proba(df)[0][0]

            #Affichage du résultat
            st.subheader("📊 Résultat de la prédiction")
            label=f"l'apprenant a une probabilite de reussite de {round(admis*100,2)}%" if prediction == 1 else f"l'apprenant a une probabilite d'echec de {round(refus*100,2)}%"
            st.write(label)
            #Pour un affichage plus lisible
            if prediction == 1:
                st.progress(int(admis*100), text="Probabilité d'admission")  
            else:
                st.progress(int(refus*100), text="Probabilité d'echec")


# def page_usemodel(st,pd):
#     print("Importation des differents modules python .....")
#     from joblib import load
#     print("Importation des modules reussie !")

#     print("chargemement du modele")
#     model = load("random_forest_model.pkl")
#     print("Modele chargée")

#     print("Construction de la zone de formulaire")
#     #Interface utilisateur
#     st.title( Prédiction de la décision académique d'un étudiant")

#     with st.form("Formulaire de chance de reussite"):
#         age = st.slider("Âge", 15, 22, 17)
#         studytime = st.selectbox("Temps d'étude (1 = très peu, 4 = beaucoup)", [1, 2, 3, 4])
#         failures = st.number_input("Échecs passés", 0, 10, 0)
#         higher = st.selectbox("Souhaite suivre des études supérieures ?", ["Oui", "Non"])
#         famrel = st.slider("Qualité des relations familiales (1-5)", 1, 5, 4)
#         goout = st.slider("Sorties avec des amis (1-5)", 1, 5, 3)
#         walc = st.slider("Consommation d'alcool le week-end (1-5)", 1, 5, 2)
#         health = st.slider("État de santé (1-5)", 1, 5, 4)
#         absences = st.number_input("Nombre d'absences", 0, 100, 3)
#         romantic = st.selectbox("Relation amoureuse ?", ["Oui", "Non"])
#         internet = st.selectbox("Accès à Internet ?", ["Oui", "Non"])
#         school = st.selectbox("École fréquentée", ["Gabriel Pereira", "Mousinho da Silveira"])
#         submitted = st.form_submit_button("Prédire")
#     print("Formulaire construit")

#     print("Recuperation et conversion des entrees du formulaire")
#     # Mapping des champs catégoriels
#     def convert_inputs():
#         return {
#             "age":age,
#             "studytime":studytime,
#             "failures":failures,
#             "higher":1 if higher == "Oui" else 0,
#             "famrel":famrel,
#             "goout":goout,
#             "Walc":walc,
#             "health":health,
#             "absences":absences,
#             "romantic":1 if romantic == "Oui" else 0,
#             "internet":1 if internet == "Oui" else 0,
#             "school":1 if school == "Gabriel Pereira" else 0
#         }

#     print("Valeurs recuperees")
#     # Traitement & prédiction
#     if submitted:
#         # Création DataFrame Spark
#         input_row = convert_inputs()
#         inputCols=["age", "studytime", "failures", "higher", "famrel", "goout","Walc", "health", "absences", "romantic", "internet", "school"]
#         df = pd.DataFrame(input_row, index=[0])
#         # Prédiction
#         prediction = model.predict(df)[0]
#         admis =model.predict_proba(df)[0][1]
#         refus=model.predict_proba(df)[0][0]

#         # Affichage du résultat
#         st.subheader( Résultat de la prédiction")
#         label=f"l'apprenant a reussi avec une probabilite de {round(admis*100,2)}%" if prediction == 1 else f"l'apprenant a echoue avec une probabilite de {round(refus*100,2)}%"
#         st.write(label)
#         # Pour un affichage plus lisible
#         if prediction == 1:
#             st.progress(int(admis*100), text="Probabilité d'admission")  
#         else:
#             st.progress(int(refus*100), text="Probabilité d'echec")
