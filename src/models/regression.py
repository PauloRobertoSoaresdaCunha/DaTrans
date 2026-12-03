import json
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score, root_mean_squared_error

def regression(db, db_prev, cat='NU_ANO', filtro_cat=None, filtro_local=None, modelo='HGBR'):
    with open('C:/Users/paulo/Downloads/DaTrans/data/json/estados.json', 'r') as file:
        data = json.load(file)
        for i in data:
            if filtro_local == data[i]['sigla']:
                filtro_local = int(i)

    db_teste = db.groupby(by=['SG_UF_NOT', 'IDENT_GEN'], as_index=False,)[['NU_ANO', cat]].value_counts()
    db_val = db_prev.groupby(by=['SG_UF_NOT', 'IDENT_GEN'], as_index=False)[['NU_ANO',  cat]].value_counts()
    
    X, y = [db_teste.iloc[:, :-1], db_teste.iloc[:, -1]]

    # Divisão entre os dados de treino, teste e validação
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
    X_val, y_val = [db_val.iloc[:, :-1], db_val.iloc[:, -1]]

    sc = StandardScaler()
    # sc.set_output(transform="pandas")
    sc.fit(X)
    X_train = sc.transform(X_train)
    X_test = sc.transform(X_test)
    X_val = sc.transform(X_val)

    if modelo == 'HGBR':
        regressor = HistGradientBoostingRegressor(loss='poisson', learning_rate=0.2, random_state=0)
    if modelo == 'KNN':
        regressor = KNeighborsRegressor(n_neighbors=3)
    if modelo == 'MLP':
        regressor = MLPRegressor(loss='poisson', learning_rate='adaptive', solver='sgd', random_state=0)
    regressor.fit(X_train, y_train)

    if len(regressor.predict(X_test).shape) ==  3:
        y_pred = regressor.predict(X_test).squeeze()
    else:
        y_pred = regressor.predict(X_test)

    # R2 score
    AS = r2_score(y_test, y_pred)
    print(f'R2 score:{(AS):.4f}')

    # Root Mean Squared Error
    AS = root_mean_squared_error(y_test, y_pred)
    print(f'root_mean_squared_error: {(AS):.2f}')

    # Grid Search
    # from sklearn.model_selection import GridSearchCV, KFold
    # cv_strategy = KFold(n_splits=5, shuffle=True, random_state=0)
    # clf = GridSearchCV(MLPRegressor(),{
    #     'random_state': [0],
    #     'loss': ['poisson'], 
    #     # 'solver': ['lbfgs', 'sgd', 'adam']
    #     'solver': ['sgd'],
    #     'learning_rate': ['constant', 'adaptive']
    # }, cv = cv_strategy, scoring='r2', verbose=2)
    # clf.fit(X_train, y_train)
    # a = pd.DataFrame(clf.cv_results_)
    # pd.set_option('display.max_colwidth', None) 
    # pd.set_option('display.max_columns', None)
    # print(a[['params', 'mean_test_score']].sort_values(by='mean_test_score'))
    

    # Validação
    y_pred_val = regressor.predict(X_val)

    # R2 score
    AS = r2_score(y_val, y_pred_val)
    print(f'R2 score (val):{(AS):.4f}')

    # Root Mean Squared Error
    AS = root_mean_squared_error(y_val, y_pred_val)
    print(f'root_mean_squared_error (val): {(AS):.2f}')

    db_val['pred'] = y_pred_val

    if filtro_local:
        db_teste = db_teste[db_teste['SG_UF_NOT'] == filtro_local]
        db_val = db_val[db_val['SG_UF_NOT'] == filtro_local]

    if filtro_cat:
        titulo = dict(text=f'Quantidade de notificações por {cat}({filtro_cat})',
                      x=0.5,
                      xanchor='center',
                      font=dict(size=20))
        gp_prev = db_val.groupby(by=['NU_ANO', cat], as_index=False)['pred'].sum().round().rename(columns={'pred':'count'})
        gp_prev = gp_prev[gp_prev[cat] == filtro_cat]

        gp_real = db_val.groupby(by=['NU_ANO', cat], as_index=False)['count'].sum()
        gp_real = gp_real[gp_real[cat] == filtro_cat]

        resultado = db_teste.groupby(by=['NU_ANO', cat], as_index=False)['count'].sum()
        resultado = resultado[resultado[cat] == filtro_cat]

        gp_prev = pd.concat([resultado.iloc[[-(len(pd.unique(resultado[cat])))]].reset_index(drop=True), gp_prev], axis=0)[['NU_ANO', 'count', cat]]
        gp_real = pd.concat([resultado.iloc[[-(len(pd.unique(resultado[cat])))]].reset_index(drop=True), gp_real], axis=0)
    else:
        titulo = dict(text=f'Quantidade de notificações gerais por ano',
                                 x=0.5,
                                 xanchor='center',
                                 font=dict(size=20))
        
        gp_prev = db_val.groupby(by='NU_ANO', as_index=False)['pred'].sum().round().rename(columns={'pred':'count'})

        gp_real = db_val.groupby(by='NU_ANO', as_index=False)['count'].sum()

        resultado = db_teste.groupby(by='NU_ANO', as_index=False)['count'].sum()

        gp_prev = pd.concat([resultado.iloc[[-1]].reset_index(drop=True), gp_prev], axis=0)[['NU_ANO', 'count']]
        gp_real = pd.concat([resultado.iloc[[-1]].reset_index(drop=True), gp_real], axis=0)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=gp_real['NU_ANO'], 
                             y=gp_real['count'],
                             mode='lines',
                             name='Real (2025)',
                             line=dict(color='#000000')))
    
    fig.add_trace(go.Scatter(x=gp_prev['NU_ANO'], 
                             y=gp_prev['count'], 
                             mode='lines',
                             name='previsto (2025)',
                             line=dict(color='#ff006e')))
    
    fig.add_trace(go.Scatter(x=resultado['NU_ANO'],
                             y=resultado['count'],
                             mode='lines',
                             name='Real (2015-2024)',
                             line=dict(color='#3a86ff')))

    fig.update_layout(title=titulo,
                      xaxis_title='Ano',
                      yaxis_title='Quantidade de notificações',
                      height=500,
                      width=1000,
                      template='gridon',
                      margin=dict(b=100)
                      )

    fig.add_annotation(
    text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)",
    xref="paper", yref="paper",
    x=0, y=-0.22, 
    showarrow=False,
    xanchor="left",
    yanchor="top",
    font=dict(
        size=12,
        color="#666666"
        )
    )
    st.plotly_chart(fig)
