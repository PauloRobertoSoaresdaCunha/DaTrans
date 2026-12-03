import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from src.database.load_data import load_data, load_data_prev, load_data_num
from src.models.classification import classification
from src.models.regression import regression
from src.ui.sd import side
from scipy.stats import chi2_contingency
import inequality.gini as gi

def cramers_v(x, y):
    contingency_table = pd.crosstab(x, y)
    chi2_statistic = chi2_contingency(contingency_table)[0]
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
        opt_modelo = {
            'LGBM' : 'LightGBM', 
            'CAT' : 'CatBoost', 
            'RF' : 'Random Forest'
        }
        col1, col2 = st.columns((2)) 
        with col1:
            categoria = st.selectbox('Qual coluna você deseja prever?',
                                options=opt_pred,
                                index=None,
                                placeholder='Aguardando seleção...',
                                width='stretch')
        with col2:
            modelo = st.segmented_control('Qual algoritmo você deseja utilizar?',
                                          options=list(opt_modelo.keys()),
                                          format_func=lambda x: opt_modelo.get(x, x),
                                          default=None,
                                          width='stretch')

        if categoria and modelo:
            classification(db_num, modelo, categoria)
elif formato == 'cont':
    filtro_local = st.sidebar.selectbox('Qual estado deseja analisar?',
                                pd.unique(db['SG_UF_NOT'].dropna()),
                                placeholder='Aguarando seleção...',
                                index=None)
    
    with st.expander('Análise Preditiva'):
        col1, col2 = st.columns((2))
        with col1:
            categoria = st.selectbox('O que deseja filtrar?', 
                                                options=pd.unique(db_num.iloc[:, 2:].columns),
                                                placeholder='Aguarando seleção...',
                                                index=None)
        with col2:
            if categoria:
                categoria_filtro = st.selectbox('Filtro',
                                                options=pd.unique(db_num[categoria].dropna()),
                                                placeholder='Aguarando seleção...',
                                                index=None)

        opt_modelo = {
            'HGBR' : 'Hist Gradient Boosting', 
            'KNN' : 'K Nearest Neighbors', 
            'MLP' : 'Multi Layer Perceptron'
        }
        modelo = st.segmented_control('Qual algoritmo você deseja utilizar?',
                                        options=list(opt_modelo.keys()),
                                        format_func=lambda x: opt_modelo.get(x, x),
                                        default='HGBR',
                                        width='stretch')

        if categoria:
            regression(db_num, db_prev_num, categoria, categoria_filtro, filtro_local, modelo)

