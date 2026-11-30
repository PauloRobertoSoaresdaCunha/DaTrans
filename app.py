import streamlit as st

home_page = st.Page("pages/home.py", title="Home", icon=":material/home:")
comparasion_page = st.Page("pages/comparasion.py", title="Comparação", icon=":material/compare:")
mapa_page = st.Page("pages/mapa.py", title="Mapa", icon=":material/map_search:")
cruzamento_page = st.Page("pages/cruzamento.py", title="Cruzamento", icon=":material/compare_arrows:")
prevision_page = st.Page("pages/prevision.py", title="Previsão", icon=":material/table_eye:")

# page = st.navigation([home_page, comparasion_page, mapa_page, cruzamento_page, prevision_page])
page = st.navigation([home_page, mapa_page, cruzamento_page, comparasion_page, prevision_page])

st.markdown(
    """
    <style>
        /* Justifica todos os parágrafos dentro dos expanders da sidebar */
        [data-testid="stSidebar"] [data-testid="stExpander"] p {
            text-align: justify;
        }
    </style>
""",
    unsafe_allow_html=True,
)

with st.sidebar.expander('O que é essa seção?'):
    if page.title == 'Home':
        st.page_link("pages/home.py", label="Home", icon=":material/home:")
        st.write('Bem-vindo aos Dashboards!')
        st.write(
                "Explore um painel completo de gráficos interativos que detalham o"
                " perfil demográfico, a evolução temporal e os principais indicadores"
                " das notificações registradas."
            )

    if page.title == 'Comparação':
        st.page_link("pages/comparasion.py", label="Comparação", icon=":material/compare:")
        st.write('Bem-vindo à seção de Comparação!')
        st.write(
                "Coloque regiões, estados e cidades lado a lado para identificar"
                " contrastes, padrões e tendências nos indicadores."
            )

    if page.title == 'Mapa':
        st.page_link("pages/mapa.py", label="Mapa", icon=":material/map_search:")
        st.write('Bem-vindo ao Mapa Interativo')
        st.write(
                "Explore a distribuição geográfica dos dados pelo Brasil com"
                " visualizações detalhadas e divididas por estados (UFs) e municípios."
            )

    if page.title == 'Cruzamento':
        st.page_link("pages/cruzamento.py", label="Cruzamento", icon=":material/compare_arrows:")
        st.write('Bem-vindo à seção de Cruzamento!')
        st.write(
                "Selecione duas variáveis de sua escolha para gerar gráficos dinâmicos e"
                " analisar a relação entre diferentes informações."
            )

    if page.title == 'Previsão':
        st.page_link("pages/prevision.py", label="Previsão", icon=":material/table_eye:")
        st.write('Bem-vindo à seção de Previsão!')
        st.write(
                "Selecione duas variáveis de sua escolha para gerar gráficos dinâmicos e"
                " analisar a relação entre diferentes informações."
            )

page.run()