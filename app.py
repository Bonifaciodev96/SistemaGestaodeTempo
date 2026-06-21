# app.py — Motor Backend do Sistema de Controle de Tempo VEM
# Stack: Flask 2.0+ / SQLite 3 / Python 3.10+
# Regras: Caminhos Absolutos | JSON is Law (SCHEMA.md) | Offline-First

import os
import io
import csv
import sqlite3
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_from_directory, Response

# === Configuração com Caminhos Absolutos ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, 'static')
DB_PATH = os.path.join(BASE_DIR, 'database.db')
ADMIN_TOKEN = 'vem-admin-2026'

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path='/static')


# === Banco de Dados (SQLite) ===

def get_db():
    """Conexão com o banco SQLite local."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Cria as 3 tabelas conforme SCHEMA.md."""
    print(f"🗄️  Inicializando banco em: {DB_PATH}")
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            empresa TEXT,
            status TEXT DEFAULT 'ATIVO',
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS projetos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            nome TEXT NOT NULL,
            status TEXT DEFAULT 'ATIVO',
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        );

        CREATE TABLE IF NOT EXISTS atividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            projeto_id INTEGER,
            atividade_nome TEXT NOT NULL,
            observacoes TEXT,
            status TEXT DEFAULT 'EM_ANDAMENTO',
            inicio_em DATETIME NOT NULL,
            fim_em DATETIME,
            tempo_total_segundos INTEGER DEFAULT 0,
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id),
            FOREIGN KEY (projeto_id) REFERENCES projetos(id)
        );
    """)
    conn.close()
    print("✅ Banco inicializado com sucesso.")


# === Helpers ===

def validate_admin_token():
    """Valida o token de admin via Header (nunca na URL)."""
    token = request.headers.get('X-Admin-Token')
    if token != ADMIN_TOKEN:
        return False
    return True


def format_seconds(total_seconds):
    """Converte segundos em formato HH:MM:SS."""
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def parse_datetime(dt_str):
    """Parse datetime string, always returning a naive datetime (strips timezone info)."""
    if not dt_str:
        return None
    dt = datetime.fromisoformat(dt_str)
    # Strip timezone info to ensure consistent naive datetime arithmetic
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt

# === Rota Principal ===

@app.route('/')
def index():
    """Serve o index.html da pasta static/."""
    print("🏠 Servindo página principal...")
    return send_from_directory(STATIC_DIR, 'index.html')


# === Rotas de Clientes ===

@app.route('/api/clientes', methods=['POST'])
def criar_cliente():
    """Cadastra um novo cliente. Campos: nome (obrigatório), empresa."""
    data = request.get_json()
    if not data or not data.get('nome'):
        print("⚠️  Erro: Nome do cliente é obrigatório.")
        return jsonify({"erro": "Campo 'nome' é obrigatório."}), 400

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO clientes (nome, empresa) VALUES (?, ?)",
        (data['nome'], data.get('empresa'))
    )
    conn.commit()
    cliente_id = cursor.lastrowid
    conn.close()

    print(f"✅ Cliente cadastrado: {data['nome']} (ID: {cliente_id})")
    return jsonify({"id": cliente_id, "nome": data['nome']}), 201


@app.route('/api/clientes', methods=['GET'])
def listar_clientes():
    """Lista todos os clientes ativos."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM clientes WHERE status = 'ATIVO' ORDER BY nome"
    ).fetchall()
    conn.close()

    clientes = [dict(r) for r in rows]
    print(f"📋 Listando {len(clientes)} clientes ativos.")
    return jsonify(clientes)


# === Rotas de Projetos ===

