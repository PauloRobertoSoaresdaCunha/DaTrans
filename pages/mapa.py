import json
import pandas as pd
import streamlit as st
import plotly.express as px
from load_data import load_data

st.set_page_config(page_title="Data_Trans_MA",
                   page_icon="🏳️‍⚧️",
                   layout='wide')

db = load_data()
options = [item for item in list(db.columns) 
           if item not in ['DT_NOTIFIC', 'NU_ANO', 'SG_UF_NOT', 'ID_MUNICIP', 'ID_MUNICIP_COD', 'REGIAO']]
# options.insert(0, 'Quantidade geral de Notificações')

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

# Sidebar (Filtro Geográfico)
option_lugar = st.sidebar.segmented_control('Deseja dividir o mapa por:',
                                    options=['Estados', 'Cidades'],
                                    # label={'SG_UF_NOT': 'Estado', 'ID_MUNICIP' : 'Cidade'},
                                    width='stretch',
                                    default='Estados')

if option_lugar == 'Cidades':
    with open('C:/Users/paulo/Downloads/teste/geojs-100-mun-v2.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
    opt = 'ID_MUNICIP_COD'
    featureidkey = 'properties.id'
    nome = 'Cidade'
    hover_name = 'ID_MUNICIP'
else:
    with open('C:/Users/paulo/Downloads/teste/br_states.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
    opt = 'SG_UF_NOT'
    featureidkey = 'id'
    nome = 'Estado'
    hover_name = 'SG_UF_NOT'

# print(f'--------------> {option_lugar}')
coluna1, coluna2 = st.sidebar.columns((2))
with coluna1:
    # Qual região deseja analisar
    option_regiao = st.selectbox('Região:',
                                pd.unique(db['REGIAO'].dropna()),
                                placeholder='...',
                                index=None)

    if option_regiao:
        db = db[db['REGIAO'] == option_regiao]
with coluna2:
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

# Filtro de informação e Mapa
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
col3, col4 = st.columns((1.25, 2.75))

with col3:
    categoria = st.selectbox('Qual informação você deseja analisar?',
                 options=options,
                 index=None,
                 help=f'Caso nenhuma opção esteja selecionada será mostrada a quantidade de notificações por {option_lugar}')

    if categoria:
        filtrado = st.selectbox('Filtro:',
                    options=pd.unique(db[categoria].dropna()),
                    index=None,
                    help=f'Caso nenhuma opção esteja selecionada será mostrada a quantidade de\
                           notificações não nulas de {categoria} por {option_lugar}')
            
        if option_lugar == 'Cidades': 
            gp_state_quantity = db.groupby(by=[opt], as_index=False)[[opt, categoria, hover_name]].value_counts()
            if filtrado:
                gp_state_quantity = gp_state_quantity[gp_state_quantity[categoria] == filtrado]
            else:
                gp_state_quantity = gp_state_quantity.groupby(by=[opt, hover_name], as_index=False)['count'].sum()
        else:
            gp_state_quantity = db.groupby(by=[opt], as_index=False)[categoria].value_counts()
            if filtrado:
                gp_state_quantity = gp_state_quantity[gp_state_quantity[categoria] == filtrado]
            else:
                gp_state_quantity = gp_state_quantity.groupby(by=[opt], as_index=False)['count'].sum()
    else:
        if option_lugar == 'Cidades': 
            gp_state_quantity = db.groupby(by=[opt], as_index=False)[[opt, hover_name]].value_counts()
        else:
            gp_state_quantity = db.groupby(by=[opt], as_index=False)[opt].value_counts()
    # print(f'gp_state_quantity: {gp_state_quantity.sort_values(by='count')}')

    # gp_UF = db.groupby(by=hover_name, as_index=False)[hover_name].value_counts().sort_values(by=['count'], ascending=False)
    # gp_uf_delta = db.groupby(by='NU_ANO', as_index=False)[hover_name].value_counts()
    # gp_uf_delta = gp_uf_delta[gp_uf_delta[hover_name] == gp_UF[hover_name].iloc[0]]
    # # print(gp_uf_delta)

    # try:
    #     delta = f'{gp_uf_delta.iloc[-1, gp_uf_delta.columns.get_indexer(['count'])[0]] - gp_uf_delta.iloc[-2, gp_uf_delta.columns.get_indexer(['count'])[0]]}'
    # except Exception as e:
    #     delta = 0

    # st.metric(label=f'{option_lugar[:-1]} com mais casos', 
    #                 value=f'{gp_UF[hover_name].iloc[0]}',
    #                 border=True,
    #                 delta= delta,
    #                 delta_color='inverse', 
    #                 chart_data=gp_uf_delta['count'],
    #                 chart_type="line")

    # gp_UF = db.groupby(by=hover_name, as_index=False)[['NU_ANO',hover_name]].value_counts().sort_values(by=['count'], ascending=False)
    # gp_uf_delta = db.groupby(by='NU_ANO', as_index=False)[hover_name].value_counts()
    # # gp_uf_delta = gp_uf_delta[gp_uf_delta[hover_name] == gp_UF[hover_name].iloc[0]]
    # testando = []
    # for i in range(gp_UF['NU_ANO'].min(),gp_UF['NU_ANO'].max()+1):
    #     test_drive = gp_UF[gp_UF['NU_ANO']==i]
    #     testando.append(f'{test_drive['count'].sum()/len(list(pd.unique(test_drive[hover_name]))):.2f}')

    # try:
    #     delta = f'{float(testando[-1]) -  float(testando[-2]):.2f}'
    # except Exception as e:
    #     delta = 0

    # st.metric(label=f'Média de casos por {option_lugar[:-1]} {gp_UF['NU_ANO'].min()}-{gp_UF['NU_ANO'].max()}',
    #                 value=f'{gp_UF['count'].sum()/len(list(pd.unique(gp_UF[hover_name]))):.2f}',
    #                 border=True,
    #                 delta= delta,
    #                 delta_color='inverse', 
    #                 chart_data=testando,
    #                 chart_type="line",
    #                 help='O cálculo da média é feito a partir da divisão entre a quantidade ' \
    #                      'de notificações no ano e o número de cidades registradas')
    with st.expander(f'{option_lugar} com mais notificações'):
        gp = gp_state_quantity.sort_values(by='count', ascending=False)
        st.dataframe(gp[[hover_name, 'count']].head(5), hide_index=True, width='stretch', 
                    column_config={
                        hover_name:st.column_config.TextColumn(option_lugar[:-1]),
                        'count':st.column_config.ProgressColumn('nᵒ de notificações', format='%f', min_value=0, max_value=int(gp['count'].max()))
                    })

    with st.expander(f'{option_lugar} com menos notificações'):
        gp = gp_state_quantity.sort_values(by='count', ascending=False)
        st.dataframe(gp[[hover_name, 'count']].tail(5), hide_index=True, width='stretch', 
                    column_config={
                        hover_name:st.column_config.TextColumn(option_lugar[:-1]),
                        'count':st.column_config.ProgressColumn('nᵒ de notificações', format='%f', min_value=0, max_value=int(gp['count'].max()))
                    })

    # print(gp)

        
with col4:
    choropleth_map = px.choropleth(gp_state_quantity, 
                                    geojson = data,  locations = opt, featureidkey = featureidkey,
                                    color = 'count', color_continuous_scale = 'Turbo',
                                    range_color=(0, gp_state_quantity['count'].max()),
                                    scope = 'south america',
                                    labels = {opt : nome, 'count' : 'número de notificações'},
                                    hover_name=hover_name, hover_data={opt:False})

    choropleth_map.update_geos(fitbounds='locations', visible=False)
    choropleth_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0},
                                paper_bgcolor='rgba(0,0,0,0)',  
                                plot_bgcolor='rgba(0,0,0,0)',   
                                geo=dict(bgcolor='rgba(0,0,0,0)'),
                                height=650,  
                                coloraxis_colorbar=dict( len=0.7, x=0.85, xanchor="left")
                                )

    st.plotly_chart(choropleth_map, use_container_width=True)
    # print(f'---------------------->{data['features'][0]['id']}')
