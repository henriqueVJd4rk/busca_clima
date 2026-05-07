import sqlite3
import json
from datetime import datetime

DB_PATH = 'clima.db'

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS buscas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cidade_input TEXT NOT NULL,
            cidade_resolvida TEXT,
            temperatura REAL,
            umidade REAL,
            vento REAL,
            precipitacao REAL,
            icon TEXT,
            dados_json TEXT,
            buscado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()

def salvar_busca(cidade_input, dados_clima):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO buscas 
            (cidade_input, cidade_resolvida, temperatura, umidade, vento, precipitacao, icon, dados_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        cidade_input,
        dados_clima.get('cidade'),
        dados_clima.get('temperatura'),
        dados_clima.get('umidade'),
        dados_clima.get('vento'),
        dados_clima.get('precipitacao'),
        dados_clima.get('icon'),
        json.dumps(dados_clima, ensure_ascii=False)
    ))

    conn.commit()
    conn.close()

def buscar_historico(limite=10):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT id, cidade_input, cidade_resolvida, temperatura, umidade, vento, precipitacao, icon, buscado_em
        FROM buscas
        ORDER BY buscado_em DESC
        LIMIT ?
    ''', (limite,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def cidades_mais_buscadas(limite=5):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT cidade_resolvida, COUNT(*) as total, MAX(buscado_em) as ultima_busca,
               AVG(temperatura) as temp_media
        FROM buscas
        WHERE cidade_resolvida IS NOT NULL
        GROUP BY cidade_resolvida
        ORDER BY total DESC
        LIMIT ?
    ''', (limite,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def total_buscas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) as total FROM buscas')
    row = cursor.fetchone()
    conn.close()
    return row['total'] if row else 0
