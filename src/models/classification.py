import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix, ConfusionMatrixDisplay
from sklearn.tree import export_graphviz
from sklearn.multioutput import MultiOutputClassifier
from sklearn.ensemble import RandomForestClassifier
import lightgbm as lgb
from catboost import CatBoostClassifier

def classification(db, classificador, pred):
    # Removendo as linhas que apresentam dados faltantes nas variáveis-alvo
    db_dropna_y = db.dropna(subset=['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF',
                                    'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR', 'AG_FORCA', 
                                    'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE', 'AG_ENVEN', 'AG_FOGO', 'AG_AMEACA', 
                                    'AG_OUTROS'])

    X = db_dropna_y.iloc[:, db_dropna_y.columns.get_indexer(['NU_ANO', 'SG_UF_NOT', 'NU_IDADE_N', 'CS_SEXO',
                                                             'CS_GESTANT', 'CS_RACA', 'CS_ESCOL_N', 'SIT_CONJUG', 
                                                             'DEF_TRANS', 'DEF_FISICA', 'DEF_MENTAL', 'DEF_VISUAL', 
                                                             'DEF_AUDITI', 'DEF_OUT', 'TRAN_MENT', 'TRAN_COMP', 
                                                             'ORIENT_SEX',  'IDENT_GEN', 'ID_OCUPA_N'])] 
                                                        
    # y = db_dropna_y.iloc[:, db_dropna_y.columns.get_indexer(['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 
    #                                                          'VIOL_SEXU', 'VIOL_TRAF', 'VIOL_FINAN', 'VIOL_NEGLI', 
    #                                                          'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR', 'AG_FORCA', 
    #                                                          'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE', 
    #                                                          'AG_ENVEN', 'AG_FOGO', 'AG_AMEACA', 'AG_OUTROS'])]
    y = db_dropna_y.iloc[:, db_dropna_y.columns.get_indexer([pred])]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
  
    sc = StandardScaler()
    sc.set_output(transform="pandas")
    sc.fit(X)
    X_train = sc.transform(X_train)
    X_test = sc.transform(X_test)

    if classificador == 'LGBM':
        classifier = MultiOutputClassifier(lgb.LGBMClassifier(objective='multiclass', n_estimators=200, learning_rate=0.05))
    if classificador == 'CAT':
        classifier = MultiOutputClassifier(CatBoostClassifier(iterations=300, learning_rate=0.2, l2_leaf_reg=2))
    if classificador == 'RF':
        classifier = RandomForestClassifier(n_estimators=100, criterion='entropy',  random_state=0, verbose=2)
    classifier.fit(X_train, y_train)

    # if classificador == 'RF':
    #     # print(list(classifier.classes_))
    #     arvores = []
    #     for i in range(100):
    #         arvores.append(classifier.estimators_[i].get_depth())
    #         # print(f'Árvore[{i}]{classifier.estimators_[i].get_depth()}')
    #     # print(f'Max_Árvore{max(arvores)}')
    #     tree = classifier.estimators_[0]
    #     dot_data = export_graphviz(
    #         tree, out_file=None, feature_names=X_train.columns, class_names=['Sim', 'Não', 'Ignorado'],
    #         max_depth=3, filled=True, special_characters=True
    #     )
    #     st.graphviz_chart(dot_data, width='content')

    if len(classifier.predict(X_test).shape) ==  3:
        y_pred = classifier.predict(X_test).squeeze()
    else:
        y_pred = classifier.predict(X_test)

    # Accuracy Score
    AS = accuracy_score(y_test, y_pred)
    print(f'Accuracy_{pred}: {(AS*100):.4f} %')

    # Precision Score
    AS = precision_score(y_test, y_pred, labels=[1, 2, 9] , average='macro')
    print(f'Prescision_{pred}: {AS}')

    # Recall Score
    AS = recall_score(y_test, y_pred, labels=[1, 2, 9] , average='macro')
    print(f'Recall_{pred}: {AS}')

    # F1 Score
    AS = f1_score(y_test, y_pred, labels=[1, 2, 9] , average='macro')
    print(f'F1_{pred}: {AS}')

    with st.expander('Métricas'):
        fig, ax = plt.subplots()
        cm = confusion_matrix(y_test, y_pred)
        disp = ConfusionMatrixDisplay(cm, display_labels=['Sim', 'Não', 'Ignorado'])
        disp.plot(ax=ax)
        plt.title(pred)
        ax.text(
                -0.3, -0.18,
                "Fonte: SINAN/DATASUS • Unidade: Registros", 
                transform=ax.transAxes,
                fontsize=9,
                color="#666666",
                ha="left",
                va="top"
            )
        st.pyplot(fig)
        plt.close(fig)

        st.dataframe(pd.DataFrame(classification_report(y_test, y_pred, zero_division=0, output_dict=True)), 
                    hide_index=False, width='stretch')
    with st.expander('Prova de Previsão'):
        colunas = st.columns([1.5, 2, 1])
        with colunas[1]:
            st.subheader('Amostra utilizada')
        X_prova = pd.DataFrame({'NU_ANO': 2026, 'SG_UF_NOT': 35, 'NU_IDADE_N': 55,
                                'CS_SEXO': 1, 'CS_GESTANT': 6.0, 'CS_RACA': 1.0,
                                'CS_ESCOL_N': 7.0, 'SIT_CONJUG': 1.0, 'DEF_TRANS': 2.0,
                                'DEF_FISICA': 2.0, 'DEF_MENTAL': 2.0, 'DEF_VISUAL': 2.0,
                                'DEF_AUDITI': 2.0, 'DEF_OUT': 2.0, 'TRAN_MENT': 2.0,
                                'TRAN_COMP': 2.0, 'ORIENT_SEX': 2.0, 'IDENT_GEN': 2,
                                'ID_OCUPA_N': np.nan}, index=[0])
        st.dataframe(X_prova, hide_index=True, width='stretch')

        if len(classifier.predict(X_prova).shape) ==  3:
            y_pred_prova = classifier.predict(X_prova).squeeze()
        else:
            y_pred_prova = classifier.predict(X_prova)

        if classificador == 'RF':
            y_pred_proba_prova = classifier.predict_proba(X_prova).squeeze()
        else: 
            y_pred_proba_prova = classifier.predict_proba(X_prova)[0].tolist()[0]
        
        lista = [f'{y_pred_proba_prova[i]*100:.2f} %' for i, ix in enumerate(list(y_pred_proba_prova))]

        show_prova = pd.DataFrame({'Resultado': y_pred_prova.item(), 'Probabilidade_1': lista[0],
                                'Probabilidade_2': lista[1], 'Probabilidade_9': lista[2]},
                                index=[0])
        print(y_pred_prova)
        print(lista)
        
        col_esquerda, col_centro, col_direita = st.columns([1.85, 2, 1])
        with col_centro:
            st.subheader('Previsão')
        st.dataframe(show_prova, hide_index=True, width='stretch')