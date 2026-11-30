import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from load_data import load_data, load_data_prev, load_data_num
from classification import classification
from regression import regression
from sd import side
from scipy.stats import chi2_contingency
import inequality.gini as gi

def cramers_v(x, y):
    # Create a contingency table
    contingency_table = pd.crosstab(x, y)
    chi2_statistic, p_value, dof, expected = chi2_contingency(contingency_table)
    n = contingency_table.sum().sum()

    phi2 = chi2_statistic / n
    r, k = contingency_table.shape
    phi2corr = max(0, phi2 - ((k - 1) * (r - 1)) / (n - 1))
    k_corr = k - (k - 1) * (k - 2) / (n - 1)
    r_corr = r - (r - 1) * (r - 2) / (n - 1)
    v = np.sqrt(phi2corr / min(k_corr - 1, r_corr - 1))
    return v

st.set_page_config(page_title="Data_Trans_MA",
                   page_icon="🏳️‍⚧️",
                   layout='wide')

db = load_data()
db_num, db_prev_num = load_data_num()
db = side(db, False, False, False, False)[0]
categoria = None
options = [item for item in list(db.columns) 
           if item not in ['DT_NOTIFIC', 'NU_ANO', 'SG_UF_NOT', 'ID_MUNICIP', 'ID_MUNICIP_COD', 'REGIAO']]
options.insert(0, 'Quantidade geral de Notificações')
segundo = None
viols = ['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF', 
         'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR']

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

# Sidebar
# local = st.sidebar.segmented_control(
#     'Recorte Geográfico:',
#     options=[# 'REGIAO', 
#              'SG_UF_NOT', 
#              # 'ID_MUNICIP'
#              ],
#     format_func={# 'REGIAO': 'Região', 
#                  'SG_UF_NOT': 'UF', 
#                  # 'ID_MUNICIP': 'Cidade'
#                  }.get,
#     width = 'stretch',
#     default='SG_UF_NOT'
# )

# categoria = st.sidebar.selectbox('O que deseja analisar?',
#                               options=options,
#                               placeholder='Aguarando seleção...',
#                               index=None)

# if not categoria:
#    primeiro = 'NU_ANO'
#    segundo = ['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 
#               'VIOL_TRAF', 'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR']
#    titulo = 'Brasil'
# else:
#     primeiro = local
#     segundo = ['NU_ANO', 'LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 
#                'VIOL_TRAF', 'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR']
    
# if local == 'REGIAO':
#     # primeiro = local
#     filtro = st.sidebar.selectbox('Qual a(s) região(ões)?',
#                                 pd.unique(db[local].dropna()),
#                                 placeholder='Aguarando seleção...',
#                                 index=None)

# if local == 'SG_UF_NOT':
#     # primeiro = local
#     filtro_local = st.sidebar.selectbox('Qual o estado?',
#                                 pd.unique(db[local].dropna()),
#                                 placeholder='Aguarando seleção...',
#                                 index=None)

# if local == 'ID_MUNICIP':
#     # primeiro = local
#     filtro_local = st.sidebar.selectbox('Qual a cidade?',
#                                 pd.unique(db[local].dropna()),
#                                 placeholder='Aguarando seleção...',
#                                 index=None)

# Main Page
opcoes_display = {
    'disc' : 'Valores discretos (classes) :material/shape_line:', 
    'cont' : 'Valores contínuos (números) :material/pin:', 
}

formato = st.segmented_control(
    'O que deseja prever?',
    options=list(opcoes_display.keys()),
    format_func=lambda x: opcoes_display.get(x, x),
    width = 'stretch',
    default='disc'
)

if formato == 'disc':
    with st.expander('Análise Preditiva'):
        opt_pred = ['LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF',
                    'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR', 'AG_FORCA', 
                    'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE', 'AG_ENVEN', 'AG_FOGO', 'AG_AMEACA', 
                    'AG_OUTROS']
        opcoes_modelo = {
            'LGBM' : 'LightGBM', 
            'CAT' : 'CatBoost', 
            'RF' : 'Random Forest'
        }
        z1, z2 = st.columns((2))
        with z1:
            pred = st.selectbox('Qual coluna você deseja prever?',
                                options=opt_pred,
                                index=None,
                                placeholder='Aguardando seleção...',
                                width='stretch')
        with z2:
            modelo = st.segmented_control('Qual algoritmo você deseja utilizar?',
                                          options=list(opcoes_modelo.keys()),
                                          format_func=lambda x: opcoes_modelo.get(x, x),
                                          default=None,
                                          width='stretch')

        if pred and modelo:
            classification(db_num, modelo, pred)