@app.route('/api/projetos', methods=['POST'])
def criar_projeto():
    """Cadastra um novo projeto vinculado a um cliente."""
    data = request.get_json()
    if not data or not data.get('nome') or not data.get('cliente_id'):
        print("⚠️  Erro: Nome e cliente_id são obrigatórios.")
        return jsonify({
            "erro": "Campos 'nome' e 'cliente_id' são obrigatórios."
        }), 400

    conn = get_db()
    # RN02: Validar que o cliente existe
    cliente = conn.execute(
        "SELECT id FROM clientes WHERE id = ? AND status = 'ATIVO'",
        (data['cliente_id'],)
    ).fetchone()

    if not cliente:
        conn.close()
        print(f"⚠️  Erro: Cliente ID {data['cliente_id']} não encontrado.")
        return jsonify({"erro": "Cliente não encontrado."}), 404

    cursor = conn.execute(
        "INSERT INTO projetos (cliente_id, nome) VALUES (?, ?)",
        (data['cliente_id'], data['nome'])
    )
    conn.commit()
    projeto_id = cursor.lastrowid
    conn.close()

    print(f"✅ Projeto cadastrado: {data['nome']} (ID: {projeto_id})")
    return jsonify({"id": projeto_id, "nome": data['nome']}), 201


@app.route('/api/projetos', methods=['GET'])
def listar_projetos():
    """Lista projetos. Filtra por cliente_id se fornecido."""
    cliente_id = request.args.get('cliente_id')
    conn = get_db()

    if cliente_id:
        rows = conn.execute(
            "SELECT * FROM projetos WHERE cliente_id = ? AND status = 'ATIVO' ORDER BY nome",
            (cliente_id,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM projetos WHERE status = 'ATIVO' ORDER BY nome"
        ).fetchall()

    conn.close()
    projetos = [dict(r) for r in rows]
    print(f"📋 Listando {len(projetos)} projetos.")
    return jsonify(projetos)


# === Rotas de Atividades ===

@app.route('/api/atividades', methods=['POST'])
def iniciar_atividade():
    """Inicia uma nova atividade com cronômetro."""
    data = request.get_json()
    if not data or not data.get('cliente_id') or not data.get('atividade_nome'):
        print("⚠️  Erro: cliente_id e atividade_nome são obrigatórios.")
        return jsonify({
            "erro": "Campos 'cliente_id' e 'atividade_nome' são obrigatórios."
        }), 400

    conn = get_db()

    # RN02: Validar que o cliente existe
    cliente = conn.execute(
        "SELECT id, nome FROM clientes WHERE id = ? AND status = 'ATIVO'",
        (data['cliente_id'],)
    ).fetchone()
    if not cliente:
        conn.close()
        return jsonify({"erro": "Cliente não encontrado."}), 404

    # RN01: Apenas uma atividade EM_ANDAMENTO por vez
    ativa = conn.execute(
        "SELECT id FROM atividades WHERE status = 'EM_ANDAMENTO'"
    ).fetchone()
    if ativa:
        conn.close()
        print(f"⚠️  Bloqueado: Já existe atividade EM_ANDAMENTO (ID: {ativa['id']})")
        return jsonify({
            "erro": "Já existe uma atividade em andamento. Finalize ou pause antes de iniciar outra.",
            "atividade_ativa_id": ativa['id']
        }), 409

    inicio = data.get('inicio_em', datetime.utcnow().isoformat())

    cursor = conn.execute("""
        INSERT INTO atividades (cliente_id, projeto_id, atividade_nome, observacoes, inicio_em)
        VALUES (?, ?, ?, ?, ?)
    """, (
        data['cliente_id'],
        data.get('projeto_id'),
        data['atividade_nome'],
        data.get('observacoes'),
        inicio
    ))
    conn.commit()
    atividade_id = cursor.lastrowid
    conn.close()

    print(f"▶️  Atividade iniciada: '{data['atividade_nome']}' para {cliente['nome']} (ID: {atividade_id})")
    return jsonify({
        "id": atividade_id,
        "status": "EM_ANDAMENTO",
        "inicio_em": inicio
    }), 201


@app.route('/api/atividades/pausar', methods=['POST'])
def pausar_atividade():
    """Pausa a atividade em andamento, acumulando o tempo."""
    data = request.get_json()
    if not data or not data.get('atividade_id'):
        return jsonify({"erro": "Campo 'atividade_id' é obrigatório."}), 400

    conn = get_db()
    atividade = conn.execute(
        "SELECT * FROM atividades WHERE id = ? AND status = 'EM_ANDAMENTO'",
        (data['atividade_id'],)
    ).fetchone()

    if not atividade:
        conn.close()
        return jsonify({"erro": "Atividade não encontrada ou não está em andamento."}), 404

    # Calcular tempo decorrido desde o início/retomada (usando UTC para consistência com JS)
    agora = datetime.utcnow()
    inicio = parse_datetime(atividade['inicio_em'])
    tempo_decorrido = int((agora - inicio).total_seconds())
    tempo_acumulado = atividade['tempo_total_segundos'] + tempo_decorrido

    conn.execute("""
        UPDATE atividades
        SET status = 'PAUSADA', tempo_total_segundos = ?
        WHERE id = ?
    """, (tempo_acumulado, data['atividade_id']))
    conn.commit()
    conn.close()

    print(f"⏸️  Atividade pausada (ID: {data['atividade_id']}) — Tempo acumulado: {format_seconds(tempo_acumulado)}")
    return jsonify({
        "id": data['atividade_id'],
        "status": "PAUSADA",
        "tempo_total_segundos": tempo_acumulado,
        "tempo_formatado": format_seconds(tempo_acumulado)
    })


@app.route('/api/atividades/retomar', methods=['POST'])
def retomar_atividade():
    """Retoma uma atividade pausada."""
    data = request.get_json()
    if not data or not data.get('atividade_id'):
        return jsonify({"erro": "Campo 'atividade_id' é obrigatório."}), 400

    conn = get_db()

    # RN01: Verificar se já existe outra EM_ANDAMENTO
    ativa = conn.execute(
        "SELECT id FROM atividades WHERE status = 'EM_ANDAMENTO'"
    ).fetchone()
    if ativa:
        conn.close()
        return jsonify({
            "erro": "Já existe uma atividade em andamento. Finalize ou pause antes de retomar.",
            "atividade_ativa_id": ativa['id']
        }), 409

    atividade = conn.execute(
        "SELECT * FROM atividades WHERE id = ? AND status = 'PAUSADA'",
        (data['atividade_id'],)
    ).fetchone()

    if not atividade:
        conn.close()
        return jsonify({"erro": "Atividade não encontrada ou não está pausada."}), 404

    # Atualizar inicio_em para agora em UTC (para cálculo do próximo intervalo)
    agora = datetime.utcnow().isoformat()
    conn.execute("""
        UPDATE atividades
        SET status = 'EM_ANDAMENTO', inicio_em = ?
        WHERE id = ?
    """, (agora, data['atividade_id']))
    conn.commit()
    conn.close()

    print(f"▶️  Atividade retomada (ID: {data['atividade_id']})")
    return jsonify({
        "id": data['atividade_id'],
        "status": "EM_ANDAMENTO",
        "inicio_em": agora
    })


@app.route('/api/atividades/finalizar', methods=['POST'])
def finalizar_atividade():
    """Finaliza uma atividade, calculando o tempo total automaticamente."""
    data = request.get_json()
    if not data or not data.get('atividade_id'):
        return jsonify({"erro": "Campo 'atividade_id' é obrigatório."}), 400

    conn = get_db()
    atividade = conn.execute(
        "SELECT * FROM atividades WHERE id = ? AND status IN ('EM_ANDAMENTO', 'PAUSADA')",
        (data['atividade_id'],)
    ).fetchone()

    if not atividade:
        conn.close()
        return jsonify({"erro": "Atividade não encontrada ou já finalizada."}), 404

    agora = datetime.utcnow()
    fim = data.get('fim_em', agora.isoformat())

    # RS03: Cálculo automático do tempo total (usando UTC para consistência com JS)
    if atividade['status'] == 'EM_ANDAMENTO':
        inicio = parse_datetime(atividade['inicio_em'])
        tempo_decorrido = int((agora - inicio).total_seconds())
        tempo_total = atividade['tempo_total_segundos'] + tempo_decorrido
    else:
        # Se estava pausada, o tempo já está acumulado
        tempo_total = atividade['tempo_total_segundos']

    conn.execute("""
        UPDATE atividades
        SET status = 'FINALIZADA', fim_em = ?, tempo_total_segundos = ?
        WHERE id = ?
    """, (fim, tempo_total, data['atividade_id']))
    conn.commit()
    conn.close()

    print(f"✅ Atividade finalizada (ID: {data['atividade_id']}) — Tempo total: {format_seconds(tempo_total)}")
    return jsonify({
        "id": data['atividade_id'],
        "status": "FINALIZADA",
        "fim_em": fim,
        "tempo_total_segundos": tempo_total,
        "tempo_formatado": format_seconds(tempo_total)
    })


@app.route('/api/atividades', methods=['GET'])
def listar_atividades():
    """Lista atividades com filtros opcionais."""
    conn = get_db()

    query = """
        SELECT a.*, c.nome as cliente, p.nome as projeto
        FROM atividades a
        LEFT JOIN clientes c ON a.cliente_id = c.id
        LEFT JOIN projetos p ON a.projeto_id = p.id
        WHERE 1=1
    """
    params = []

    # Filtros opcionais
    cliente_id = request.args.get('cliente_id')
    if cliente_id:
        query += " AND a.cliente_id = ?"
        params.append(cliente_id)

    projeto_id = request.args.get('projeto_id')
    if projeto_id:
        query += " AND a.projeto_id = ?"
        params.append(projeto_id)

    status = request.args.get('status')
    if status:
        query += " AND a.status = ?"
        params.append(status)

    data_inicio = request.args.get('data_inicio')
    if data_inicio:
        query += " AND a.inicio_em >= ?"
        params.append(data_inicio)

    data_fim = request.args.get('data_fim')
    if data_fim:
        query += " AND a.inicio_em <= ?"
        params.append(data_fim)

    query += " ORDER BY a.criado_em DESC"

    rows = conn.execute(query, params).fetchall()
    conn.close()

    atividades = [dict(r) for r in rows]
    print(f"📋 Listando {len(atividades)} atividades.")
    return jsonify(atividades)


# === Rota Dashboard ===

@app.route('/api/dashboard', methods=['GET'])
def dashboard():
    """Retorna métricas consolidadas conforme SCHEMA.md."""
    conn = get_db()

    agora_utc = datetime.utcnow()
    hoje = agora_utc.strftime('%Y-%m-%d')
    inicio_semana = (agora_utc - timedelta(days=agora_utc.weekday())).strftime('%Y-%m-%d')

    # Horas hoje
    row = conn.execute("""
        SELECT COALESCE(SUM(tempo_total_segundos), 0) as total
        FROM atividades
        WHERE DATE(inicio_em) = ? AND status = 'FINALIZADA'
    """, (hoje,)).fetchone()
    horas_hoje = row['total']

    # Horas da semana
    row = conn.execute("""
        SELECT COALESCE(SUM(tempo_total_segundos), 0) as total
        FROM atividades
        WHERE DATE(inicio_em) >= ? AND status = 'FINALIZADA'
    """, (inicio_semana,)).fetchone()
    horas_semana = row['total']

    # Atividades concluídas (total)
    row = conn.execute(
        "SELECT COUNT(*) as total FROM atividades WHERE status = 'FINALIZADA'"
    ).fetchone()
    atividades_concluidas = row['total']

    # Clientes ativos
    row = conn.execute(
        "SELECT COUNT(*) as total FROM clientes WHERE status = 'ATIVO'"
    ).fetchone()
    clientes_ativos = row['total']

    # Atividade em andamento
    ativa = conn.execute("""
        SELECT a.*, c.nome as cliente, p.nome as projeto
        FROM atividades a
        LEFT JOIN clientes c ON a.cliente_id = c.id
        LEFT JOIN projetos p ON a.projeto_id = p.id
        WHERE a.status = 'EM_ANDAMENTO'
        LIMIT 1
    """).fetchone()

    atividade_em_andamento = None
    if ativa:
        inicio = parse_datetime(ativa['inicio_em'])
        tempo_decorrido = int((datetime.utcnow() - inicio).total_seconds()) + ativa['tempo_total_segundos']
        atividade_em_andamento = {
            "id": ativa['id'],
            "cliente": ativa['cliente'],
            "projeto": ativa['projeto'],
            "atividade_nome": ativa['atividade_nome'],
            "tempo_decorrido": format_seconds(tempo_decorrido),
            "tempo_decorrido_segundos": tempo_decorrido,
            "inicio_em": ativa['inicio_em']
        }

    conn.close()

    resultado = {
        "horas_hoje": format_seconds(horas_hoje),
        "horas_hoje_segundos": horas_hoje,
        "horas_semana": format_seconds(horas_semana),
        "horas_semana_segundos": horas_semana,
        "atividades_concluidas": atividades_concluidas,
        "clientes_ativos": clientes_ativos,
        "atividade_em_andamento": atividade_em_andamento
    }

    print(f"📊 Dashboard: {format_seconds(horas_hoje)} hoje | {format_seconds(horas_semana)} semana | {atividades_concluidas} concluídas")
    return jsonify(resultado)


# === Rota Exportação CSV ===

@app.route('/api/exportar/csv', methods=['GET'])
def exportar_csv():
    """Exporta registros de tempo em CSV com BOM (Excel-compatível)."""
    conn = get_db()

    query = """
        SELECT c.nome as cliente, p.nome as projeto, a.atividade_nome,
               DATE(a.inicio_em) as data, TIME(a.inicio_em) as inicio,
               TIME(a.fim_em) as termino, a.tempo_total_segundos, a.status
        FROM atividades a
        LEFT JOIN clientes c ON a.cliente_id = c.id
        LEFT JOIN projetos p ON a.projeto_id = p.id
        WHERE a.status = 'FINALIZADA'
    """
    params = []

    cliente_id = request.args.get('cliente_id')
    if cliente_id:
        query += " AND a.cliente_id = ?"
        params.append(cliente_id)

    data_inicio = request.args.get('data_inicio')
    if data_inicio:
        query += " AND a.inicio_em >= ?"
        params.append(data_inicio)

    data_fim = request.args.get('data_fim')
    if data_fim:
        query += " AND a.inicio_em <= ?"
        params.append(data_fim)

    query += " ORDER BY a.inicio_em DESC"

    rows = conn.execute(query, params).fetchall()
    conn.close()

    # Gerar CSV com BOM para Excel
    output = io.StringIO()
    output.write('\ufeff')  # BOM UTF-8
    writer = csv.writer(output, delimiter=';')
    writer.writerow(['Cliente', 'Projeto', 'Atividade', 'Data', 'Início', 'Término', 'Tempo Total', 'Status'])

    for r in rows:
        writer.writerow([
            r['cliente'] or '',
            r['projeto'] or '',
            r['atividade_nome'],
            r['data'],
            r['inicio'],
            r['termino'] or '',
            format_seconds(r['tempo_total_segundos']),
            r['status']
        ])

    print(f"📤 Exportando {len(rows)} registros em CSV.")
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=relatorio_tempo.csv'}
    )


# === Inicialização ===

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Sistema de Controle de Tempo VEM")
    print(f"📁 Diretório base: {BASE_DIR}")
    print(f"🗄️  Banco de dados: {DB_PATH}")
    print("=" * 50)
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
