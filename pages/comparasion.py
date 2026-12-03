import pandas as pd
import streamlit as st
import plotly.express as px
from src.database.load_data import load_data
from src.ui.sd import side
import math
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Data_Trans_MA",
                   page_icon="🏳️‍⚧️",
                   layout='wide')

db = load_data()
db, db_sem_tempo = side(db, True, False, False, False)[0:2]
db_esquerda, db_direita = [pd.DataFrame(), pd.DataFrame()]
ordem_meses = {
    1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril', 5: 'Maio', 6: 'Junho',
    7: 'Julho', 8: 'Agosto', 9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
}

# Sidebar
local = st.sidebar.segmented_control(
    'Qual local você deseja comparar?',
    options=['REGIAO', 'SG_UF_NOT', 'ID_MUNICIP'],
    format_func={'REGIAO': 'Região', 'SG_UF_NOT': 'UF', 'ID_MUNICIP': 'Cidade'}.get,
    width = 'stretch',
    default='REGIAO',
    required=True
)

col1, col2 = st.sidebar.columns((2))
with col1:
    if local == 'REGIAO':
        local_esquerda = st.selectbox('Primeira região:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=0)
        db_esquerda = db[db[local] == local_esquerda]

    if local == 'SG_UF_NOT':
        local_esquerda = st.selectbox('Primeiro Estado:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=list(pd.unique(db[local].dropna())).index('SP'))
        db_esquerda = db[db[local] == local_esquerda]

    if local == 'ID_MUNICIP':
        local_esquerda = st.selectbox('Primeira Cidade:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=list(pd.unique(db[local].dropna())).index('São Paulo'))
        db_esquerda = db[db[local] == local_esquerda]

st.markdown(
    """
    <style>
        /* Remove o espaço vazio excessivo no topo da área principal */
        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 1rem !important;
        }

        /* Opcional: reduz a altura da barra superior invisível onde fica o botão Deploy */
        [data-testid="stHeader"] {
            height: 2rem !important;
            background: transparent !important;
        }
    </style>
""",
    unsafe_allow_html=True,
)

with col2:
    if local == 'REGIAO':
        local_direita = st.selectbox('Segunda Região:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=1,
                                    key='select_regiao_2')
        db_direita = db[db[local] == local_direita]

    if local == 'SG_UF_NOT':
        local_direita = st.selectbox('Segundo Estado:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=list(pd.unique(db[local].dropna())).index('MG'),
                                    key='select_estado_2')
        db_direita = db[db[local] == local_direita]

    if local == 'ID_MUNICIP':
        local_direita = st.selectbox('Segunda Cidade:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=list(pd.unique(db[local].dropna())).index('Belo Horizonte'),
                                    key='select_cidade_2')
        db_direita = db[db[local] == local_direita]

# Main Page
opcoes_display = {
    'abs' : 'Comparativa :material/bar_chart:', 
    'porc' : 'Proporcional :material/pie_chart:', 
    'temp' : 'Temporal :material/monitoring:'
}

formato = st.segmented_control(
    'Qual análise deseja realizar?',
    options=list(opcoes_display.keys()),
    format_func=lambda x: opcoes_display.get(x, x),
    width = 'stretch',
    default='abs'
)

if formato == 'abs' or formato == 'porc':
    t1, t2, t3 = st.columns((3))
    with t1:
        opt1 = st.selectbox('Qual a opção 1?',
                            options=db.columns[1:],
                            width='stretch',
                            index=list(db.columns[1:]).index('IDENT_GEN'),
                            placeholder='Aguardando seleção...')
        
        options = list(db.columns[1:])
        if opt1:
            options.remove(opt1)

    with t2:
        opt2 = st.selectbox('Qual a opção 2?',
                            options=options,
                            width='stretch',
                            index=None,
                            placeholder='Aguardando seleção...')

    with t3:
        opt1_filtro = st.multiselect('Filtro:',
                                options=pd.unique(db[opt1].dropna()),
                                default=None,
                                help='O filtro só será aplicado caso a opção 2 esteja preenchida')
else:
    t1, t2, t3 = st.columns((3))
    with t1:
        opt1 = st.selectbox('O que você deseja comparar?',
                            options=db.columns[1:],
                            width='stretch',
                            index=list(db.columns[1:]).index('IDENT_GEN'),
                            placeholder='Aguardando seleção...')
    with t2:
        opt1_filtro = st.selectbox('Filtro:',
                                options=pd.unique(db[opt1].dropna()),
                                index=None)
    with t3:
        option_tempo = 'Ano'
        option_tempo = st.pills(
        'Qual período deseja analisar?',
        options=['Dia', 'Mês', 'Ano'],
        width = 'stretch',
        default='Ano'
        )

db_total = [db_esquerda, db_direita]
locais = [local_esquerda, local_direita] 
c = st.columns((2))
for i, col in enumerate(c):
    with col:
        if local_esquerda and local_direita and formato != 'temp':
            st.title(locais[i], text_alignment='center')
            if formato == 'abs':
                if opt1 and not opt2:
                    gp = db_total[i].groupby(by=[opt1], as_index=False)[opt1].value_counts()

                    fig = px.bar(gp,
                                x = opt1,
                                y ='count',
                                color = opt1,
                                hover_name=opt1,
                                hover_data={opt1: False},
                                template = 'seaborn')
                    titulo = f'nᵒ de casos por {opt1}'
                else:
                    gp = db_total[i].groupby(by=[opt1], as_index=False)[opt2].value_counts()
                    if opt1_filtro:
                        gp = gp[gp[opt1].isin(opt1_filtro)]

                    fig = px.bar(gp,
                                x = opt1,
                                y ='count',
                                color = opt2,
                                barmode='group',
                                hover_name=opt1,
                                hover_data={opt1: False},
                                template = 'seaborn')
                    titulo = f'{opt1} por {opt2}'
                    
                fig.update_layout(title=dict(
                                    text=f'{titulo}',
                                    x=0.5,
                                    xanchor='center',
                                    y=1,
                                    yanchor='top',
                                    font=dict(size=24)
                                ),
                                xaxis_title="",
                                legend=dict(
                                    title_text=None,
                                    orientation="h",      
                                    yanchor="top",
                                    y=-0.45,               
                                    xanchor="center",
                                    x=0.5,
                                    font=dict(size=11),
                                    entrywidth=100,
                                    entrywidthmode='pixels'                
                                            ),
                                margin=dict(l=20, r=20, t=60, b=170))
                fig.add_annotation(
                    text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)",
                    xref="paper", yref="paper",
                    x=-0.25, y=-0.9, 
                    showarrow=False,
                    xanchor="left",
                    yanchor="top",
                    font=dict(
                        size=12,
                        color="#666666"
                    )
                )
                with st.container(border=True):
                    col_left, col_center, col_right = st.columns((0.5, 9, 0.5))
                    with col_center:
                        st.plotly_chart(fig, use_container_width=True, height=400)

            if formato == 'porc':
                if opt1 and not opt2:
                    gp2 = db_total[i].groupby(by=[opt1], as_index=False)[opt1].value_counts()

                    fig = px.pie(gp2, values='count', names=opt1, template='plotly_dark')
                    fig.update_traces(text=gp2[opt1], textposition='inside')
                    fig.update_layout(title=dict(
                                        text=f'nᵒ de casos por {opt1}',
                                        x=0.5,
                                        xanchor='center',
                                        font=dict(size=24)
                                    ),
                                    xaxis_title='',
                                    legend=dict(
                                        orientation="h",      
                                        yanchor="bottom",
                                        y=-0.28,               
                                        xanchor="center",
                                        x=0.5                 
                                    ),
                                    margin=dict(t=60, b=100, l=20, r=20))
                    fig.add_annotation(
                        text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)",
                        xref="paper", yref="paper",
                        x=0, y=-0.28, 
                        showarrow=False,
                        xanchor="left",
                        yanchor="top",
                        font=dict(
                            size=12,
                            color="#666666"
                        )
                    )
                    with st.container(border=True):
                        col_left, col_center, col_right = st.columns((0.5, 9, 0.5))
                        with col_center:
                            st.plotly_chart(fig, width='content')
                else:
                    gp = db_total[i].groupby(by=[opt1], as_index=False)[opt2].value_counts()
                    
                    if opt1_filtro:
                        gp = gp[gp[opt1].isin(opt1_filtro)]

                    n_cols = min(len(list(pd.unique(gp[opt1]))), 3)
                    n_rows=math.ceil(len(list(pd.unique(gp[opt1])))/n_cols)

                    fig = make_subplots(rows=n_rows, cols=n_cols, 
                                        subplot_titles= [f'<b>{i}</b>' for i in list(pd.unique(gp[opt1]))], 
                                        specs=[[{'type':'domain'}]*n_cols for _ in range(n_rows)])
                    for idx, i in enumerate(list(pd.unique(gp[opt1]))):
                        row = (idx // n_cols) + 1
                        col = (idx % n_cols) + 1
                        filtro = gp[gp[opt1] == i]
                        fig.add_trace(go.Pie(labels=filtro[opt2], values=filtro['count'], name=i),
                                    row, col)

                    fig.update_traces(hole=.4, hoverinfo="label")
                    fig.update_layout(
                        title=dict(
                                    text=f'{opt1} por {opt2}',
                                    x=0.5,
                                    xanchor='center',
                                    y=1,
                                    yanchor='top',
                                    font=dict(size=24)
                                ),
                        legend=dict(
                                    orientation="h",      
                                    yanchor="top",
                                    y=-0.18,               
                                    xanchor="center",
                                    x=0.5                 
                                ),
                        margin=dict(l=40, r=40, t=60, b=100)
                    )
                    fig.add_annotation(
                        text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)",
                        xref="paper", yref="paper",
                        x=0, y=-0.28, 
                        showarrow=False,
                        xanchor="left",
                        yanchor="top",
                        font=dict(
                            size=12,
                            color="#666666"
                        )
                    )
                    with st.container(border=True):
                        col_left, col_center, col_right = st.columns((0.5, 9, 0.5))
                        with col_center:
                            st.plotly_chart(fig, width='content')
if formato == 'temp':
    if not db_esquerda.empty and not db_direita.empty:
        frames = pd.concat([db_esquerda, db_direita])
        gp = frames.groupby(by='DT_NOTIFIC',as_index=False)[[local, opt1]].value_counts()

    if opt1_filtro:
        gp = gp[gp[opt1] == opt1_filtro]
    else:
        gp = gp.groupby(by=['DT_NOTIFIC', local], as_index=False)['count'].sum()

    if option_tempo == 'Dia':
        gp['DT_NOTIFIC'] = gp['DT_NOTIFIC'].dt.day.sort_index()
        gp = gp.groupby(by=['DT_NOTIFIC', local], as_index=False)['count'].sum()
    elif option_tempo == 'Mês':
        gp['DT_NOTIFIC'] = gp['DT_NOTIFIC'].dt.month
        gp = gp.groupby(by=['DT_NOTIFIC', local], as_index=False)['count'].sum()
        gp['DT_NOTIFIC'] = gp['DT_NOTIFIC'].map(ordem_meses)
    else:
        gp['DT_NOTIFIC'] = gp['DT_NOTIFIC'].dt.year
        gp = gp.groupby(by=['DT_NOTIFIC', local], as_index=False)['count'].sum()
        option_tempo = 'Ano'


    fig = px.line(gp, x = 'DT_NOTIFIC', y = 'count', 
                   color=local, color_discrete_map={local_esquerda: '#1f77b4', local_direita: '#ff7f0e'}, 
                   category_orders={local: [local_esquerda, local_direita]},
                   hover_name=local, hover_data={local:False},
                   markers=True, labels = {'DT_NOTIFIC': option_tempo, 'count': 'Quantidade de notificações'}, 
                   height = 500, width = 1000, template = 'gridon')
    fig.update_layout(margin=dict(b=100))
    fig.add_annotation(
        text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)",
        xref="paper", yref="paper",
        x=-0.1, y=-0.15, 
        showarrow=False,
        xanchor="left",
        yanchor="top",
        font=dict(
            size=12,
            color="#666666"
        )
    )
    st.plotly_chart(fig, width='stretch')