import json
import pandas as pd
import streamlit as st
import plotly.express as px
from src.database.load_data import load_data

st.set_page_config(page_title="Data_Trans_MA",
                   page_icon="🏳️‍⚧️",
                   layout='wide')

db = load_data()
options = [item for item in list(db.columns) 
           if item not in ['DT_NOTIFIC', 'NU_ANO', 'SG_UF_NOT', 'ID_MUNICIP', 'ID_MUNICIP_COD', 'REGIAO']]

st.markdown(
    """
    <style>
        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
            padding-top: 2.5rem !important; /* Evita que o texto entre debaixo da barra superior */
            max-width: 100% !important;
        }

        /* Deixa a barra superior transparente e mais baixa */
        [data-testid="stHeader"] {
            background-color: rgba(0, 0, 0, 0) !important;
            height: 2.5rem !important;
        }
    </style>
""",
    unsafe_allow_html=True,
)

col1, col2 = st.sidebar.columns((2))
opt = 'REGIAO'
featureidkey = 'id'
nome = 'Estado'
hover_name = 'SG_UF_NOT'

# Sidebar (Filtro Geográfico e temporal)
option_lugar = st.sidebar.segmented_control('Deseja dividir o mapa por:',
                                    options=['Estados', 'Cidades'],
                                    width='stretch',
                                    default='Estados')

if option_lugar == 'Cidades':
    with open('C:/Users/paulo/Downloads/DaTrans/data/json/geojs-100-mun-v2.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
    opt = 'ID_MUNICIP_COD'
    featureidkey = 'properties.id'
    nome = 'Cidade'
    hover_name = 'ID_MUNICIP'
else:
    with open('C:/Users/paulo/Downloads/DaTrans/data/json/br_states.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
    opt = 'SG_UF_NOT'
    featureidkey = 'id'
    nome = 'Estado'
    hover_name = 'SG_UF_NOT'

col3, col4 = st.sidebar.columns((2))
with col3:
    option_regiao = st.selectbox('Região:',
                                pd.unique(db['REGIAO'].dropna()),
                                placeholder='...',
                                index=None)

    if option_regiao:
        db = db[db['REGIAO'] == option_regiao].copy()
with col4:
    option_UF = st.selectbox('Estado:',
                            options=pd.unique(db['SG_UF_NOT'].dropna()),
                            placeholder='...',
                            index=None
                            )

    if option_UF:
        db = db[db['SG_UF_NOT'] == option_UF].copy()

startdate, enddate = [db['DT_NOTIFIC'].min(), db['DT_NOTIFIC'].max()]

with col1:
    date1 = pd.to_datetime(st.date_input("Data Inicial", startdate, min_value=startdate, max_value=enddate))
with col2:
    date2 = pd.to_datetime(st.date_input("Data Final", enddate, min_value=startdate, max_value=enddate))

db = db[(db['DT_NOTIFIC'] >= date1) & (db['DT_NOTIFIC'] <= date2)].copy()

# Main Page (Filtro de informação e Mapa de calor)
st.markdown(
            """
            <style>
                .block-container {
                    padding-left: 1rem !important;
                    padding-right: 1rem !important;
                    padding-top: 2.5rem !important;
                    max-width: 100% !important;
                }

                /* Sobe apenas o gráfico do Plotly na coluna 2 */
                [data-testid="stPlotlyChart"] {
                    margin-top: -60px !important;
                }
            </style>
        """,
            unsafe_allow_html=True,
        )
col5, col6 = st.columns((1.25, 2.75))

with col5:
    categoria = st.selectbox('Qual informação você deseja analisar?',
                 options=options,
                 index=None,
                 help=f'Caso nenhuma opção esteja selecionada será mostrada a quantidade de notificações por {option_lugar}')

    if categoria:
        filtro_categoria = st.selectbox('Filtro:',
                    options=pd.unique(db[categoria].dropna()),
                    index=None,
                    help=f'Caso nenhuma opção esteja selecionada será mostrada a quantidade de\
                           notificações não nulas de {categoria} por {option_lugar}')
            
        if option_lugar == 'Cidades': 
            gp = db.groupby(by=[opt], as_index=False)[[opt, categoria, hover_name]].value_counts()
            if filtro_categoria:
                gp = gp[gp[categoria] == filtro_categoria]
            else:
                gp = gp.groupby(by=[opt, hover_name], as_index=False)['count'].sum()
        else:
            gp = db.groupby(by=[opt], as_index=False)[categoria].value_counts()
            if filtro_categoria:
                gp = gp[gp[categoria] == filtro_categoria]
            else:
                gp = gp.groupby(by=[opt], as_index=False)['count'].sum()
    else:
        if option_lugar == 'Cidades': 
            gp = db.groupby(by=[opt], as_index=False)[[opt, hover_name]].value_counts()
        else:
            gp = db.groupby(by=[opt], as_index=False)[opt].value_counts()

    with st.expander(f'{option_lugar} com mais notificações'):
        gp_top = gp.sort_values(by='count', ascending=False)
        st.dataframe(gp_top[[hover_name, 'count']].head(5), hide_index=True, width='stretch', 
                    column_config={
                        hover_name:st.column_config.TextColumn(option_lugar[:-1]),
                        'count':st.column_config.ProgressColumn('nᵒ de notificações', format='%f', min_value=0, max_value=int(gp_top['count'].max()))
                    })

    with st.expander(f'{option_lugar} com menos notificações'):
        gp_top = gp.sort_values(by='count', ascending=False)
        st.dataframe(gp_top[[hover_name, 'count']].tail(5), hide_index=True, width='stretch', 
                    column_config={
                        hover_name:st.column_config.TextColumn(option_lugar[:-1]),
                        'count':st.column_config.ProgressColumn('nᵒ de notificações', format='%f', min_value=0, max_value=int(gp_top['count'].max()))
                    })
        
    if option_regiao:
        st.metric(label=f'Média de Notificação por {option_lugar} {option_regiao}', 
                    value=f'{gp_top['count'].sum()/gp_top.shape[0]:.2f}',
                    border=True)
    else:
        st.metric(label=f'Média de Notificação por {option_lugar} (Federal)', 
                  value=f'{gp_top['count'].sum()/gp_top.shape[0]:.2f}',
                  border=True)
        
with col6:
    choropleth_map = px.choropleth(gp, 
                                   geojson = data,  locations = opt, featureidkey = featureidkey,
                                   color = 'count', color_continuous_scale = 'Turbo',
                                   range_color=(0, gp['count'].max()),
                                   scope = 'south america',
                                   labels = {opt : nome, 'count' : 'número de notificações'},
                                   hover_name=hover_name, hover_data={opt:False})

    choropleth_map.update_geos(fitbounds='locations', visible=False)
    choropleth_map.update_layout(margin={"r":0,"t":0,"l":0,"b":30},
                                 paper_bgcolor='rgba(0,0,0,0)',  
                                 plot_bgcolor='rgba(0,0,0,0)',   
                                 geo=dict(bgcolor='rgba(0,0,0,0)'),
                                 height=650,  
                                 coloraxis_colorbar=dict(len=0.7, x=0.9, y=0.55, xanchor="left")
                                )
    choropleth_map.add_annotation(
        text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)", 
        xref="paper", yref="paper",
        x=0.01, y=-0.02, 
        showarrow=False,
        xanchor="left",
        yanchor="top",
        font=dict(
            size=12,
            color="#666666"
        )
    )
    st.plotly_chart(choropleth_map, use_container_width=True)
