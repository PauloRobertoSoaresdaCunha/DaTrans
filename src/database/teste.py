import os
import pandas as pd

def ler_arquivos_csv(diretorio):
    dbs = []
    if not os.path.isdir(files_path):
        raise FileNotFoundError(f"O diretório {files_path} não foi encontrado.")
    else:
        arquivos = [arquivo for arquivo in os.listdir(diretorio) if arquivo.endswith('.csv')]
        print(arquivos)
        if not arquivos:
            raise FileNotFoundError(f"Não há arquivos CSV no diretório {diretorio}")
        else:
            for arquivo in arquivos:
                caminho = os.path.join(diretorio, arquivo)
                print(f"Lendo arquivo: {caminho}")
                try:
                    db = pd.read_csv(caminho, encoding='iso-8859-1')
                    dbs.append(db)
                except Exception as e:
                    print(f"Erro ao ler o arquivo {arquivo}: {e}")
    if not dbs:
        raise ValueError("Nenhum arquivo CSV foi lido com sucesso.")
    else:
        return pd.concat(dbs, ignore_index=True)
        
    

files_path = 'C:/Users/paulo/Downloads/DaTrans/data/SINAN 2015-2024/csv'

# print(os.listdir('C:/Users/paulo/Downloads/SINAN 2015-2024/Dados_csv'))
db_total = ler_arquivos_csv(files_path)
db_total.to_csv('C:/Users/paulo/Downloads/teste_15_24.csv', sep=';', index=False, encoding='utf-8-sig')
print('Pronto!')