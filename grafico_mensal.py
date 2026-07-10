from __future__ import annotations

import matplotlib.pyplot as plt

from analyze import ler_csv, limpar_dados, calcular_metricas_mensais


def gerar_grafico_saldo_mensal(caminho_csv: str = 'transacoes.csv', saida_png: str = 'grafico.png') -> str:
    raw = ler_csv(caminho_csv)
    clean_rows, _ = limpar_dados(raw)
    metricas = calcular_metricas_mensais(clean_rows)

    meses = sorted(metricas['mensal'].keys())
    saldos = [metricas['mensal'][mes]['saldo'] for mes in meses]

    plt.figure(figsize=(10, 5))
    bars = plt.bar(meses, saldos, color='#2f6fed', edgecolor='#1f3c88')
    plt.title('Saldo Mensal das Transações')
    plt.xlabel('Mês')
    plt.ylabel('Saldo (R$)')
    plt.axhline(0, color='black', linewidth=0.8)
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    plt.xticks(rotation=45)

    for bar, valor in zip(bars, saldos):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'),
            ha='center',
            va='bottom' if valor >= 0 else 'top',
            fontsize=8,
        )

    plt.tight_layout()
    plt.savefig(saida_png, dpi=150)
    plt.close()
    return saida_png


if __name__ == '__main__':
    caminho = gerar_grafico_saldo_mensal()
    print(f'Gráfico salvo em: {caminho}')
