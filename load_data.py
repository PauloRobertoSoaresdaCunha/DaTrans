import os
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from preprocessing import preprocessing, preprocessing_num

@st.cache_data
def load_data():
    dbs = []
    engine = create_engine('postgresql+psycopg://postgres:root@localhost:5432/viol_br')
    for i in range(15, 25):
        db = pd.read_sql(f'viol_br_{i}', engine)
        print(i)
        if db['NU_ANO'].isna().sum() != 0:
            print(f'ANO FALTANDO: 20{i}')
            db['NU_ANO'] = db['NU_ANO'].fillna(str(2000+i))
        dbs.append(db)
            
    db = pd.concat(dbs, ignore_index=True)
    # os.chdir(r"C:/Users/paulo/Downloads/teste/SINAN 2015-2024/Dados_csv")
    # db = pd.read_csv("VIOLBR15.csv", encoding='iso-8859-1')
    # print(pd.unique(db['IDENT_GEN']))
    db = preprocessing(db)

    return db

@st.cache_data
def load_data_prev():
    engine = create_engine('postgresql+psycopg://postgres:root@localhost:5432/viol_br')

    print('PREV:')
    db_prev = pd.read_sql(f'viol_br_{25}', engine)
    db_prev = preprocessing(db_prev)
    return db_prev

@st.cache_data
def load_data_num():
    print('LOAD_DATA_NUM')
    dbs = []
    engine = create_engine('postgresql+psycopg://postgres:root@localhost:5432/viol_br')
    for i in range(15, 25):
        db = pd.read_sql(f'viol_br_{i}', engine)
        print(i)
        if db['NU_ANO'].isna().sum() != 0:
            print(f'ANO FALTANDO: 20{i}')
            db['NU_ANO'] = db['NU_ANO'].fillna(str(2000+i))
        dbs.append(db)

    db = pd.concat(dbs, ignore_index=True)
    # os.chdir(r"C:/Users/paulo/Downloads/teste/SINAN 2015-2024/Dados_csv")
    # db = pd.read_csv("VIOLBR15.csv", encoding='iso-8859-1')
    # print(pd.unique(db['IDENT_GEN']))

    db = preprocessing_num(db)

    engine = create_engine('postgresql+psycopg://postgres:root@localhost:5432/viol_br')

    print('PREV_num:')
    db_prev = pd.read_sql(f'viol_br_{25}', engine)
    db_prev = preprocessing_num(db_prev)
    return [db, db_prev]

