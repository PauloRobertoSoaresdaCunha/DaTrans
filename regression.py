import pandas as pd
import json
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score, root_mean_squared_error, mean_absolute_percentage_error
import streamlit as st
import plotly.graph_objects as go

def regression(db, db_prev, cat='NU_ANO', filtro_cat=None, filtro_local=None, modelo='HGBR'):
    with open('C:/Users/paulo/Downloads/teste/estados.json', 'r') as file:
        data = json.load(file)
        for i in data:
            if filtro_local == data[i]['sigla']:
                filtro_local = int(i)
    # print(filtro_local)

    # print(local)
    # print(filtro_local)
    # pd.set_option('display.max_rows', None)
    # pd.reset_option('display.max_rows')
    # print(db.isna().sum().sort_values())
    # print(db.groupby(by='ID_OCUPA_N', as_index=False, dropna=False)['NU_ANO'].value_counts()) # 2.742400e+04 5.501100e+04
    # print(filtro_cat)
    # print(f'DB_PREV: {db_prev.shape}')

    # teste = db.groupby(by='SG_UF_NOT', as_index=False,)[['NU_ANO', cat]].value_counts()
    # teste_val = db_prev.groupby(by='SG_UF_NOT', as_index=False)[['NU_ANO', cat]].value_counts()
    teste = db.groupby(by=['SG_UF_NOT', 'IDENT_GEN'], as_index=False,)[['NU_ANO', cat]].value_counts()
    teste_val = db_prev.groupby(by=['SG_UF_NOT', 'IDENT_GEN'], as_index=False)[['NU_ANO',  cat]].value_counts()
    # pd.set_option('display.max_rows', None)
    # print(db.isna().sum())
    
    # teste = db.groupby(by='SG_UF_NOT', as_index=False)[['NU_ANO', 'LES_AUTOP',  'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU',
    #                                                     'VIOL_TRAF',  'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR',
    #                                                     'AG_FORCA', 'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE',  'AG_ENVEN', 'AG_FOGO', 
    #                                                     'AG_AMEACA', 'AG_OUTROS', 'SEX_ASSEDI', 'SEX_ESTUPR', 'SEX_PORNO', 'SEX_EXPLO', 
    #                                                     'SEX_OUTRO']].value_counts()

    # teste_val = db_prev.groupby(by='SG_UF_NOT', as_index=False)[['NU_ANO', 'LES_AUTOP',  'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU',
    #                                                         'VIOL_TRAF',  'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR',
    #                                                         'AG_FORCA', 'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE',  'AG_ENVEN', 'AG_FOGO', 
    #                                                         'AG_AMEACA', 'AG_OUTROS', 'SEX_ASSEDI', 'SEX_ESTUPR', 'SEX_PORNO', 'SEX_EXPLO', 
    #                                                         'SEX_OUTRO']].value_counts()

    # print(teste_val)
    # print(teste_val)
    # teste = db.groupby(by='NU_ANO', as_index=False)[['LES_AUTOP',  'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU',
    #                                                      'VIOL_TRAF',  'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR']].value_counts()
    # primeiro = 'NU_ANO'
    # segundo = 'VIOL_FISIC', # viols
    # categoria = 1
    # if primeiro and categoria:
    #df = db.groupby(by=primeiro, as_index=False)[segundo].value_counts()
    #print(df)
    # df_val = db_prev.groupby(by=primeiro, as_index=False)[segundo].value_counts()
    # df_val = df_val[df_val[categoria] == filtro_categoria]