elif formato == 'cont':
    filtro_local = st.sidebar.selectbox('Qual estado deseja analisar?',
                                pd.unique(db['SG_UF_NOT'].dropna()),
                                placeholder='Aguarando seleção...',
                                index=None)
    with st.expander('Análise Preditiva'):
        z1, z2 = st.columns((2))
        with z1:
            reg_cat_filtro = st.selectbox('O que deseja filtrar?',
                                                options=pd.unique(db_num.iloc[:, 2:].columns),
                                                placeholder='Aguarando seleção...',
                                                index=None)
        with z2:
            if reg_cat_filtro:
                reg_filtro = st.selectbox('Filtro',
                                                options=pd.unique(db_num[reg_cat_filtro].dropna()),
                                                placeholder='Aguarando seleção...',
                                                index=None)

        opcoes_modelo = {
            'HGBR' : 'Hist Gradient Boosting', 
            'KNN' : 'K Nearest Neighbors', 
            'MLP' : 'Multi Layer Perceptron'
        }
        modelo = st.segmented_control('Qual algoritmo você deseja utilizar?',
                                        options=list(opcoes_modelo.keys()),
                                        format_func=lambda x: opcoes_modelo.get(x, x),
                                        default='HGBR',
                                        width='stretch')

        if reg_cat_filtro:
            regression(db_num, db_prev_num, reg_cat_filtro, reg_filtro, filtro_local, modelo)

