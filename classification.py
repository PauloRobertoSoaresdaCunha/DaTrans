from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np
import streamlit as st
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt
from load_data import load_data_prev
import pandas as pd

def classification(db, classificador, pred):
    # db_prev = load_data_prev()
    # Removendo as linhas que apresentam dados faltantes nas variáveis-alvo
    db_dropna_y = db.dropna(subset=['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF',
                                    'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR', 'AG_FORCA', 
                                    'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE', 'AG_ENVEN', 'AG_FOGO', 'AG_AMEACA', 
                                    'AG_OUTROS'])
    # print(db_dropna_y)

    X = db_dropna_y.iloc[:, db_dropna_y.columns.get_indexer(['NU_ANO', 'SG_UF_NOT', 'NU_IDADE_N', 'CS_SEXO', # ID_MUNICIP
                                                             'CS_GESTANT', 'CS_RACA', 'CS_ESCOL_N', 'SIT_CONJUG', 
                                                             'DEF_TRANS', 'DEF_FISICA', 'DEF_MENTAL', 'DEF_VISUAL', 
                                                             'DEF_AUDITI', 'DEF_OUT', 'TRAN_MENT', 'TRAN_COMP', 
                                                             'ORIENT_SEX',  'IDENT_GEN', 'ID_OCUPA_N'])] 
    # pd.set_option('display.max_columns', None)
    # print(X)
                                                        
    # y = db_dropna_y.iloc[:, db_dropna_y.columns.get_indexer(['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 
    #                                                          'VIOL_SEXU', 'VIOL_TRAF', 'VIOL_FINAN', 'VIOL_NEGLI', 
    #                                                          'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR', 'AG_FORCA', 
    #                                                          'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE', 
    #                                                          'AG_ENVEN', 'AG_FOGO', 'AG_AMEACA', 'AG_OUTROS'])]
    y = db_dropna_y.iloc[:, db_dropna_y.columns.get_indexer([pred])]
    # print(X)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
    # print(print(y_train.groupby(by='VIOL_FISIC', as_index=False)['VIOL_FISIC'].value_counts()))

    # sc = StandardScaler()
    # sc.fit(X)
    # X_train = sc.fit_transform(X_train)
    # X_test = sc.fit_transform(X_test)
    from sklearn.compose import ColumnTransformer
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    # print(y_train.isna().sum())

    # ct = ColumnTransformer(transformers=[('encoder', 
    #                                       OneHotEncoder(sparse_output=False, handle_unknown='ignore'), 
    #                                       ['SG_UF_NOT', 'CS_SEXO','CS_GESTANT', 
    #                                        'CS_RACA', 'CS_ESCOL_N', 'SIT_CONJUG', 'DEF_TRANS', 'DEF_FISICA', 
    #                                        'DEF_MENTAL', 'DEF_VISUAL', 'DEF_AUDITI',  'DEF_OUT', 'ORIENT_SEX',
    #                                        'IDENT_GEN']),
    #                                      ('scaler', 
    #                                       StandardScaler(), 
    #                                       ['NU_ANO', 'NU_IDADE_N'])
    #                                     ], 
    #                        )

    # ct.set_output(transform="pandas")
    # ct.fit(X)
    # X_train = ct.transform(X_train)
    # X_test = ct.transform(X_test)

    from sklearn.preprocessing import StandardScaler
    sc = StandardScaler()
    sc.set_output(transform="pandas")
    sc.fit(X)
    X_train = sc.fit_transform(X_train)
    X_test = sc.fit_transform(X_test)
    # print(X_train)

    # Random Forest 
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.ensemble import RandomForestClassifier
    import lightgbm as lgb
    from catboost import CatBoostClassifier
    from sklearn.tree import export_graphviz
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
    # print(y_test)
    # print(pd.DataFrame(y_pred))
    # print(pd.concat([pd.DataFrame(y_pred), y_test.reset_index(drop=True)], axis=1))

    # y_pred_proba = classifier.predict_proba(X_test)
    # lista = []
    # for i in range(y_pred.shape[0]):
    #     lista.append(y_pred_proba[1][i][0])
    # print(np.average(lista))

    # Confusion Matrix
    # for i, name in enumerate(y_test.columns):
    #     fig, ax = plt.subplots()
    #     print(name)
    #     cm = confusion_matrix(y_test[name], y_pred[:, i])
    #     disp = ConfusionMatrixDisplay(cm, display_labels=['Sim', 'Não', 'Ignorado'])
    #     disp.plot(ax=ax)
    #     plt.title(name)
    #     st.pyplot(fig)
    #     plt.close(fig)
        # plt.show()

    # Accuracy Score
    from sklearn.metrics import accuracy_score
    AS_TOT = []
    # for i, name in enumerate(y_test.columns):
    #     AS = accuracy_score(y_test[name], y_pred[:, i])
    #     AS_TOT.append(AS*100)
    #     print(f'{name}: {(AS*100):.4f} %')
    # print(f'AS_TOT: {(sum(AS_TOT)/len(AS_TOT)):.4f} %')
    AS = accuracy_score(y_test, y_pred)
    AS_TOT.append(AS*100)
    print(f'Accuracy_{pred}: {(AS*100):.4f} %')

    # Precision Score
    from sklearn.metrics import precision_score
    AS_TOT = []
    # for i, name in enumerate(y_test.columns):
    #     AS = accuracy_score(y_test[name], y_pred[:, i])
    #     AS_TOT.append(AS*100)
    #     print(f'{name}: {(AS*100):.4f} %')
    # print(f'AS_TOT: {(sum(AS_TOT)/len(AS_TOT)):.4f} %')
    AS = precision_score(y_test, y_pred, labels=[1, 2, 9] , average='macro')
    AS_TOT.append(AS*100)
    print(f'Prescision_{pred}: {AS}')

    # Recall Score
    from sklearn.metrics import recall_score
    AS_TOT = []
    # for i, name in enumerate(y_test.columns):
    #     AS = accuracy_score(y_test[name], y_pred[:, i])
    #     AS_TOT.append(AS*100)
    #     print(f'{name}: {(AS*100):.4f} %')
    # print(f'AS_TOT: {(sum(AS_TOT)/len(AS_TOT)):.4f} %')
    AS = recall_score(y_test, y_pred, labels=[1, 2, 9] , average='macro')
    AS_TOT.append(AS*100)
    print(f'Recall_{pred}: {AS}')

    # F1 Score
    from sklearn.metrics import f1_score, classification_report
    AS_TOT = []
    # for i, name in enumerate(y_test.columns):
    #     AS = accuracy_score(y_test[name], y_pred[:, i])
    #     AS_TOT.append(AS*100)
    #     print(f'{name}: {(AS*100):.4f} %')
    # print(f'AS_TOT: {(sum(AS_TOT)/len(AS_TOT)):.4f} %')
    AS = f1_score(y_test, y_pred, labels=[1, 2, 9] , average='macro')
    # AS_TOT.append(AS*100)
    print(f'F1_{pred}: {AS}')

    # print(classification_report(y_test, y_pred, zero_division=0, output_dict=True))

    with st.expander('Métricas'):
        fig, ax = plt.subplots()
        # print(name)
        cm = confusion_matrix(y_test, y_pred)
        disp = ConfusionMatrixDisplay(cm, display_labels=['Sim', 'Não', 'Ignorado'])
        disp.plot(ax=ax)
        plt.title(pred)
        st.pyplot(fig)
        plt.close(fig)

        st.dataframe(pd.DataFrame(classification_report(y_test, y_pred, zero_division=0, output_dict=True)), 
                    hide_index=False, width='stretch')
    with st.expander('Prova de Previsão'):
        colunas = st.columns([1.5, 2, 1])
        with colunas[1]:
            st.subheader('Amostra utilizada')
        X_prova = pd.DataFrame({'NU_ANO': 2026, 'SG_UF_NOT': 21, 'NU_IDADE_N': 22,
                                'CS_SEXO': 1, 'CS_GESTANT': 6.0, 'CS_RACA': 1.0,
                                'CS_ESCOL_N': 7.0, 'SIT_CONJUG': 1.0, 'DEF_TRANS': 2.0,
                                'DEF_FISICA': 2.0, 'DEF_MENTAL': 2.0, 'DEF_VISUAL': 2.0,
                                'DEF_AUDITI': 2.0, 'DEF_OUT': 2.0, 'TRAN_MENT': 2.0,
                                'TRAN_COMP': 2.0, 'ORIENT_SEX': 2.0, 'IDENT_GEN': 2,
                                'ID_OCUPA_N': np.nan}, index=[0])
        st.dataframe(X_prova, hide_index=True, width='stretch')
        # print(X_prova)

        if len(classifier.predict(X_test).shape) ==  3:
            y_pred_prova = classifier.predict(X_prova).squeeze()

        else:
            y_pred_prova = classifier.predict(X_prova)

        if len(classifier.predict(X_test).shape) ==  3:
            y_pred_prova = classifier.predict(X_prova).squeeze()

        y_pred_proba_prova = classifier.predict_proba(X_prova).squeeze()

        print(y_pred_prova)
        print(y_pred_proba_prova)
        lista = [f'{y_pred_proba_prova[i]*100} %' for i, ix in enumerate(list(y_pred_proba_prova))]
        # for i, ix in enumerate(list(y_pred_proba_prova)):
        #     y_pred_proba_prova[i] = f'{y_pred_proba_prova[i]*100} %'
        #     print(y_pred_proba_prova[i])
        #     # print(i)
        print(lista)
        show_prova = pd.DataFrame({'Resultado': y_pred_prova, 'Probabilidade_1': lista[0],
                                'Probabilidade_2': lista[1], 'Probabilidade_9': lista[2]},
                                index=[0])
        colunas2 = st.columns([1.85, 2, 1])
        with colunas2[1]:
            st.subheader('Previsão')
        st.dataframe(show_prova, hide_index=True, width='stretch')

    # AS = accuracy_score(y_test, y_pred)
    # AS_TOT.append(AS*100)
    # print(f'VIOL_FISIC: {(AS*100):.4f} %')
    # from sklearn.model_selection import GridSearchCV, KFold
    # max_depth = []
    # for i in range(59):
    #     max_depth.append(i)
    # print(max_depth)
    # cv_strategy = KFold(n_splits=5, shuffle=True, random_state=0)
    # clf = GridSearchCV(RandomForestClassifier(),{
    #     'n_estimators':[100], 
    #     'criterion':['entropy'],  
    #     'random_state':[0],
    #     'max_depth': [21, 59]
    # }, cv = cv_strategy, scoring='accuracy', verbose=2)
    # clf.fit(X_train, y_train)

    # a = pd.DataFrame(clf.cv_results_)
    # # print(a)
    # pd.set_option('display.max_colwidth', None) 
    # pd.set_option('display.max_columns', None)
    # # print(a['params'])
    # print(a[['params', 'mean_test_score']].sort_values(by='mean_test_score'))

    # db_val = db_prev.reset_index(drop=True)\
    #       .dropna(subset=['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF',
    #                         'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR'])\
    #       .loc[0]

    # X_val = db_val.loc[['NU_ANO', 'SG_UF_NOT','NU_IDADE_N',
    #                     'CS_SEXO', 'CS_GESTANT', 'CS_RACA', 'CS_ESCOL_N',
    #                     'SIT_CONJUG', 'DEF_TRANS', 'DEF_FISICA', 'DEF_MENTAL',
    #                     'DEF_VISUAL', 'DEF_AUDITI', 'DEF_OUT', 'ORIENT_SEX', 'IDENT_GEN']]
    # y_val = db_val.loc[['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 
    #                                          'VIOL_SEXU', 'VIOL_TRAF', 'VIOL_FINAN', 'VIOL_NEGLI', 
    #                                          'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR']]

    # # print(y_val)
    # # print(list(X_val.index))
    # X_val = pd.DataFrame(X_val).transpose()

    # X_val = ct.transform(X_val)

    # y_pred_proba = classifier.predict_proba(X_val)
    # # lista = []
    # # for i in range(y_pred.shape[0]):
    # #     lista.append(y_pred_proba[1][i][0])
    # # # print(np.average(lista))
    # print(y_pred_proba)
    # print(y_pred_proba[0])
    # print(y_pred_proba[0][0])
    # print(len(y_pred_proba))