#     # print(f'-------------->{df_val}')
#     # if filtro_categoria:
#     #     df = df[df[categoria] == filtro_categoria]
#     #     df_val = df_val[df_val[categoria] == filtro_categoria]
#     # print(df)

    X, y = [teste.iloc[:, :-1], teste.iloc[:, -1]]# [df.iloc[:, :-1], df.iloc[:, -1]]
    X_val, y_val = [teste_val.iloc[:, :-1], teste_val.iloc[:, -1]]
    # print(X)
    # print(X_val.shape)
    # print(X.shape)
    # print(X_val)
    # print(y_val)

    # Divisão entre os dados de treino e teste
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
    # print(f'-----------------------{X_train.shape}')
    # print(f'Antes------------------------{X_train}')
    #print(X_train.shape)

    # # if not categoria:
    # #     encod = viols
    # # else: 
    # #     encod = viols+[local]
    # encod = segundo
    # ct = ColumnTransformer(transformers=[('encoder', OneHotEncoder(sparse_output=False, handle_unknown='ignore'), encod),
    #                                      ('scaler', StandardScaler(), ['NU_ANO'])], remainder='passthrough')
    # # ct.set_output(transform="pandas")
    # ct.set_output(transform="pandas")
    # ct.fit(X)
    # X_train = ct.transform(X_train)
    # X_test = ct.transform(X_test)
    # # X_val = ct.transform(X_val)

    from sklearn.preprocessing import StandardScaler
    sc = StandardScaler()
    # sc.set_output(transform="pandas")
    sc.fit(X)
    X_train = sc.transform(X_train)
    X_test = sc.transform(X_test)
    X_val = sc.transform(X_val)
    # print(f'DEPOIS------------------------{X_train}')
    # print(X_train.shape)
    # print(X_val)
    print(modelo)

    if modelo == 'HGBR':
        print(f'Entrou: {modelo}')
        regressor = HistGradientBoostingRegressor(loss='poisson', learning_rate=0.2, random_state=0)
    if modelo == 'KNN':
        print(f'Entrou: {modelo}')
        regressor = KNeighborsRegressor(n_neighbors=3)
    if modelo == 'MLP':
        print(f'Entrou: {modelo}')
        regressor = MLPRegressor(loss='poisson', learning_rate='adaptive', solver='sgd', random_state=0)
    regressor.fit(X_train, y_train)

    # Test
    if len(regressor.predict(X_test).shape) ==  3:
        y_pred = regressor.predict(X_test).squeeze()
    else:
        y_pred = regressor.predict(X_test)
    # print(y_test)
    # print(y_pred)

    AS = r2_score(y_test, y_pred)
    print(f'R2 score:{(AS):.4f}')

    AS = root_mean_squared_error(y_test, y_pred)
    print(f'root_mean_squared_error: {(AS):.2f}')

    AS = mean_absolute_percentage_error(y_test, y_pred)
    print(f'mean_absolute_percentage_error: {(AS)*100:.2f}%')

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
    

    # Validation
    y_pred_val = regressor.predict(X_val)
    # print(y_val)
    # print(y_pred_val)

    AS = r2_score(y_val, y_pred_val)
    print(f'R2 score (val):{(AS):.4f}')

    AS = root_mean_squared_error(y_val, y_pred_val)
    print(f'root_mean_squared_error (val): {(AS):.2f}')

    AS = mean_absolute_percentage_error(y_val, y_pred_val)
    print(f'mean_absolute_percentage_error (val): {(AS)*100:.2f}%')

    # # print(f'-----------------{y_pred_val}')

   #  print(sc.inverse_transform(X_train))

    # dados_invertidos = ct.named_transformers_['encoder'].inverse_transform(X_val.iloc[:, :-1])
    # # print(len(ct.named_transformers_['encoder'].inverse_transform(X_val.iloc[:, :-1]).ravel()))
    # dados_invertidos = sc.inverse_transform(X_val)
    # print(dados_invertidos)
    # print(dados_invertidos.ravel())

    # # print(f'{len(ct.named_transformers_['scaler'].inverse_transform(X_val.iloc[:, [-1]]).ravel())}')

    # resultado = pd.DataFrame(data=dados_invertidos, columns=teste_val.columns[:-1])
    # resultado['count'] = y_val
    # print(resultado)
    # teste_val['count_prev'] = y_pred_val
    teste_val['pred'] = y_pred_val
    # print(teste_val)

    if filtro_local:
        teste = teste[teste['SG_UF_NOT'] == filtro_local]
        teste_val = teste_val[teste_val['SG_UF_NOT'] == filtro_local]
    # print(teste) 
    # print(teste_val)

    if filtro_cat:
        titulo = dict(text=f'Quantidade de notificações por {cat}({filtro_cat})',
                                 x=0.5,
                                 xanchor='center',
                                 font=dict(size=20))
        gp_prev = teste_val.groupby(by=['NU_ANO', cat], as_index=False)['pred'].sum().round().rename(columns={'pred':'count'})
        gp_prev = gp_prev[gp_prev[cat] == filtro_cat]
        # print(f'GP_PREV: {gp_prev}')

        #teste_val = teste_val[teste_val['VIOL_FISIC'] == 1.0]
        gp_real = teste_val.groupby(by=['NU_ANO', cat], as_index=False)['count'].sum()
        gp_real = gp_real[gp_real[cat] == filtro_cat]
        # print(f'GP_REAL: {gp_real}')

        resultado = teste.groupby(by=['NU_ANO', cat], as_index=False)['count'].sum()
        resultado = resultado[resultado[cat] == filtro_cat]
        # print(resultado)

        gp_prev = pd.concat([resultado.iloc[[-(len(pd.unique(resultado[cat])))]].reset_index(drop=True), gp_prev], axis=0)[['NU_ANO', 'count', cat]]
        # gp_prev = gp_prev.groupby(by='NU_ANO', as_index=False)['count'].sum()
        print(f'GP_PREV: {gp_prev}')
        gp_real = pd.concat([resultado.iloc[[-(len(pd.unique(resultado[cat])))]].reset_index(drop=True), gp_real], axis=0)
        print(f'GP_REAL: {gp_real}')
    else:
        titulo = dict(text=f'Quantidade de notificações gerais por ano',
                                 x=0.5,
                                 xanchor='center',
                                 font=dict(size=20))
        # if cat == 'NU_ANO':
        gp_prev = teste_val.groupby(by='NU_ANO', as_index=False)['pred'].sum().round().rename(columns={'pred':'count'})
        # print(f'GP_PREV: {gp_prev}')
        # gp_prev = gp_prev.rename(columns={'pred':'count'})
        # print(teste_val.iloc[:, :-1])
        # print(f'GP_PREV: {gp_prev}')

        #teste_val = teste_val[teste_val['VIOL_FISIC'] == 1.0]
        gp_real = teste_val.groupby(by='NU_ANO', as_index=False)['count'].sum()
        # print(f'GP_REAL: {gp_real}')
        # print(gp_real['count'])

        resultado = teste.groupby(by='NU_ANO', as_index=False)['count'].sum()
        # print(resultado)

        gp_prev = pd.concat([resultado.iloc[[-1]].reset_index(drop=True), gp_prev], axis=0)[['NU_ANO', 'count']]
        # gp_prev = gp_prev.groupby(by='NU_ANO', as_index=False)['count'].sum()
        print(f'GP_PREV: {gp_prev}')
        gp_real = pd.concat([resultado.iloc[[-1]].reset_index(drop=True), gp_real], axis=0)
        print(f'GP_REAL: {gp_real}')

    # resultado = pd.DataFrame({
    #    'NU_ANO': ct.named_transformers_['scaler'].inverse_transform(X_val.iloc[:, [-1]]),
    #    categoria: encod,
    #    'count': y_pred_val
    # })

    # y_dt = pd.DataFrame({'count' : y_pred_val})
    # resultado = pd.DataFrame(dados_invertidos, columns=encod, index=X_val.index)
    # resultado['NU_ANO'] = ct.named_transformers_['scaler'].inverse_transform(X_val.iloc[:, [-1]]).ravel()
    # resultado = pd.concat([resultado.reset_index(drop=True), y_dt], axis=1).reset_index(drop=True)
    # print(resultado)

    # resultado = pd.concat([df[df[categoria] == filtro_categoria], resultado], ignore_index=True)
    # resultado = resultado.groupby(by='NU_ANO', as_index=False)['count'].sum()

    # # print(resultado.sort_values(by='NU_ANO'))
    # # resultado = resultado[resultado['VIOL_FISIC'] == 'Ignorado']
    # # db_val = df_val[df_val['VIOL_FISIC'] == 'Ignorado']
    # df_val = df_val.groupby(by='NU_ANO', as_index=False)['count'].sum()
    # # print(df_val)
    # db_val = pd.concat([resultado.iloc[[-2]], df_val], ignore_index=True).sort_values(by='NU_ANO')
    # # print(resultado)
    # # print(db_val)
    # resultado = teste.groupby(by='NU_ANO', as_index=False)['count'].sum()
    # # print(gp_prev['NU_ANO'])
    # # print(gp_prev['count'].sum())
    # # print(gp_real)
    # # print(resultado.iloc[[-1]].reset_index(drop=True))
    # gp_prev = pd.concat([resultado.iloc[[-1]].reset_index(drop=True), gp_prev], axis=0)[['NU_ANO', 'count']]
    # # gp_prev = gp_prev.groupby(by='NU_ANO', as_index=False)['count'].sum()
    # # print(gp_prev)
    # gp_real = pd.concat([resultado.iloc[[-1]].reset_index(drop=True), gp_real], axis=0)
    # # # print(gp_real)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=gp_real['NU_ANO'], 
                             y=gp_real['count'],
                             mode='lines',
                             name='Real (2025)',
                             line=dict(color='#000000')))
    # fig.add_trace(go.Scatter(x=db_val['NU_ANO'], 
    #                          y=db_val['count'],
    #                          mode='lines',
    #                          name='Real (2025)',
    #                          line=dict(color='#000000')))
    fig.add_trace(go.Scatter(x=gp_prev['NU_ANO'], # .iloc[-2:], 
                             y=gp_prev['count'], # .iloc[-2:],
                             mode='lines',
                             name='previsto (2025)',
                             line=dict(color='#ff006e')))
    # fig.add_trace(go.Scatter(x=resultado['NU_ANO'].iloc[-2:], 
    #                          y=resultado['count'].iloc[-2:],
    #                          mode='lines',
    #                          name='previsto (2025)',
    #                          line=dict(color='#ff006e')))
    fig.add_trace(go.Scatter(x=resultado['NU_ANO'], # .iloc[:-1], 
                             y=resultado['count'],# .iloc[:-1],
                             mode='lines',
                             name='Real (2015-2024)',
                             line=dict(color='#3a86ff')))
    # fig.add_trace(go.Scatter(x=resultado['NU_ANO'].iloc[:-1], 
    #                          y=resultado['count'].iloc[:-1],
    #                          mode='lines',
    #                          name='Real (2015-2024)',
    #                          line=dict(color='#3a86ff')))

    fig.update_layout(title=titulo,
                      xaxis_title='Ano',
                      yaxis_title='Quantidade de notificações',
                      height=500,
                      width=1000,
                      template='gridon')
    st.plotly_chart(fig)