with st.expander('Análise Estatística Descritiva'):
    analise = st.segmented_control(
        'O que você deseja analisar?',
        options=['uma variável', 'numérica x numérica', 
                 'categórica x categórica', 'numérica x categórica'],
        # format_func={'REGIAO': 'Região', 'SG_UF_NOT': 'UF', 'ID_MUNICIP': 'Cidade'}.get,
        width = 'stretch',
        default='uma variável'
    )

    opcoes = ['NU_ANO', 'SG_UF_NOT','NU_IDADE_N', 'CS_SEXO', 
            'CS_GESTANT', 'CS_RACA', 'CS_ESCOL_N', 'SIT_CONJUG', 
            'DEF_TRANS', 'DEF_FISICA', 'DEF_MENTAL', 'DEF_VISUAL', 
            'DEF_AUDITI', 'DEF_OUT', 'TRAN_MENT', 'TRAN_COMP', 'ORIENT_SEX',  
            'IDENT_GEN', 'ID_OCUPA_N',  'LES_AUTOP', 'VIOL_FISIC', 'VIOL_PSICO', 
            'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF', 'VIOL_FINAN', 'VIOL_NEGLI', 
            'VIOL_INFAN', 'VIOL_LEGAL', 'VIOL_OUTR']
    if analise == 'uma variável':
        opt = st.selectbox('Qual coluna você deseja analisar?',
                        options=pd.unique(db.iloc[:, 1:].columns),
                        width='stretch',
                        index=list(pd.unique(db.columns)).index('NU_IDADE_N'),
                        placeholder='Aguardando seleção...')
        # print(db.iloc[:, 1:])
        gp = db.groupby(by=opt, as_index=False)[opt].value_counts()
        color = None
        
        # gp = db.groupby(by='NU_IDADE_N', as_index=False)['NU_IDADE_N'].value_counts()# gp_state_quantity.sort_values(by='count', ascending=False)
        # print(gp['count'].mode())
        data = {}
        data['moda'] = db[opt].mode().values
        if db[opt].dtypes != db['SG_UF_NOT'].dtypes and opt != 'FAIXA_ETARIA':
            color = None
            data['media'] = f'{db[opt].mean():.2f}'
            data['mediana'] = f'{db[opt].median():.2f}'
            # data['variancia'] = f'{db[opt].var():.2f}'
            data['desvio padrão'] = f'{db[opt].std():.2f}'
            data['Amplitude Total'] = db[opt].max() - db[opt].min()
            data['Intervalo Interquartil'] = db[opt].quantile(0.75) - db[opt].quantile(0.25)
            data['Assimetria'] = f'{db[opt].skew():.2f}'
            data['Curtose'] = f'{db[opt].kurtosis():.2f}'
            data['CV'] = f'{((float(data['desvio padrão'])/float(data['media']))*100):.2f}%'
        else:
            for i in list(pd.unique(gp.sort_values(by='count', ascending=False)[opt])):
                fil = gp[gp[opt] == i]
                data[f'{i}_freq'] = fil['count'].values
                data[f'{i}_freq_rel'] = (fil['count'].values/gp['count'].sum())*100
            color = opt
        dado = pd.DataFrame(data=data, index=[1])

        st.dataframe(dado, hide_index=True, width='stretch',)

        if db[opt].dtypes != db['SG_UF_NOT'].dtypes and opt != 'FAIXA_ETARIA':
            percentil_col = [f'P\u2080\u2085', f'P\u2081\u2080', f'P\u2082\u2080', f'P\u2082\u2085', f'P\u2083\u2080', f'P\u2084\u2080',
                            f'P\u2085\u2080', f'P\u2086\u2080', f'P\u2087\u2080', f'P\u2087\u2085', f'P\u2088\u2080', f'P\u2089\u2080',
                            f'P\u2089\u2085']
            percentil_val = [db[opt].quantile(0.05), db[opt].quantile(0.10), db[opt].quantile(0.20), 
                            db[opt].quantile(0.25), db[opt].quantile(0.30), db[opt].quantile(0.40),
                            db[opt].quantile(0.50), db[opt].quantile(0.60), db[opt].quantile(0.70), 
                            db[opt].quantile(0.75), db[opt].quantile(0.80), db[opt].quantile(0.90),
                            db[opt].quantile(0.95)]
            st.dataframe(pd.DataFrame(data=[percentil_val], columns=percentil_col, index=[0]), 
                         hide_index=True, width='stretch')

        if opt == 'ID_OCUPA_N':
            color = None

        # Figura de Frequência
        fig = px.bar(gp,
                     x = opt,
                     y ='count',
                     color=color,
                     # text=''
                     template='plotly_dark', 
                     )

        if db[opt].dtypes != db['SG_UF_NOT'].dtypes and opt != 'FAIXA_ETARIA':
            fig.add_vline(
                    x=db[opt].mean(),
                    line_dash='dash',
                    line_color='red',
                    line_width=2,
                    layer='above',
                    annotation_text=f'{db[opt].mean():.2f}',
                    annotation_position='top right')

            fig.add_trace(
                    go.Scatter(
                        x=[None], y=[None],
                        mode='lines',
                        line=dict(color='red', dash='dash', width=2),
                        name=f'Média'
                    )
                )

            fig.add_vline(
                    x=db[opt].median(),
                    line_dash='dash',
                    line_color='blue',
                    line_width=2,
                    layer='above',
                    annotation_text=f'{db[opt].median():.2f}',
                    annotation_position='top left')

            fig.add_trace(
                    go.Scatter(
                        x=[None], y=[None],
                        mode='lines',
                        line=dict(color='blue', dash='dash', width=2),
                        name=f'Mediana'
                    )
                )

            fig.add_vline(
                    x=db[opt].mode().values.item(0),
                    line_dash='dash',
                    line_color='green',
                    line_width=2,
                    layer='above',
                    annotation_text=db[opt].mode().values.item(0),
                    annotation_position='top left')

            fig.add_trace(
                    go.Scatter(
                        x=[None], y=[None],
                        mode='lines',
                        line=dict(color='green', dash='dash', width=2),
                        name=f'Moda'
                    )
                )

        st.plotly_chart(fig, use_container_width=True)

        testando = db.groupby(by=opt, as_index=False)[opt].value_counts().sort_values(by='count')
        # print(testando)
        testando['cumsum'] = testando['count'].cumsum()
        testando['cumsum_percent'] = testando['cumsum']/testando['count'].sum()
        testando["cumsum_population_percentage"] = (np.arange(1, len(testando) + 1)) / len(testando)
        # print(testando)

        x = testando["cumsum_population_percentage"]
        y = testando['cumsum_percent']

        blue = "#0065D1"
        orange = "#FF5A1F"

        fig_teste = go.Figure()
        fig_teste.add_trace(go.Scatter(
            x=[0,1],
            y=[0,1],
            mode='lines',
            name='Igualdade Perfeita',
            line=dict(color=orange, width=2, dash='dash'),
            hoverinfo='skip'
        ))

        fig_teste.add_trace(go.Scatter(
            x=x,
            y=y,
            mode='lines',
            name=f'Curva de Lorentz (Gini = {gi.Gini(testando['count']).g:.3f})',
            line=dict(color=blue, width=3),
            fill='tonexty',
            fillcolor='rgba(0, 101, 209, 0.12)',
            hovertemplate=(
                "<b>Unidades Acumuladas:</b> %{x:.1%}<br>"
                "<b>Ocorrências Acumuladas:</b> %{y:.1%}<extra></extra>"
            )
        ))

        fig.update_layout(
            title=dict(
                text="Curva de Lorenz da Distribuição de Ocorrências",
                font=dict(size=18, color="#111111")
            ),
            xaxis=dict(
                title="Proporção Acumulada de Unidades",
                tickformat=".0%",
                range=[0, 1],
                showgrid=False,
                linecolor="#CCCCCC"
            ),
            yaxis=dict(
                title="Proporção Acumulada de Ocorrências",
                tickformat=".0%",
                range=[0, 1],
                showgrid=False,
                linecolor="#CCCCCC"
            ),
            legend=dict(
                x=0.03,
                y=0.97,
                bgcolor="rgba(255,255,255,0.8)"
            ),
            plot_bgcolor="white",
            paper_bgcolor="white",
            height=500,
            margin=dict(l=40, r=20, t=60, b=40)
        )

        st.plotly_chart(fig_teste, width='stretch')

        # print(gi.Gini(testando['count']).g)
    elif analise == 'numérica x numérica':
        col = st.columns((2))
        corr = db[opcoes].corr(numeric_only=True, method='pearson')
        # print(corr)
        with col[0]:
            fig = px.imshow(corr,
                            text_auto='.2f',
                            aspect='auto', color_continuous_scale='RdBu_r',
                            zmin=1, zmax=1,
                            title='Correlação de Pearson')
            st.plotly_chart(fig, width='stretch')

        with col[1]:
            corr = db[opcoes].corr(numeric_only=True, method='spearman')
            # print(corr)

            fig2 = px.imshow(corr,
                            text_auto='.2f',
                            aspect='auto', color_continuous_scale='RdBu_r',
                            zmin=1, zmax=1,
                            title='Correlação de Spearman')
            st.plotly_chart(fig2, width='stretch')
    elif analise == 'categórica x categórica':
        t1, t2 = st.columns((2))
        with t1:
            comp1= st.selectbox('Qual a opção 1?',
                                options=opcoes,
                                width='stretch',
                                index=list(opcoes).index('IDENT_GEN'),
                                placeholder='Aguardando seleção...')

            if comp1:
                options_filtro = list(opcoes)
                options_filtro.remove(comp1)
            else:
                options_filtro = list(opcoes)

        with t2:
            comp2 = st.selectbox('Qual a opção 2?',
                                options=options_filtro,
                                width='stretch',
                                # index=list(db.columns[1:]).index(opt1),
                                index= list(opcoes).index('ORIENT_SEX'),
                                placeholder='Aguardando seleção...')
        if comp1 and comp2:
            # print(f'{comp1}, {comp2}')
            # print(pd.crosstab(index=db[comp1], columns=db[comp2]))

            fig3 = px.imshow(pd.crosstab(index=db[comp1], columns=db[comp2]),
                            text_auto='.0f',
                            aspect='auto', color_continuous_scale='RdBu_r',
                            zmin=1, zmax=1,
                            title='Tabela de Contingência')
            st.plotly_chart(fig3, width='stretch')

            # V de Cramer
            categorical_vars = db[[comp1, comp2]].columns
            cramers_v_matrix = pd.DataFrame(index=categorical_vars, columns=categorical_vars)
            for var1 in categorical_vars:
                for var2 in categorical_vars:
                    cramers_v_matrix.loc[var1, var2] = cramers_v(db[var1], db[var2])

            # print(cramers_v_matrix)
            fig4 = px.imshow(cramers_v_matrix,
                            text_auto='.2f',
                            aspect='auto', color_continuous_scale='RdBu_r',
                            zmin=1, zmax=1,
                            title='V de Cramer')
            st.plotly_chart(fig4, width='stretch')

    else: 
        t1, t2 = st.columns((2))
        with t1:
            comp1= st.selectbox('Qual coluna categórica deseja analisar?',
                                options=db[opcoes].select_dtypes(exclude='number').columns,
                                width='stretch',
                                # index=list(opcoes).index('IDENT_GEN'),
                                placeholder='Aguardando seleção...')

        with t2:
            comp2 = st.selectbox('Qual coluna numérica deseja analisar?',
                                options=db[opcoes].select_dtypes(include='number').columns,
                                width='stretch',
                                # index=list(db.columns[1:]).index(opt1),
                                # index=None,# list(filtered_df.columns[1:]).index('CS_RACA'),
                                placeholder='Aguardando seleção...')

        gp_cn = db[opcoes].groupby(by=comp1, as_index=False)[comp2].describe()
        # print(gp_cn)
        st.dataframe(pd.DataFrame(data=gp_cn.values, columns=gp_cn.columns, index=gp_cn.index), hide_index=True, width='stretch', 
                    # column_config={
                    #     hover_name:st.column_config.TextColumn(option_lugar[:-1]),
                    #     'count':st.column_config.ProgressColumn('nᵒ de notificações', format='%f', min_value=0, max_value=int(gp['count'].max()))
                    #}
        )
# for i in pd.unique(gp[opt]):
#     fil = gp[gp[opt] == i]
#     values = fil['count'].values[0]/gp['count'].sum()
#     print(f'{i} : {-(values*np.log(values))}')
#     print(fil['count'].values[0])
#     print(gp['count'].sum())
# gp['count'] = (gp['count']/gp['count'].sum())*100
# print(gp)
# classification(db_num)