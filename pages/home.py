import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import warnings
from src.database.load_data import load_data, load_data_prev, load_data_num
from src.ui.sd import side
warnings.filterwarnings('ignore')

st.set_page_config(page_title="Data_Trans_MA",
                   page_icon="🏳️‍⚧️",
                   layout='wide')
# st.markdown(
#     """
#     <style>
#     .stApp {
#         background: linear-gradient(to right, #5bcefa, #000000, #F5A9B8);
#         background-attachment: fixed;
#     }
#     </style>
#     """,
#     unsafe_allow_html=True
# )

# st.markdown(
#     """
#     <h1 style="
#         display: inline-block;
#         background: linear-gradient(to right, #5bcefa, #ffffff, #F5A9B8);
#         background-clip: text;
#         -webkit-background-clip: text;
#         -webkit-text-fill-color: transparent;
#         font-size: 3rem;
#         font-weight: bold;
#     ">
#         DaTrans
#     </h1>
#     <style>
#              div.block-container{padding-top:3.5rem;}
#      </style>
#     """,
#     unsafe_allow_html=True
# )

st.markdown(
    """
    <style>
        div.block-container {
            padding-top: 3.5rem;
        }
        
        .title-container {
            display: inline-flex;
            align-items: baseline;
            gap: 8px;
        }
        
        .title-text {
            background: linear-gradient(to right, #00b7ff, #fb90a9);
            background-clip: text;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 3rem;
            font-weight: bold;
            margin: 0;
            line-height: 1;
        }

        /* Estilização do botão de ajuda (?) */
        .help-tooltip {
            position: relative;
            display: inline-block;
            cursor: pointer;
            color: #a3a8b4;
            font-size: 0.9rem;
            border: 1.5px solid #a3a8b4;
            border-radius: 50%;
            width: 18px;
            height: 18px;
            text-align: center;
            line-height: 15px;
            font-weight: bold;
            user-select: none;
        }

        /* Caixa de texto ao passar o mouse */
        .help-tooltip .tooltip-text {
            visibility: hidden;
            width: max-content;
            max-width: 300px;
            background-color: #262730;
            color: #fff;
            text-align: center;
            padding: 6px 10px;
            border-radius: 4px;
            font-size: 0.8rem;
            font-weight: normal;
            position: absolute;
            z-index: 10;
            bottom: 125%;
            left: 50%;
            transform: translateX(-50%);
            opacity: 0;
            transition: opacity 0.2s;
            box-shadow: 0px 2px 6px rgba(0,0,0,0.3);
            pointer-events: auto; /* Permite clicar no link dentro da caixa */
        }

        /* Mantém o tooltip visível ao passar o mouse sobre ele próprio */
        .help-tooltip:hover .tooltip-text {
            visibility: visible;
            opacity: 1;
        }

        /* Estilização do link dentro do tooltip */
        .tooltip-text a {
            color: #5bcefa;
            text-decoration: underline;
            word-break: break-all;
        }

        .tooltip-text a:hover {
            color: #ffffff;
        }
    </style>

    <div class="title-container">
        <h1 class="title-text">DaTrans MA</h1>
        <div class="help-tooltip">?
            <span class="tooltip-text">
                Todos os dados foram retirados do SINAN 
                (<a href="https://datasus.saude.gov.br/transferencia-de-arquivos/" target="_blank" rel="noopener noreferrer">DATASUS</a>)
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

db_prev = load_data_prev()
db_num, db_prev_num = load_data_num()
pd.set_option('display.max_columns', None)
print('DB_NUM')
print(db_num.head(n=3))
print(db_num.shape)
pd.reset_option('display.max_rows')

# st.title('', help='OIE')

st.logo('C:/Users/paulo/Downloads/DaTrans/assets/bandeira.png')

# with st.sidebar:
#     selection = option_menu(
#         menu_title=None,
#         options=['Home', 'Comparasion', 'Other'],
#         default_index=0,
#         # orientation='horizontal'
#     )

fl = None # st.file_uploader(":file_folder: Upload a file", type=(["csv", "xlxs"]))

if fl is not None:
    filename = fl.name
    st.write(filename)
    db = pd.read_csv(filename, encoding='iso-8859-1')
else:
    db = load_data()


pd.set_option('display.max_columns', None)
print(db.head(n=3))
print(db.shape)
pd.reset_option('display.max_rows')
#x = db['DT_NOTIFIC'].dt.month_name().value_counts()
# print(x.reindex(ordem_meses))

db, db_sem_tempo, filtered_df, region, state, city = side(db)

# Blocos de informação

met1, met2 = st.columns((2))
gp = filtered_df.groupby(by=['NU_ANO'], as_index=False)['NU_ANO'].value_counts()
gp2 = filtered_df.groupby(by=['NU_ANO'], as_index=False)['NU_IDADE_N'].mean()
gp3 = filtered_df.groupby(by=['NU_ANO'], as_index=False)['LOCAL_OCOR'].value_counts()
gp3 = gp3[gp3['LOCAL_OCOR'] == filtered_df['LOCAL_OCOR'].value_counts().index[0]]
gp4 = filtered_df.groupby(by=['NU_ANO'], as_index=False)['IDENT_GEN'].value_counts()
gp4_5 = db_sem_tempo.groupby(by=['NU_ANO'], as_index=False)['IDENT_GEN'].value_counts()
gpt_tot = gp4_5['count'].sum()
gp4 = gp4[gp4['IDENT_GEN'] == filtered_df['IDENT_GEN'].value_counts().index[0]]
option = 'Brasil'

if region:
    option = filtered_df.iloc[0, filtered_df.columns.get_indexer(['REGIAO'])[0]]
if state:
    option = filtered_df.iloc[0, filtered_df.columns.get_indexer(['SG_UF_NOT'])[0]]
if  city:
    option = filtered_df.iloc[0, filtered_df.columns.get_indexer(['ID_MUNICIP'])[0]]

with met1:
    try:
        delta = f'{gp.iloc[-1, gp.columns.get_indexer(['count'])[0]] - gp.iloc[-2, gp.columns.get_indexer(['count'])[0]]}'
    except Exception as e:
        delta = 0
    st.metric(label='Quantidade de Notificações (Total)', 
                      value=f'{filtered_df.shape[0]}',
                      border=True,
                      delta= delta,
                      delta_color='inverse', 
                      chart_data=gp['count'],
                      chart_type="line",
                      help='Diferença registrada em relação ao ano anterior')

    try:
        delta = f'{gp2.iloc[-1, gp2.columns.get_indexer(['NU_IDADE_N'])[0]] - gp2.iloc[-2, gp2.columns.get_indexer(['NU_IDADE_N'])[0]]:.2f}'
    except Exception as e:
        delta = 0    
    st.metric(label=f'{option} - Idade Média', 
                  value=f'{round(filtered_df['NU_IDADE_N'].mean())} anos',
                  border=True,
                  delta= delta,
                  delta_color='off',
                  chart_data=gp2['NU_IDADE_N'],
                  chart_type="line")

with met2:
    try:
        delta = f'{gp3.iloc[-1, gp3.columns.get_indexer(['count'])[0]] - gp3.iloc[-2, gp3.columns.get_indexer(['count'])[0]]}'
    except Exception as e:
        delta = 0   
    st.metric(label=f'Local de maior ocorrência: {filtered_df['LOCAL_OCOR'].value_counts().index[0]}', 
                  value=f'{gp3['count'].sum()} notificações',
                  border=True,
                   delta= delta,
                   delta_color='inverse',
                   chart_data=gp3['count'],
                   chart_type="line"
                )

    try:
        delta = (gp4.iloc[-1, gp4.columns.get_indexer(['count'])[0]] - gp4.iloc[-2, gp4.columns.get_indexer(['count'])[0]]).sum()/gpt_tot
    except Exception as e:
        delta = 0   
    st.metric(label=f'Identidade de gênero com maior ocorrência: {filtered_df['IDENT_GEN'].value_counts().index[0]}', 
                  value=f'{(gp4['count'].sum()/gpt_tot)*100:.2f}% das notificações',
                  border=True,
                   delta= f'{delta*100:.2f}%',
                   delta_color='inverse',
                   chart_data=gp4['count'],
                   chart_type="line"
                   )

# Gráficos de Barra

category_df = filtered_df.groupby(by=['IDENT_GEN'],
                                  as_index=False)['NU_IDADE_N'].mean()
category_df2 = filtered_df.groupby(by=['REGIAO'],
                                   as_index=False)['IDENT_GEN'].value_counts()

ct_df = filtered_df.groupby(by='SG_UF_NOT',
                            as_index=False)['SG_UF_NOT'].value_counts()
ct_df2 = db.groupby(by='SG_UF_NOT',
                    as_index=False)['SG_UF_NOT'].value_counts()
z1, z2 = st.columns((2))
with z1:
        st.subheader('Idade por identidade de gênero', text_alignment="center")
        fig = px.bar(category_df,
                    x = 'IDENT_GEN',
                    y ='NU_IDADE_N',
                    color='IDENT_GEN',
                    # text=''
                    template='plotly_dark', 
                    labels={'IDENT_GEN': 'Identidade de Gênero', 'NU_IDADE_N': 'Média de idade'})
        st.plotly_chart(fig, use_container_width=True, height=300)

with z2:
    st.subheader('Notificações por estado', text_alignment='center')

    fig = px.bar(
        ct_df,
        x='count', 
        y='SG_UF_NOT',
        color='SG_UF_NOT',
        orientation='h', 
        template="seaborn",
        labels={'count': 'quantidade de notificações', 'SG_UF_NOT': 'UF'},
    )
    fig.update_traces(showlegend=False, selector=dict(type='bar'))

    if not db['REGIAO'].equals(filtered_df['REGIAO']):
        fig.add_vline(
                x=ct_df['count'].mean(),
                line_dash='dash',
                line_color='red',
                line_width=2,
                layer='above',
                annotation_text=f'{ct_df["count"].mean():.2f}',
                annotation_position='top right')

        fig.add_trace(
                go.Scatter(
                    x=[None], y=[None],
                    mode='lines',
                    line=dict(color='red', dash='dash', width=2),
                    name=f'Média regional'
                )
            )
    
    fig.add_vline(
        x=ct_df2['count'].mean(),
        line_dash='dot',
        line_color='black',
        line_width=2,
        layer='above',
        annotation_text=f'{ct_df2["count"].mean():.2f}',
        annotation_position='top right'
    )

    fig.add_trace(
            go.Scatter(
                x=[None], y=[None],
                mode='lines',
                line=dict(color='white', dash='dot', width=2),
                name=f'Média nacional'
            )
    )

    fig.update_layout(
        showlegend=True,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        )
    )
    st.plotly_chart(fig, width='stretch', height=300)

gp_cs_raca = filtered_df.groupby(by=['CS_RACA'],
                                as_index=False)['CS_RACA'].value_counts().sort_values(by=['count'])

st.subheader('Divisão por Etnia', text_alignment="center")
fig = px.bar(gp_cs_raca,
              x = 'CS_RACA',
              y ='count',
              color = 'CS_RACA',
              # text=''
              labels = {'CS_RACA': 'Etnia', 'count': 'nᵒ de casos'},
              template = 'seaborn')
st.plotly_chart(fig, use_container_width=True, height=300)

col1, col2 = st.columns((2))

with col1:
    st.subheader('Top 5 estados com mais casos', text_alignment='center')

    gp_UF = db.groupby(by='SG_UF_NOT', as_index=False)['SG_UF_NOT']\
            .value_counts()\
            .sort_values(by=['count'], ascending=False)
    gp_UF = gp_UF.iloc[0:5, gp_UF.columns.get_indexer(['SG_UF_NOT', 'count'])]

    fig = px.bar(
        gp_UF,
        x='count', 
        y='SG_UF_NOT',
        color='SG_UF_NOT',
        orientation='h', 
        template="seaborn"
    )
    st.plotly_chart(fig, width='stretch', height=300)

with col2:
    st.subheader('Top 5 estados com menos casos', text_alignment='center')

    gp_UF = db.groupby(by='SG_UF_NOT', as_index=False)['SG_UF_NOT']\
            .value_counts()\
            .sort_values(by=['count'], ascending=True)
    gp_UF = gp_UF.iloc[:5, gp_UF.columns.get_indexer(['SG_UF_NOT', 'count'])]

    fig = px.bar(
        gp_UF,
        x='count', 
        y='SG_UF_NOT',
        color='SG_UF_NOT',
        orientation='h', 
        template="seaborn"
    )
    st.plotly_chart(fig, width='stretch', height=300)

# Gráficos de linha

ordem_meses = {
    1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril', 5: 'Maio', 6: 'Junho',
    7: 'Julho', 8: 'Agosto', 9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
}

with st.container(border=True):
    st.subheader('Quantidade de notificações por mês', text_alignment='center')
    filtered_df['month_year'] = filtered_df['DT_NOTIFIC'].dt.to_period('M')
    filtered_df = filtered_df.sort_values(by=['month_year'])
    category_df3 = filtered_df.groupby(by=filtered_df['month_year'].dt.strftime('%Y : %m'), as_index=False)['VIOL_FISIC'].value_counts()
    category_df3['month_year'] = category_df3['month_year'].str[:-2] +  category_df3['month_year'].str[-2:].astype(int).map(ordem_meses).astype(str)
    filt_cat_df3 = category_df3[category_df3['VIOL_FISIC'] == 'Sim'].copy()

    fig2 = px.line(filt_cat_df3, x = 'month_year', y = 'count',
                    labels = {'count': 'Amount'},
                    height = 500, width = 1000, template = 'gridon')
    st.plotly_chart(fig2, width='stretch') 

with st.container(border=True):
    option_tempo = 'Ano'
    option_tempo = st.segmented_control(
    'Qual período deseja analisar a quantidade de notificações?',
    options=['Dia', 'Mês', 'Ano'],
    width = 'stretch',
    )

    if option_tempo == 'Dia':
        gp_line = filtered_df['DT_NOTIFIC'].dt.day.value_counts().sort_index()
    elif option_tempo == 'Mês':
        gp_line = filtered_df['DT_NOTIFIC'].dt.month.value_counts().sort_index().rename(index=ordem_meses)
    else:
        gp_line = filtered_df['DT_NOTIFIC'].dt.year.value_counts().sort_index()
        option_tempo = 'Ano'

    fig2 = px.line(gp_line, 
                x = gp_line.index, 
                y = gp_line,
                labels = {'x': f'{option_tempo}', 'count': 'nᵒ de casos',},
                height = 500, width = 1000, template = 'plotly', markers=True, title=f'Quantidade de notificações por {option_tempo}')
    fig2.update_xaxes(tickmode='linear',
                      dtick=1)
    st.plotly_chart(fig2, width='stretch') 

# Create a tree-map based on REGIAO, SG_UF_NOT and ID_MUNICIP
st.subheader('Visão Hierárquica')
df_treemap = filtered_df.dropna(subset=['REGIAO', 'SG_UF_NOT', 'ID_MUNICIP']).copy()
# print(df_treemap[ 'ID_MUNICIP'])
fig3 = px.treemap(df_treemap, path=['REGIAO', 'SG_UF_NOT', 'ID_MUNICIP'], 
                  values='NU_IDADE_N', hover_data='NU_IDADE_N',
                  color='SG_UF_NOT', width=800, height=650)
st.plotly_chart(fig3, width='stretch')

c1, c2 = st.columns((2))

with c1:
    option_viol = st.selectbox(
        'Selecione o tipo de violência:',
        options=['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF', 
                 'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR'],
        index=None,
        placeholder='Aguardando seleção...'
    )


    option_lugar = st.segmented_control(
        'Selecione o tipo de local:',
        options=['REGIAO', 'SG_UF_NOT', 'ID_MUNICIP']
    )

    if option_viol and option_lugar:
        category_df4 = db.groupby(by=[option_lugar],
                                        as_index=False)[option_viol].value_counts()
        category_df4 = category_df4[category_df4[option_viol] == 'Sim']
        fig = px.pie(category_df4, values='count', names=option_lugar, template='plotly_dark')
        fig.update_traces(text=category_df4[option_lugar], textposition='inside')
        st.plotly_chart(fig, width='content')
    else:
        st.write('Escolha uma opção válida para gerar o gráfico')

with c2:
    option_def = st.selectbox(
        'Selecione o tipo de deficiência:',
        options=['DEF_FISICA', 'DEF_MENTAL', 'DEF_VISUAL', 'TRAN_MENT', 'TRAN_COMP', 'DEF_OUT'],
        index=None,
        placeholder='Aguardando seleção...'
    )

    if option_def:
        ct_df = filtered_df.groupby(by=option_def,
                                as_index=False)[option_def].value_counts()
        
        # print(ct_df)
        fig = px.bar(
        ct_df,
        x=option_def, 
        y='count',
        color=option_def,
        # orientation='h', 
        template="seaborn"
        )
        st.plotly_chart(fig, width='stretch', height=500)
    else:
        st.write('Por favor selecione a categoria que deseja.')

# Download original Dataset
csv = filtered_df.to_csv(index=False).encode('iso-8859-1')
st.sidebar.download_button('Baixar arquivo', data=csv, file_name='Data_Trans_MA.csv', mime='text/csv', 
                           help='Baixe o arquivo com todos os dados baseado no filtro que aplicou',  type='primary')

viols = ['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF', 
         'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR']
teste = pd.DataFrame()

for i in viols:
    a = filtered_df.groupby(by=['NU_ANO'], as_index=False)[i].value_counts()
    a = a[a[i] == 'Sim'].copy()
    if i == viols[0]:
        teste['ano'] = a['NU_ANO'].values
    teste[i] = a['count'].astype(int).values

# print(teste)
# print(teste.iloc[:, 1:].sum(axis=0).index)

fig = px.pie(teste, values=teste.iloc[:, 1:].sum(axis=0), names=teste.iloc[:, 1:].sum(axis=0).index, template='plotly_dark')
fig.update_traces(text=teste.iloc[:, 1:].sum(axis=0).index, textposition='inside')
st.plotly_chart(fig, width='content')

# print(filtered_df.groupby(by=['NU_ANO'], as_index=False)['SG_UF_NOT'].value_counts())

# db['uf_municipio'] = db['SG_UF_NOT'] + ' - ' + db['ID_MUNICIP']
# pd.reset_option('display.max_rows')
# print(db[['ID_MUNICIP', 'ID_MUNICIP_COD']])
# print(db['ID_MUNICIP_COD'].isna().sum())

# new_dict = {}
# new_dict_num = {}
# with open('C:/Users/paulo/Downloads/teste/municipios.json', 'r', encoding='utf-8') as file:
#     data = json.load(file)
# for i in range(len(data['data'])):
#     new_dict[str(data['data'][i]['Codigo'])[:-1]] = data['data'][i]['Nome']
#     new_dict_num[str(data['data'][i]['Nome'])[:-1]] = data['data'][i]['Codigo']
# print(f'--------------------------------> {new_dict_num}')

# teste = db[db['ID_MUNICIP_COD'].astype(str) == '2412005']
# print(teste[['ID_MUNICIP', 'SG_UF_NOT', 'SG_UF_NOT_2']])

# print(f'DELTA: {gp4.iloc[-1, gp4.columns.get_indexer(['count'])[0]] - gp4.iloc[-2, gp4.columns.get_indexer(['count'])[0]]} | TOTAL: {gpt_tot}')
# print(f'gp4_5: {gp4_5}')