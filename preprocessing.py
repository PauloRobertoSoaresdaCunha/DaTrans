import pandas as pd
import numpy as np
import json

def preprocessing(db):
    print(db.shape)
    # Retirando todas as linhas onde o campo IDENT_GEN é um dado falante
    db = db.dropna(axis=0, subset='IDENT_GEN')
    print(db.shape)

    # Retirando todos os dados que não são de mulheres trans, homens trans ou travestis
    db = db.drop(db[(db['IDENT_GEN'] == '8') | (db['IDENT_GEN'] == '9')].index)
    # db = db.drop(db[(db['IDENT_GEN'] == 8) | (db['IDENT_GEN'] == 9)].index)
    print(db.shape)
    # TRANSFORMANDO TODOS OS DADOS EM NUMÉRICOS
    db['CS_SEXO'] = db['CS_SEXO'].map({'F':0, 'M':1, 'I':2})
    for col in db.columns:
        db[col] = pd.to_numeric(db[col], errors='coerce')
    # db = db.apply(pd.to_numeric, errors='coerce')

    # RETIRANDO COLUNAS DESNECESSÁRIAS
    # Removendo todas as colunas com presença de 90% ou mais de dados faltantes
    for i in list(db.columns):
        if db[i].isna().sum() >= 0.9*db.shape[0]:
            print(i)
            db = db.drop(columns=[i])
    
    # Retirando colunas onde 90% ou mais dos dados são iguais
    db = db.drop(columns=['TP_NOT', 'ID_PAIS'])
    db = db.apply(pd.to_numeric, errors='coerce')

    # Corrigindo as idades para o valor correto e retirando 
    # a coluna ANO_NASC pois NU_IDADE_N já contém as idades
    db['NU_IDADE_N'] = db['NU_IDADE_N'].sub(4000)
    db = db.drop(columns=['ANO_NASC'])

    faixa_etaria = pd.cut(db['NU_IDADE_N'],
                            bins=[0, 19, 59, 120],
                            labels=['Jovem', 'Adulto', 'Idoso'])
    list(db.columns).index('NU_IDADE_N')
    db.insert(list(db.columns).index('NU_IDADE_N')+1, 'FAIXA_ETARIA', faixa_etaria.values)

    # Convertendo os valores numéricos de CS_SEXO para suas classes
    db['CS_SEXO'] = db['CS_SEXO'].map({0:'Feminino', 
                                       1:'Masculino', 
                                       2:'Ignorado'})

    # Convertendo os valores numéricos de CS_SEXO para suas classes
    db['CS_ESCOL_N'] = db['CS_ESCOL_N'].map({1:'1ª a 4ª série incompleta do EF', 
                                             2:'4ª série completa do EF (antigo 1° grau)', 
                                             3:'5ª à 8ª série incompleta do EF (antigo ginásio ou 1° grau)',
                                             4:'Ensino fundamental completo (antigo ginásio ou 1° grau)',
                                             5:'Ensino médio incompleto (antigo colegial ou 2° grau)',
                                             6:'Ensino médio completo (antigo colegial ou 2° grau)',
                                             7:'Educação superior incompleta',
                                             8:'Educação superior completa',
                                             9:'Ignorado',
                                             10:'Não se aplica'}) 

    # Convertendo os valores numéricos de CS_GESTANT para suas classes
    db['CS_GESTANT'] = db['CS_GESTANT'].map({1:'1º Trimestre', 
                                             2:'2º Trimestre', 
                                             3:'3º Trimestre',
                                             4:'Idade gestacional ignorada',
                                             5:'Não',
                                             6:'Não se aplica',
                                             9:'ignorado'})      
    
    # Convertendo os valores numéricos de CS_RACA para suas classes
    db['CS_RACA'] = db['CS_RACA'].map({1:'branca', 
                                       2:'preta', 
                                       3:'amarela',
                                       4:'parda',
                                       5:'indígena',
                                       9:'ignorado'}) 

    # Convertendo os valores numéricos de SIT_CONJUG para suas classes
    db['SIT_CONJUG'] = db['SIT_CONJUG'].map({1:'Solteiro', 
                                             2:'Casado/ União consensual', 
                                             3:'Viúvo',
                                             4:'Separado',
                                             8:'Não se aplica',
                                             9:'ignorado'})

    # Convertendo os valores numéricos de ORIENT_SEX para suas classes
    db['ORIENT_SEX'] = db['ORIENT_SEX'].map({1:'Heterossexual', 
                                             2:'Homossexual (gay/lésbica)', 
                                             3:'Bissexual',
                                             8:'Não se aplica',
                                             9:'ignorado'})

    # Convertendo os valores numéricos de IDENT_GEN para suas classes
    db['IDENT_GEN'] = db['IDENT_GEN'].map({1:'Travesti', 
                                           2:'Mulher Transexual', 
                                           3:'Homem Transexual'})

    # Convertendo os valores numéricos de LOCAL_OCOR para suas classes
    db['LOCAL_OCOR'] = db['LOCAL_OCOR'].map({1:'Residência', 
                                             2:'Habitação coletiva', 
                                             3:'Escola',
                                             4:'Local de prática esportiva',
                                             5:'Bar ou similar',
                                             6:'Via publica',
                                             7:'Comércio/Serviços',
                                             8:'Industrias/construção',
                                             9:'Outro',
                                             99:'Ignorado'}) 

    # Convertendo os valores numéricos de AUTOR_SEXO para suas classes
    db['AUTOR_SEXO'] = db['AUTOR_SEXO'].map({1:'Masculino', 
                                             2:'Feminino',
                                             3:'Ambos os sexos',
                                             9:'Ignorado'})     

    # Convertendo os valores numéricos de NUM_ENVOLV para suas classes
    db['NUM_ENVOLV'] = db['NUM_ENVOLV'].map({1:'Um', 
                                             2:'Dois ou mais',
                                             9:'Ignorado'})    

    # Convertendo os valores numéricos de VIOL_MOTIV para suas classes
    db['VIOL_MOTIV'] = db['VIOL_MOTIV'].map({1:'Sexismo', 
                                             2:'Homofobia/Lesbofobia/Bifobia/Transfobia', 
                                             3:'Racismo',
                                             4:'Intolerância religiosa',
                                             5:'Xenofobia',
                                             6:'Conflito geracional',
                                             7:'Situação de rua',
                                             8:'Deficiência',
                                             9:'Outro',
                                             88:'Não se aplica',
                                             99:'Ignorado'})

    # Convertendo os valores numéricos de CICL_VID para suas classes
    db['CICL_VID'] = db['CICL_VID'].map({1:'Criança', 
                                         2:'Adolescente', 
                                         3:'Jovem',
                                         4:'Pessoa adulta',
                                         5:'Pessoa idosa',
                                         9:'Ignorado'})  

    # Convertendo os valores numéricos de das colunas com classes 1 - Sim,  2 - Não, 8 - Não se Aplica, 9 - Ignorado
    colunas = ['DEF_TRANS', 'DEF_FISICA', 'DEF_MENTAL', 'DEF_VISUAL', 'DEF_AUDITI', 'TRAN_MENT', 'TRAN_COMP', 'DEF_OUT',  
              'SEX_ASSEDI', 'SEX_ESTUPR', 'SEX_PORNO', 'SEX_EXPLO', 'SEX_OUTRO', 'PROC_DST', 'PROC_HIV',  'PROC_HEPB', 
              'PROC_SANG', 'PROC_SEMEN', 'PROC_VAGIN', 'PROC_CONTR', 'PROC_ABORT', 'REL_CAT', 'OUT_VEZES', 'LES_AUTOP', 
              'VIOL_FISIC', 'VIOL_PSICO', 'VIOL_TORT', 'VIOL_SEXU', 'VIOL_TRAF',  'VIOL_FINAN', 'VIOL_NEGLI', 'VIOL_INFAN',
              'VIOL_LEGAL', 'VIOL_OUTR', 'AG_FORCA', 'AG_ENFOR', 'AG_OBJETO', 'AG_CORTE', 'AG_QUENTE',  'AG_ENVEN', 'AG_FOGO', 
              'AG_AMEACA', 'AG_OUTROS', 'REL_PAI', 'REL_MAE', 'REL_PAD', 'REL_CONJ', 'REL_EXCON', 'REL_NAMO', 'REL_EXNAM',
              'REL_FILHO', 'REL_DESCO', 'REL_IRMAO', 'REL_CONHEC', 'REL_CUIDA', 'REL_PATRAO',  'REL_INST', 'REL_POL', 'REL_PROPRI', 
              'REL_OUTROS', 'AUTOR_ALCO', 'REL_TRAB', 'REL_MAD', 'REDE_SAU', 'ASSIST_SOC', 'REDE_EDUCA', 'ATEND_MULH', 'CONS_TUTEL', 
              'CONS_IDO', 'DELEG_IDOS', 'DIR_HUMAN', 'MPU', 'DELEG_CRIA', 'DELEG_MULH', 'DELEG', 'INFAN_JUV', 'DEFEN_PUBL']
    db[colunas] = db[colunas].map({1:'Sim', 
                                   2:'Não', 
                                   8:'Não se Aplica',
                                   9: 'Ignorado'}.get)

    # Retirando a coluna index (se existir)
    if 'index' in db.columns:
        db = db.drop(columns=['index'])

    # print(db['DT_NOTIFIC'])

    # Convertendo os valores numéricos de ID_OCUPA_N para os seus nomes
    dict_ID_OCUPA_N = {}
    with open('C:/Users/paulo/Downloads/teste/CBO2002 - Ocupacao.json', 'r') as file:
        data = json.load(file)
        for i in range(len(data)):
             dict_ID_OCUPA_N[f'{data[i]['code']}.0'] = data[i]['name']
    db['ID_OCUPA_N'] = db['ID_OCUPA_N'].astype(str).map(dict_ID_OCUPA_N)
    # db = db.drop(columns=['SG_UF', 'SG_UF_OCOR'])
    #print(dict_ID_OCUPA_N)
    print(f'ID_OCUPA_N: {db['ID_OCUPA_N']}')
    # print(f'ID_OCUPA_N_teste: {db['ID_OCUPA_N_teste'].isna().sum().sum()}')

    # print(db['SG_UF_NOT'])
    # print(pd.unique(db['SG_UF_NOT']))

    # Convertendo os valores de DT_NOTIFIC para o formato dateTime e
    # retirando as outras colunas contendo datas
    db['DT_NOTIFIC'] = (db['DT_NOTIFIC'].astype(str).str[6:8] + '/' +
                        db['DT_NOTIFIC'].astype(str).str[4:6] + '/' +
                        db['NU_ANO'].astype('Int64').astype(str))
    # db.insert(0, 'NU_DATA', valores_data)
    db['DT_NOTIFIC'] = pd.to_datetime(db['DT_NOTIFIC'], format='%d/%m/%Y', errors='coerce') 
    db = db.drop(columns=['SEM_NOT', 'DT_OCOR', 'SEM_PRI', 'DT_DIGITA', 'DT_ENCERRA'])

    # Convertendo os valores numéricos de SG_UF_NOT para os seus nomes
    # e retirando as colunas 'SG_UF' e 'SG_UF_OCOR' por serem, em sua maioria
    # repetições de SG_UF_NOT
    with open('C:/Users/paulo/Downloads/teste/estados.json', 'r') as file:
        data = json.load(file)
        for i in data:
            data[i] = data[i]['sigla']
    db['SG_UF_NOT'] = db['SG_UF_NOT'].astype(str).map(data)
    db = db.drop(columns=['SG_UF', 'SG_UF_OCOR'])
    print(data)

    # print(data)
    # print(db['SG_UF_NOT'])
    # print(pd.unique(db['SG_UF_NOT']))

    # Convertendo os valores numéricos de ID_MUNICIP para os seus nomes
    # e retirando a coluna 'ID_MN_RESI'  por ser, em sua maioria,
    # repetições de ID_MUNICIP
    new_dict = {}
    new_dict_num = {}
    with open('C:/Users/paulo/Downloads/teste/municipios.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
    for i in range(len(data['data'])):
        new_dict[str(data['data'][i]['Codigo'])[:-1]] = data['data'][i]['Nome']
        new_dict_num[str(data['data'][i]['Codigo'])[:-1]] = data['data'][i]['Codigo']
    db['ID_MUNICIP_COD'] = db['ID_MUNICIP'].astype(str).map(new_dict_num)
    db['ID_MUNICIP'] = db['ID_MUNICIP'].astype(str).map(new_dict)
    db = db.drop(columns=['ID_MN_RESI', 'ID_MN_OCOR'])

    # Adicionar a coluna região ao dataset
    dict_norte = dict.fromkeys(['AM', 'AP', 'AC', 'PA', 'RO', 'RR', 'TO'], 'Norte')
    dict_nordeste = dict.fromkeys(['AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'], 'Nordeste')
    dict_sudeste = dict.fromkeys(['ES', 'MG', 'RJ', 'SP'], 'Sudeste')
    dict_sul = dict.fromkeys(['PR', 'RS', 'SC'], 'Sul')
    dict_centro_oeste = dict.fromkeys(['DF', 'GO', 'MT', 'MS'], 'Centro-Oeste')
    dict_regiao = dict_norte | dict_nordeste | dict_sudeste | dict_sul | dict_centro_oeste
    db['REGIAO'] = db['SG_UF_NOT'].astype(str).map(dict_regiao)
    
    return db

# X = pd.read_csv('C:/Users/paulo/Downloads/teste/SINAN 2015-2024/Dados_csv/VIOLBR15.csv', encoding='iso-8859-1')
# preprocessing(X)

def preprocessing_num(db):
    print(db.shape)
    # Retirando todas as linhas onde o campo IDENT_GEN é um dado falante
    db = db.dropna(axis=0, subset='IDENT_GEN')
    print(db.shape)

    # Retirando todos os dados que não são de mulheres trans, homens trans ou travestis
    db = db.drop(db[(db['IDENT_GEN'] == '8') | (db['IDENT_GEN'] == '9')].index)
    # db = db.drop(db[(db['IDENT_GEN'] == 8) | (db['IDENT_GEN'] == 9)].index)
    print(db.shape)
    # TRANSFORMANDO TODOS OS DADOS EM NUMÉRICOS
    db['CS_SEXO'] = db['CS_SEXO'].map({'F':0, 'M':1, 'I':2})
    for col in db.columns:
        db[col] = pd.to_numeric(db[col], errors='coerce')
    # db = db.apply(pd.to_numeric, errors='coerce')

    # RETIRANDO COLUNAS DESNECESSÁRIAS
    # Removendo todas as colunas com presença de 90% ou mais de dados faltantes
    for i in list(db.columns):
        if db[i].isna().sum() >= 0.9*db.shape[0]:
            db = db.drop(columns=[i])
    
    # Retirando colunas onde 90% ou mais dos dados são iguais
    db = db.drop(columns=['TP_NOT', 'ID_PAIS'])
    db = db.apply(pd.to_numeric, errors='coerce')

    # Corrigindo as idades para o valor correto e retirando 
    # a coluna ANO_NASC pois NU_IDADE_N já contém as idades
    db['NU_IDADE_N'] = db['NU_IDADE_N'].sub(4000)
    db = db.drop(columns=['ANO_NASC'])
    
    # Retirando a coluna index (se existir)
    if 'index' in db.columns:
        db = db.drop(columns=['index'])

    # Convertendo os valores de DT_NOTIFIC para o formato dateTime e
    # retirando as outras colunas contendo datas
    db['DT_NOTIFIC'] = (db['DT_NOTIFIC'].astype(str).str[6:8] + '/' +
                        db['DT_NOTIFIC'].astype(str).str[4:6] + '/' +
                        db['NU_ANO'].astype('Int64').astype(str))
    db['DT_NOTIFIC'] = pd.to_datetime(db['DT_NOTIFIC'], format='%d/%m/%Y', errors='coerce') 
    db = db.drop(columns=['SEM_NOT', 'DT_OCOR', 'SEM_PRI', 'DT_DIGITA', 'DT_ENCERRA'])

    # Retirando as colunas 'SG_UF' e 'SG_UF_OCOR' por serem, em sua maioria
    # repetições de SG_UF_NOT
    db = db.drop(columns=['SG_UF', 'SG_UF_OCOR'])

    # Retirando a coluna 'ID_MN_RESI'  por ser, em sua maioria,
    # repetições de ID_MUNICIP
    db = db.drop(columns=['ID_MN_RESI', 'ID_MN_OCOR'])
    
    return db