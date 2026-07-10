from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date

import pandas as pd

from analyze import calcular_metricas_mensais, calcular_intervalo_dias, limpar_dados, ler_csv, LIMITE_SUSPEITO


@dataclass
class PandasResultado:
    resumo_mensal: dict
    total_transacoes_validas: int
    total_transacoes_invalidas: int
    periodo_inicio: str | None
    periodo_fim: str | None


def carregar_com_pandas(caminho_csv: str) -> pd.DataFrame:
    return pd.read_csv(caminho_csv)


def limpar_com_pandas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df[df['id'].notna() & df['cliente_id'].notna() & df['data'].notna() & df['tipo'].notna() & df['valor'].notna()]
    df['id'] = df['id'].astype(str).str.strip()
    df['cliente_id'] = df['cliente_id'].astype(str).str.strip()
    df['tipo'] = df['tipo'].astype(str).str.strip().str.lower()
    df['data'] = pd.to_datetime(df['data'], format='%Y-%m-%d', errors='coerce')
    df['valor'] = pd.to_numeric(df['valor'], errors='coerce')
    df = df[df['id'].str.isdigit()]
    df = df[df['cliente_id'] != '']
    df = df[df['data'].notna()]
    df = df[df['tipo'].isin(['credito', 'debito'])]
    df = df[df['valor'].notna() & (df['valor'] > 0)]
    df = df.drop_duplicates(subset=['id'])
    return df


def gerar_resumo_pandas(df: pd.DataFrame) -> dict:
    df = df.copy()
    df['mes'] = df['data'].dt.strftime('%Y-%m')
    agrupado = df.groupby('mes', sort=False)

    resumo = {}
    for mes, grupo in agrupado:
        creditos = grupo.loc[grupo['tipo'] == 'credito', 'valor'].sum()
        debitos = grupo.loc[grupo['tipo'] == 'debito', 'valor'].sum()
        valores = grupo['valor']
        categorias_contagem = {}
        for categoria in grupo['categoria']:
            categorias_contagem[categoria] = categorias_contagem.get(categoria, 0) + 1
        top_categorias = sorted(categorias_contagem.items(), key=lambda item: item[1], reverse=True)[:3]
        resumo[mes] = {
            'quantidade': int(len(grupo)),
            'total_credito': float(creditos),
            'total_debito': float(debitos),
            'saldo': float(creditos - debitos),
            'media': float(valores.mean()),
            'maior_valor': float(valores.max()),
            'menor_valor': float(valores.min()),
            'top_categorias': [(categoria, int(contagem)) for categoria, contagem in top_categorias],
        }
    return resumo


def comparar_com_solucao_nativa(caminho_csv: str) -> dict:
    raw = ler_csv(caminho_csv)
    clean_native, invalid_native = limpar_dados(raw)
    native = calcular_metricas_mensais(clean_native)

    df = carregar_com_pandas(caminho_csv)
    clean_pd = limpar_com_pandas(df)
    resumo_pd = gerar_resumo_pandas(clean_pd)

    return {
        'native': native['mensal'],
        'pandas': resumo_pd,
        'validos_nativo': len(clean_native),
        'validos_pandas': len(clean_pd),
        'invalidos_nativo': len(invalid_native),
        'comparacao_igual': native['mensal'] == resumo_pd,
    }


def main():
    caminho = 'transacoes.csv'
    resultado = comparar_com_solucao_nativa(caminho)
    print('=== COMPARAÇÃO NATIVO X PANDAS ===')
    print(f"Válidos nativo: {resultado['validos_nativo']}")
    print(f"Válidos pandas: {resultado['validos_pandas']}")
    print(f"Resumo mensal igual: {resultado['comparacao_igual']}")
    print('')
    print('Resumo pandas:')
    for mes, valores in resultado['pandas'].items():
        print(mes, valores)


if __name__ == '__main__':
    main()
