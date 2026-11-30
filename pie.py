import pandas as pd
import streamlit as st
import plotly.express as px

defs = ['DEF_FISICA', 'DEF_MENTAL', 'DEF_VISUAL', 'DEF_AUDITI', 'TRAN_MENT', 'TRAN_COMP', 'DEF_OUT']
sexs = ['SEX_ASSEDI', 'SEX_ESTUPR', 'SEX_PORNO', 'SEX_EXPLO', 'SEX_OUTRO']
viols = ['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF', 
         'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR']
meios = ['AG_FORCA', 'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE',  'AG_ENVEN', 'AG_FOGO', 'AG_AMEACA', 'AG_OUTROS']
procedimentos = ['PROC_DST', 'PROC_HIV', 'PROC_HEPB', 'PROC_SANG', 'PROC_SEMEN', 'PROC_VAGIN', 'PROC_CONTR', 'PROC_ABORT']
relacao = ['REL_PAI', 'REL_MAE', 'REL_PAD', 'REL_CONJ', 'REL_EXCON', 'REL_NAMO', 'REL_EXNAM', 'REL_FILHO',  'REL_DESCO', 
           'REL_IRMAO', 'REL_CONHEC', 'REL_CUIDA', 'REL_PATRAO',  'REL_INST', 'REL_POL', 'REL_PROPRI',  'REL_OUTROS', 
           'REL_TRAB', 'REL_MAD']

def pie_tipo(db, tipo):
    teste = pd.DataFrame()
    if tipo == 'viol':
        tipo = viols
        texto = 'Tipo de Violência'
    if tipo == 'sex':
        tipo = sexs
        texto = 'Se ocorreu violência sexual, qual tipo?'
    if tipo == 'def':
        tipo = defs
        texto = 'tipo de deficiência/transtorno'
    if tipo == 'meio':
        tipo = meios
        texto = 'Meio de Agressão?'
    if tipo == 'procedimento':
        tipo = procedimentos
        texto = 'Procedimento realizado'
    if tipo == 'relacao':
        tipo = relacao
        texto = 'Provável autor da agressão'

    teste = pd.DataFrame()
    a = db.groupby(by=['NU_ANO'], as_index=False)['VIOL_TRAF'].value_counts()
    a = a[a['VIOL_TRAF'] == 'Sim'].copy().reset_index(drop=True)

    for i in tipo:
        a = db.groupby(by=['NU_ANO'], as_index=False)[i].value_counts()
        a = a[a[i] == 'Sim'].reset_index(drop=True).copy()
        # print(f'1-------------------->{a}')
        # if i == 'VIOL_LEGAL':
        #     print(a)
        for j in range(db['NU_ANO'].min(), db['NU_ANO'].max()+1):
            # print(f'{i} : {j}')
            if j not in pd.unique(a['NU_ANO']):
                # print(len(a))
                a.loc[len(a)] = [j, 'Sim', 0]
                # print(f'{j} : {a}')
                # print(f'{i} {j} : ADICIONOU')
        a = a.sort_values(by='NU_ANO')
        # print(f'-------------------->{a}')
        if i == tipo[0]:
            teste['ano'] = a['NU_ANO'].values
        teste[i] = a['count'].astype(int).values

    print(teste)

    #  print(teste)
    #  print(teste.iloc[:, 1:].sum(axis=0).index)
    with st.expander(texto):
        fig = px.pie(teste, values=teste.iloc[:, 1:].sum(axis=0), names=teste.iloc[:, 1:].sum(axis=0).index, template='plotly_dark')
        fig.update_layout(showlegend=False)
        fig.update_traces(text=teste.iloc[:, 1:].sum(axis=0).index, textposition='inside')
        st.plotly_chart(fig, width='content')