with st.expander('Análise Estatística Descritiva'):
    analise = st.segmented_control(
        'O que você deseja analisar?',
        options=['uma variável', 'numérica x numérica', 
                 'categórica x categórica', 'numérica x categórica'],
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

        gp = db.groupby(by=opt, as_index=False)[opt].value_counts()
        color = None
        
        data = {}
        data['moda'] = db[opt].mode().values
        if db[opt].dtypes != db['SG_UF_NOT'].dtypes and opt != 'FAIXA_ETARIA':
            color = None
            data['media'] = f'{db[opt].mean():.2f}'
            data['mediana'] = f'{db[opt].median():.2f}'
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

        st.dataframe(dado, hide_index=True, width='stretch')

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

        
        fig.update_layout(margin=dict(b=100))
        fig.add_annotation(
            text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)",
            xref="paper", yref="paper",
            x=-0.05, y=-0.15, 
            showarrow=False,
            xanchor="left",
            yanchor="top",
            font=dict(
                size=12,
                color="#666666"
            )
        )
        st.plotly_chart(fig, use_container_width=True)

        lorentz = db.groupby(by=opt, as_index=False)[opt].value_counts().sort_values(by='count')
        lorentz['cumsum'] = lorentz['count'].cumsum()
        lorentz['cumsum_percent'] = lorentz['cumsum']/lorentz['count'].sum()
        lorentz["cumsum_population_percentage"] = (np.arange(1, len(lorentz) + 1)) / len(lorentz)

        x, y = [lorentz["cumsum_population_percentage"], lorentz['cumsum_percent']]
        # y = lorentz['cumsum_percent']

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
            name=f'Curva de Lorentz (Gini = {gi.Gini(lorentz['count']).g:.3f})',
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
            margin=dict(l=40, r=20, t=60, b=80)
        )

        fig_teste.add_annotation(
            text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)",
            xref="paper", yref="paper",
            x=0, y=-0.1, 
            showarrow=False,
            xanchor="left",
            yanchor="top",
            font=dict(
                size=12,
                color="#666666"
            )
        )
        st.plotly_chart(fig_teste, width='stretch')
    elif analise == 'numérica x numérica':
        col = st.columns((2))
        corr = db[opcoes].corr(numeric_only=True, method='pearson')
        with col[0]:
            fig = px.imshow(corr,
                            text_auto='.2f',
                            aspect='auto', color_continuous_scale='RdBu_r',
                            zmin=1, zmax=1,
                            title='Correlação de Pearson')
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

        with col[1]:
            corr = db[opcoes].corr(numeric_only=True, method='spearman')

            fig2 = px.imshow(corr,
                            text_auto='.2f',
                            aspect='auto', color_continuous_scale='RdBu_r',
                            zmin=1, zmax=1,
                            title='Correlação de Spearman')
            fig2.update_layout(margin=dict(b=100))
            fig2.add_annotation(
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
            st.plotly_chart(fig2, width='stretch')
    elif analise == 'categórica x categórica':
        col3, col4 = st.columns((2))
        with col3:
            opt1= st.selectbox('Qual a opção 1?',
                                options=opcoes,
                                width='stretch',
                                index=list(opcoes).index('IDENT_GEN'),
                                placeholder='Aguardando seleção...')
            
            options_filtro = list(opcoes)
            if opt1:
                options_filtro.remove(opt1)

        with col4:
            opt2 = st.selectbox('Qual a opção 2?',
                                options=options_filtro,
                                width='stretch',
                                index= list(opcoes).index('ORIENT_SEX'),
                                placeholder='Aguardando seleção...')
        if opt1 and opt2:
            fig3 = px.imshow(pd.crosstab(index=db[opt1], columns=db[opt2]),
                            text_auto='.0f',
                            aspect='auto', color_continuous_scale='RdBu_r',
                            zmin=1, zmax=1,
                            title='Tabela de Contingência')
            fig3.update_layout(margin=dict(b=100))
            fig3.add_annotation(
                text="Fonte: SINAN/DATASUS • Unidade: VIOLBR (2015-2025)",
                xref="paper", yref="paper",
                x=-0.235, y=-0.2, 
                showarrow=False,
                xanchor="left",
                yanchor="top",
                font=dict(
                    size=12,
                    color="#666666"
                )
            )
            st.plotly_chart(fig3, width='stretch')

            # V de Cramer
            categorical_vars = db[[opt1, opt2]].columns
            cramers_v_matrix = pd.DataFrame(index=categorical_vars, columns=categorical_vars)
            for var1 in categorical_vars:
                for var2 in categorical_vars:
                    cramers_v_matrix.loc[var1, var2] = cramers_v(db[var1], db[var2])

            fig4 = px.imshow(cramers_v_matrix,
                            text_auto='.2f',
                            aspect='auto', color_continuous_scale='RdBu_r',
                            zmin=1, zmax=1,
                            title='V de Cramer')
            fig4.update_layout(margin=dict(b=100))
            fig4.add_annotation(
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
            st.plotly_chart(fig4, width='stretch')

    else: 
        col3, col4 = st.columns((2))
        with col3:
            opt1= st.selectbox('Qual coluna categórica deseja analisar?',
                                options=db[opcoes].select_dtypes(exclude='number').columns,
                                width='stretch',
                                placeholder='Aguardando seleção...')

        with col4:
            opt2 = st.selectbox('Qual coluna numérica deseja analisar?',
                                options=db[opcoes].select_dtypes(include='number').columns,
                                width='stretch',
                                placeholder='Aguardando seleção...')

        gp_cn = db[opcoes].groupby(by=opt1, as_index=False)[opt2].describe()
        st.dataframe(pd.DataFrame(data=gp_cn.values, columns=gp_cn.columns, index=gp_cn.index), hide_index=True, width='stretch')