import os
import pandas as pd
from sqlalchemy import create_engine, String

engine = create_engine('postgresql+psycopg://postgres:root@localhost:5432/viol_br')

for i in range(15,26):
    db = pd.read_csv(f'C:/Users/paulo/Downloads/teste/SINAN 2015-2024/Dados_csv/VIOLBR{i}.csv', 
                    encoding='iso-8859-1', dtype=str, low_memory=False)
    dtype_mapping = {col: String() for col in db.columns}

    db.to_sql(
        name=f'viol_br_{i}', 
        con=engine,
        if_exists='replace',
        dtype=dtype_mapping,
        chunksize=5000
    )

    db2 = pd.read_sql(f'viol_br_{i}', con=engine)
    print(f'{i} (Antigo: {db.shape}')
    print(f'{i} (Novo): {db2.shape}')