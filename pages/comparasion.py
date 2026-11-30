import pandas as pd
import streamlit as st
import plotly.express as px
from load_data import load_data
from pie import pie_tipo
from sd import side
import math
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Data_Trans_MA",
                   page_icon="🏳️‍⚧️",
                   layout='wide')

db = load_data()
db, db_sem_tempo = side(db, True, False, False, False)[0:2]
db_local1, db_local2 = [pd.DataFrame(), pd.DataFrame()]
teste = 0
teste2 = 0
opcoes_display = {
    'abs' : 'Comparativa :material/bar_chart:', 
    'porc' : 'Proporcional :material/pie_chart:', 
    'temp' : 'Temporal :material/monitoring:'
}
options = list(db.columns[1:])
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
    default='REGIAO'
)

col1, col2 = st.sidebar.columns((2))
with col1:
    if local == 'REGIAO':
        teste = st.selectbox('Primeira região:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=0)
        db_local1 = db[db[local] == teste]

    if local == 'SG_UF_NOT':
        teste = st.selectbox('Primeiro Estado:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=list(pd.unique(db[local].dropna())).index('SP'))
        db_local1 = db[db[local] == teste]

    if local == 'ID_MUNICIP':
        teste = st.selectbox('Primeira Cidade:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=list(pd.unique(db[local].dropna())).index('São Paulo'))
        db_local1 = db[db[local] == teste]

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
        teste2 = st.selectbox('Segunda Região:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=1,
                                    key='select_regiao_2')
        db_local2 = db[db[local] == teste2]

    if local == 'SG_UF_NOT':
        teste2 = st.selectbox('Segundo Estado:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=list(pd.unique(db[local].dropna())).index('MG'),
                                    key='select_estado_2')
        db_local2 = db[db[local] == teste2]

    if local == 'ID_MUNICIP':
        teste2 = st.selectbox('Segunda Cidade:',
                                    pd.unique(db[local].dropna()),
                                    placeholder='Aguarando seleção...',
                                    index=list(pd.unique(db[local].dropna())).index('Belo Horizonte'),
                                    key='select_cidade_2')
        db_local2 = db[db[local] == teste2]

# Main Page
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

        if opt1:
            options = list(db.columns[1:])
            options.remove(opt1)
        else:
            options = list(db.columns[1:])

    with t2:
        opt2 = st.selectbox('Qual a opção 2?',
                            options=options,
                            width='stretch',
                            # index=list(db.columns[1:]).index(opt1),
                            index=None,# list(filtered_df.columns[1:]).index('CS_RACA'),
                            placeholder='Aguardando seleção...')

    with t3:
        opt1_filtro = st.multiselect('Filtro:',
                                options=pd.unique(db[opt1].dropna()),
                                default=None,
                                help='O filtro só será aplicado caso a opção 2 esteja preenchida')
else:
    coluna1, coluna2, coluna3 = st.columns((3))
    with coluna1:
        opt1 = st.selectbox('O que você deseja comparar?',
                            options=db.columns[1:],
                            width='stretch',
                            index=list(db.columns[1:]).index('IDENT_GEN'),
                            placeholder='Aguardando seleção...')
    with coluna2:
        opt1_filtro = st.selectbox('Filtro:',
                                options=pd.unique(db[opt1].dropna()),
                                index=None)
    with coluna3:
        option_tempo = 'Ano'
        option_tempo = st.pills(
        'Qual período deseja analisar?',
        options=['Dia', 'Mês', 'Ano'],
        width = 'stretch',
        default='Ano'
        )

db_local = [db_local1, db_local2]
testes = [teste, teste2]
c = st.columns((2))
for i, col in enumerate(c):
    with col:
        if teste and teste2 and formato != 'temp':
            st.title(testes[i], text_alignment='center')
            if formato == 'abs':
                if opt1 and not opt2:
                    gp = db_local[i].groupby(by=[opt1], as_index=False)[opt1].value_counts()

                    fig = px.bar(gp,
                                x = opt1,
                                y ='count',
                                color = opt1,
                                # barmode='group',
                                # text=''
                                # labels = {'CS_RACA': 'Etnia', 'count': 'nᵒ de casos'},
                                hover_name=opt1,
                                hover_data={opt1: False},
                                template = 'seaborn')
                    titulo = f'nᵒ de casos por {opt1}'
                else:
                    gp = db_local[i].groupby(by=[opt1], as_index=False)[opt2].value_counts()
                    titulo = f'{opt1} por {opt2}'
                    if opt1_filtro:
                        gp = gp[gp[opt1].isin(opt1_filtro)]
                    print(gp)

                    fig = px.bar(gp,
                                x = opt1,
                                y ='count',
                                color = opt2,
                                barmode='group',
                                # text=''
                                # labels = {'CS_RACA': 'Etnia', 'count': 'nᵒ de casos'},
                                hover_name=opt1,
                                hover_data={opt1: False},
                                template = 'seaborn')
                    
                fig.update_layout(title=dict(
                                    text=f'{titulo}',
                                    x=0.5,
                                    xanchor='center',
                                    y=1,
                                    yanchor='top',
                                    font=dict(size=24)
                                ),
                                legend=dict(
                                    title_text=None,
                                    orientation="h",      
                                    yanchor="top",
                                    y=-0.5,               
                                    xanchor="center",
                                    x=0.5,
                                    font=dict(size=11),
                                    entrywidth=100,
                                    entrywidthmode='pixels'                
                                            ))
                with st.container(border=True):
                    col_left, col_center, col_right = st.columns((0.5, 9, 0.5))
                    with col_center:
                        st.plotly_chart(fig, use_container_width=True, height=400)

            if formato == 'porc':
                if opt1 and not opt2:
                    gp2 = db_local[i].groupby(by=[opt1], as_index=False)[opt1].value_counts()
                    # print(gp2)
                    fig = px.pie(gp2, values='count', names=opt1, template='plotly_dark')
                    fig.update_traces(text=gp2[opt1], textposition='inside')
                    fig.update_layout(title=dict(
                                        text=f'nᵒ de casos por {opt1}',
                                        x=0.5,
                                        xanchor='center',
                                        font=dict(size=24)
                                    ),
                                    legend=dict(
                                        orientation="h",      
                                        yanchor="bottom",
                                        y=-0.15,               
                                        xanchor="center",
                                        x=0.5                 
                                    ),
                                    margin=dict( t=60, b=30, l=20, r=20))
                    with st.container(border=True):
                        col_left, col_center, col_right = st.columns((0.5, 9, 0.5))
                        with col_center:
                            st.plotly_chart(fig, width='content')
                else:
                    gp = db_local[i].groupby(by=[opt1], as_index=False)[opt2].value_counts()
                    
                    if opt1_filtro:
                        gp = gp[gp[opt1].isin(opt1_filtro)]

                    n_cols = min(len(list(pd.unique(gp[opt1]))), 3)
                    n_rows=math.ceil(len(list(pd.unique(gp[opt1])))/n_cols)
                    # print(f'-------------{n_cols}, {n_rows}')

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
                    with st.container(border=True):
                        col_left, col_center, col_right = st.columns((0.5, 9, 0.5))
                        with col_center:
                            st.plotly_chart(fig, width='content')
if formato == 'temp':
    if not db_local1.empty and not db_local2.empty:
        # print(f'1-------------------> {db_local1[local]}')
        # print(f'2-------------------> {db_local2[local]}')

        # fig2 = px.line(gp_line, 
        #             x = gp_line.index, 
        #             y = gp_line,
        #             labels = {'x': f'{option_tempo}', 'count': 'nᵒ de casos',},
        #             height = 500, width = 1000, template = 'plotly', markers=True, title=f'Quantidade de notificações por {option_tempo}')
        # fig2.update_xaxes(tickmode='linear',
        #                   dtick=1)
        # st.plotly_chart(fig2, width='stretch') 
    
        frames = pd.concat([db_local1, db_local2])
        gp = frames.groupby(by='DT_NOTIFIC',as_index=False)[[local, opt1]].value_counts()
        # print(f'Mix-------------------> {gp}')

    if opt1:
            #gp_state_quantity = gp.groupby(by=['NU_ANO', local], as_index=False)[opt1].value_counts()
            # print(gp_state_quantity)
            if opt1_filtro:
                gp = gp[gp[opt1] == opt1_filtro]
            else:
                # gp = gp.groupby(by=['NU_ANO', local], as_index=False)['count'].sum()
                gp = gp.groupby(by=['DT_NOTIFIC', local], as_index=False)['count'].sum()
    else:
            gp_state_quantity = db.groupby(by=[opt1], as_index=False)[opt1].value_counts()

    if option_tempo == 'Dia':
        gp['DT_NOTIFIC'] = gp['DT_NOTIFIC'].dt.day.sort_index()# .dt.day.value_counts().sort_index()
        gp = gp.groupby(by=['DT_NOTIFIC', local], as_index=False)['count'].sum()
    elif option_tempo == 'Mês':
        gp['DT_NOTIFIC'] = gp['DT_NOTIFIC'].dt.month# .sort_values().map(ordem_meses)
        gp = gp.groupby(by=['DT_NOTIFIC', local], as_index=False)['count'].sum()
        gp['DT_NOTIFIC'] = gp['DT_NOTIFIC'].map(ordem_meses)
    else:
        gp['DT_NOTIFIC'] = gp['DT_NOTIFIC'].dt.year# .value_counts().sort_index()
        gp = gp.groupby(by=['DT_NOTIFIC', local], as_index=False)['count'].sum()
        option_tempo = 'Ano'
    pd.set_option('display.max_rows', None)
    print(f'---------------------{gp}')
    # print(gp_extra)

    fig2 = px.line(gp, x = 'DT_NOTIFIC', y = 'count', 
                   color=local, color_discrete_map={teste: '#1f77b4', teste2: '#ff7f0e'}, category_orders={local: [teste, teste2]},
                   hover_name=local, hover_data={local:False},
                   markers=True, labels = {'DT_NOTIFIC': option_tempo, 'count': 'Quantidade de notificações'}, height = 500, width = 1000, template = 'gridon')
    st.plotly_chart(fig2, width='stretch') 
        # # Gráficos de pizza
        # if not db_local1.empty:
        #     with st.expander('Gráficos de Pizza'):
        #         pie_tipo(db_local1, 'viol')
        #         pie_tipo(db_local1, 'sex')
        #         pie_tipo(db_local1, 'def')
        #         pie_tipo(db_local1, 'meio')
        #         pie_tipo(db_local1, 'procedimento')
        #         pie_tipo(db_local1, 'relacao')
        # print('Aguarde...')

# with c[1]:
#     if teste2:
#         st.title(teste2, text_alignment='center')
    # # Gráficos de pizza
    # if not db_local2.empty:
    #     with st.expander('Gráficos de Pizza'):
    #         pie_tipo(db_local2, 'viol')
    #         pie_tipo(db_local2, 'sex')
    #         pie_tipo(db_local2, 'def')
    #         pie_tipo(db_local2, 'meio')
    #         pie_tipo(db_local2, 'procedimento')
    #         pie_tipo(db_local2, 'relacao')
    # print('Aguarde...')

# # Análise Temporal
# st.title('Análise Temporal', text_alignment='center')
# if not db_local1.empty and not db_local2.empty:
#     # print(f'1-------------------> {db_local1[local]}')
#     # print(f'2-------------------> {db_local2[local]}')
#     frames = pd.concat([db_local1, db_local2])
#     gp = frames.groupby(by='NU_ANO',as_index=False)[local].value_counts()
#     # print(f'Mix-------------------> {gp}')


#     fig2 = px.line(gp, x = 'NU_ANO', y = 'count', color=local, markers=True,
#                     labels = {'count': 'Amount'},
#                     height = 500, width = 1000, template = 'gridon')
#     st.plotly_chart(fig2, width='stretch') 

#     # pie_tipo(frames, 'relacao')

# print(f'------------------------{teste2}')
# print(opt1_1)
# gp_state_quantity = gp.groupby(by=['NU_ANO', local], as_index=False)['count'].sum()
# print(gp)