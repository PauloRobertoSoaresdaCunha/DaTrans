import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import warnings
from preprocessing import preprocessing
from load_data import load_data
warnings.filterwarnings('ignore')

def side(db, tempo=True, reg=True, est=True, cid=True):
    region, state, city = [None, None, None]
    lista = []
    if tempo == True:
        startdate, enddate = [db['DT_NOTIFIC'].min(), db['DT_NOTIFIC'].max()]
        
        col1, col2 = st.sidebar.columns((2))
        with col1:
            date1 = pd.to_datetime(st.date_input("Data Inicial", startdate, min_value=startdate, max_value=enddate))

        with col2:
            date2 = pd.to_datetime(st.date_input("Data Final", enddate, min_value=startdate, max_value=enddate))

        db_sem_tempo = db.copy()
        db = db[(db['DT_NOTIFIC'] >= date1) & (db['DT_NOTIFIC'] <= date2)].copy()
        lista.append(db)
        lista.append(db_sem_tempo)
    else:
        db_sem_tempo = None


    # Menu multiseleção para Região
    if reg == True:
        region = st.sidebar.multiselect("Região:", 
                                        pd.unique(db['REGIAO'].dropna()),
                                        placeholder='Aguardando escolha...')
        if not region:
            df2 = db.copy()
        else:
            df2 = db[db['REGIAO'].isin(region)]

    # Menu multiseleção para Estado
    if est:
        state = st.sidebar.multiselect("Unidade Federativa (UF):", 
                                        pd.unique(df2['SG_UF_NOT'].dropna()),
                                        placeholder='Aguardando escolha...')

        if not state:
            df3 = df2.copy()
        else:
            df3 = df2[df2['SG_UF_NOT'].isin(state)]

    # Menu multiseleção para Cidade
    if cid:
        city = st.sidebar.multiselect("Cidade:", 
                                    pd.unique(df3['ID_MUNICIP'].dropna()),
                                    placeholder='Aguardando escolha...')

    # Filtrar os dados baseados em região, estado e/ou cidade

    if not region and not state and not city:
        filtered_df = db
    elif not state and not city:
        filtered_df = db[db['REGIAO'].isin(region)]
    elif not region and not city:
        filtered_df = db[db['SG_UF_NOT'].isin(state)]
    elif state and city:
        filtered_df = df3[df3['SG_UF_NOT'].isin(state) & df3['ID_MUNICIP'].isin(city)]
    elif region and city:
        filtered_df = df3[df3['REGIAO'].isin(region) & df3['ID_MUNICIP'].isin(city)]
    elif region and state:
        filtered_df = df3[df3['REGIAO'].isin(region) & df3['SG_UF_NOT'].isin(state)]
    elif city:
        filtered_df = df3[df3['ID_MUNICIP'].isin(city)]
    else: 
        filtered_df = df3[df3['REGIAO'].isin(region) & df3['SG_UF_NOT'].isin(state) & df3['ID_MUNICIP'].isin(city)]

    lista.append(filtered_df)
    if reg:
        lista.append(region)
    if est:
        lista.append(state)
    if cid:
        lista.append(city)

    return [db, db_sem_tempo, filtered_df, region, state, city]
