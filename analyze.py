import csv
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, date

LIMITE_SUSPEITO = 10000.00
DEFAULT_SUSPECT_THRESHOLD = LIMITE_SUSPEITO


def formatar_moeda(valor):
    """Format numeric values as Brazilian currency (R$ X.XXX,XX)."""
    if valor is None:
        return 'R$ 0,00'
    v = float(valor)
    formatted = f"{v:,.2f}".replace(',', '#').replace('.', ',').replace('#', '.')
    return f'R$ {formatted}'


def ler_csv(path):
    try:
        with open(path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            return [row for row in reader if any((value or '').strip() for value in row.values())]
    except FileNotFoundError:
        print(f'Arquivo não encontrado: {path}')
        raise


def try_parse_date(value):
    """Parse date ONLY in AAAA-MM-DD format (requirement)."""
    if not value or not value.strip():
        return None
    value = value.strip()
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except ValueError:
        return None


def validar_registro(reg, seen_ids):
    errors = []
    norm = dict(reg)

    record_id = (reg.get('id') or '').strip()
    if not record_id:
        errors.append('id ausente')
    elif not record_id.isdigit():
        errors.append(f'id não numérico: {record_id}')
    elif record_id in seen_ids:
        errors.append('id duplicado')

    data_raw = (reg.get('data') or '').strip()
    parsed_date = try_parse_date(data_raw)
    if parsed_date is None:
        errors.append(f'data inválida: {data_raw}')
    else:
        norm['data'] = parsed_date.isoformat()

    cliente_id = (reg.get('cliente_id') or '').strip()
    if not cliente_id:
        errors.append('cliente_id ausente')
    norm['cliente_id'] = cliente_id

    tipo = (reg.get('tipo') or '').strip().lower()
    if tipo not in {'debito', 'credito'}:
        errors.append(f'tipo inválido: {reg.get("tipo")}')
    norm['tipo'] = tipo

    valor_raw = (reg.get('valor') or '').strip()
    try:
        norm['valor'] = float(valor_raw)
    except (TypeError, ValueError):
        errors.append(f'valor inválido: {valor_raw}')
        norm['valor'] = None

    if norm['valor'] is not None and norm['valor'] <= 0:
        errors.append(f'valor deve ser maior que zero: {valor_raw}')
        norm['valor'] = None

    norm['descricao'] = (reg.get('descricao') or '').strip()
    norm['categoria'] = (reg.get('categoria') or '').strip()
    return len(errors) == 0, errors, norm


def limpar_dados(rows):
    clean = []
    invalid = []
    seen_ids = set()

    for row in rows:
        try:
            row_id = (row.get('id') or '').strip()
            if row_id and row_id in seen_ids:
                invalid.append({'row': row, 'errors': ['id duplicado']})
                continue

            valid, errors, norm = validar_registro(row, seen_ids)
            if valid:
                if row_id:
                    seen_ids.add(row_id)
                clean.append(norm)
            else:
                if row_id:
                    seen_ids.add(row_id)
                invalid.append({'row': row, 'errors': errors})
        except Exception as exc:
            invalid.append({'row': row, 'errors': [f'erro inesperado: {exc}']})

    return clean, invalid


def calcular_intervalo_dias(clean_rows):
    """Calculate days between oldest and newest transaction (requirement)."""
    if not clean_rows:
        return None
    datas = [datetime.strptime(row['data'], '%Y-%m-%d').date() for row in clean_rows]
    dias = (max(datas) - min(datas)).days
    return dias


def calcular_metricas_mensais(clean_rows):
    """Calculate monthly metrics including average, max, min values (requirement)."""
    meses = defaultdict(lambda: {'creditos': 0.0, 'debitos': 0.0, 'valores': [], 'count': 0})
    categorias = defaultdict(lambda: defaultdict(int))
    total_creditos = 0.0
    total_debitos = 0.0

    for row in clean_rows:
        mes = row['data'][:7]
        valor = row['valor'] or 0.0
        meses[mes]['valores'].append(valor)
        if row['tipo'] == 'credito':
            meses[mes]['creditos'] += valor
            total_creditos += valor
        else:
            meses[mes]['debitos'] += valor
            total_debitos += valor
        meses[mes]['count'] += 1
        categorias[mes][row.get('categoria') or ''] += 1

    metricas = {}
    for mes, valores in meses.items():
        todos_valores = valores['valores']
        media = sum(todos_valores) / len(todos_valores) if todos_valores else 0.0
        maior = max(todos_valores) if todos_valores else 0.0
        menor = min(todos_valores) if todos_valores else 0.0
        
        metricas[mes] = {
            'quantidade': valores['count'],
            'total_credito': valores['creditos'],
            'total_debito': valores['debitos'],
            'saldo': valores['creditos'] - valores['debitos'],
            'media': media,
            'maior_valor': maior,
            'menor_valor': menor,
            'top_categorias': sorted(categorias[mes].items(), key=lambda item: item[1], reverse=True)[:3],
        }
    return {
        'totais': {
            'creditos': total_creditos,
            'debitos': total_debitos,
            'saldo': total_creditos - total_debitos,
            'transacoes_validas': len(clean_rows),
        },
        'mensal': metricas,
    }


def detectar_suspeitas(clean_rows, threshold=LIMITE_SUSPEITO):
    """Detect transactions above LIMITE_SUSPEITO threshold (requirement)."""
    suspeitas = []
    for row in clean_rows:
        if row['valor'] and row['valor'] > threshold:
            suspeitas.append(row)
    return suspeitas


def extrair_periodo_analisado(clean_rows):
    if not clean_rows:
        return None, None
    datas = [datetime.strptime(row['data'], '%Y-%m-%d').date() for row in clean_rows]
    return min(datas), max(datas)


def exibir_resumo_limpeza(total_lidas, total_validas, total_invalidas):
    """Display cleanup summary in the required format (requirement)."""
    print('\n=== Resumo da Limpeza ===\n')
    print(f'Total de linhas lidas: {total_lidas}')
    print(f'Linhas válidas: {total_validas}')
    print(f'Linhas inválidas: {total_invalidas}')


def gerar_relatorio_terminal(metricas, suspeitas, intervalo_dias):
    """Generate formatted terminal report with required format (requirement)."""
    print('\n===== RELATÓRIO MENSAL =====')
    print(f"\nTotal de transações válidas: {metricas['totais']['transacoes_validas']}")
    print(f"Créditos totais: {formatar_moeda(metricas['totais']['creditos'])}")
    print(f"Débitos totais: {formatar_moeda(metricas['totais']['debitos'])}")
    print(f"Saldo consolidado: {formatar_moeda(metricas['totais']['saldo'])}")
    if intervalo_dias is not None:
        print(f"Dias entre transação mais antiga e mais recente: {intervalo_dias}")

    for mes in sorted(metricas['mensal'].keys()):
        item = metricas['mensal'][mes]
        print(f'\nMês: {mes}')
        print(f"  Transações: {item['quantidade']}")
        print(f"  Total crédito: {formatar_moeda(item['total_credito'])}")
        print(f"  Total débito:  {formatar_moeda(item['total_debito'])}")
        print(f"  Saldo:         {formatar_moeda(item['saldo'])}")
        print(f"  Media:         {formatar_moeda(item['media'])}")
        print(f"  Maior valor:   {formatar_moeda(item['maior_valor'])}")
        print(f"  Menor valor:   {formatar_moeda(item['menor_valor'])}")

    print('\n===== TRANSAÇÕES SUSPEITAS =====')
    if not suspeitas:
        print('Nenhuma transação suspeita encontrada.')
    else:
        for row in suspeitas:
            print(f"ID: {row.get('id')} | Cliente: {row.get('cliente_id')} | Data: {row.get('data')} | Valor: {formatar_moeda(row.get('valor'))}")


def salvar_json(result, path):
    dirpath = os.path.dirname(path)
    if dirpath:
        os.makedirs(dirpath, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


def run(path='transacoes.csv', output_path='relatorio.json', threshold=LIMITE_SUSPEITO):
    rows = ler_csv(path)
    clean_rows, invalid_rows = limpar_dados(rows)
    
    # Exibir resumo de limpeza (requisito)
    exibir_resumo_limpeza(len(rows), len(clean_rows), len(invalid_rows))
    
    # Calcular intervalo de dias (requisito)
    intervalo_dias = calcular_intervalo_dias(clean_rows)
    data_inicial, data_final = extrair_periodo_analisado(clean_rows)
    
    metricas = calcular_metricas_mensais(clean_rows)
    suspeitas = detectar_suspeitas(clean_rows, threshold)
    
    # Build JSON with required structure (requirement)
    result = {
        'gerado_em': date.today().isoformat(),
        'total_transacoes_validas': len(clean_rows),
        'total_transacoes_invalidas': len(invalid_rows),
        'resumo_mensal': metricas['mensal'],
        'periodo_analisado': {
            'inicio': data_inicial.isoformat() if data_inicial else None,
            'fim': data_final.isoformat() if data_final else None,
        },
        'transacoes_suspeitas': [
            {
                'id': row.get('id'),
                'cliente_id': row.get('cliente_id'),
                'data': row.get('data'),
                'valor': float(row.get('valor')) if row.get('valor') else None,
            }
            for row in suspeitas
        ],
        'dias_intervalo': intervalo_dias,
    }
    salvar_json(result, output_path)
    gerar_relatorio_terminal(metricas, suspeitas, intervalo_dias)
    print(f'\nResultado salvo em: {output_path}')
    return result


if __name__ == '__main__':
    csv_path = sys.argv[1] if len(sys.argv) > 1 else 'transacoes.csv'
    out_path = sys.argv[2] if len(sys.argv) > 2 else 'relatorio.json'
    try:
        threshold = float(sys.argv[3]) if len(sys.argv) > 3 else LIMITE_SUSPEITO
    except Exception:
        threshold = LIMITE_SUSPEITO
    run(csv_path, out_path, threshold)
