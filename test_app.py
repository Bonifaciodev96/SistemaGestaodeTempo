import os
import json
import pytest
from app import app, get_db, init_db, DB_PATH

# Configurar banco temporário para testes
app.config['TESTING'] = True

@pytest.fixture
def client():
    # Arrange: Preparar ambiente limpo
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    init_db()
    with app.test_client() as client:
        yield client
    
    # Cleanup
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

def test_criar_cliente(client):
    # Arrange
    payload = {"nome": "Cliente Teste", "empresa": "Empresa Teste"}
    
    # Act
    response = client.post('/api/clientes', json=payload)
    data = json.loads(response.data)
    
    # Assert
    assert response.status_code == 201
    assert data['nome'] == "Cliente Teste"
    assert "id" in data

def test_iniciar_atividade_sem_cliente_falha(client):
    # Arrange
    payload = {
        "cliente_id": 999, # Cliente inexistente
        "atividade_nome": "Tarefa Fantasma"
    }
    
    # Act
    response = client.post('/api/atividades', json=payload)
    
    # Assert
    assert response.status_code == 404
    data = json.loads(response.data)
    assert "Cliente não encontrado" in data["erro"]

def test_fluxo_completo_atividade(client):
    # Arrange
    client.post('/api/clientes', json={"nome": "Cliente A"})
    
    # Act 1: Iniciar
    res_inicio = client.post('/api/atividades', json={
        "cliente_id": 1,
        "atividade_nome": "Atividade 1"
    })
    id_atividade = json.loads(res_inicio.data)['id']
    
    # Assert 1
    assert res_inicio.status_code == 201
    
    # Act 2: Tentar iniciar outra concorrente (RN01)
    res_erro = client.post('/api/atividades', json={
        "cliente_id": 1,
        "atividade_nome": "Atividade 2"
    })
    
    # Assert 2
    assert res_erro.status_code == 409
    
    # Act 3: Finalizar
    res_fim = client.post('/api/atividades/finalizar', json={
        "atividade_id": id_atividade
    })
    
    # Assert 3
    assert res_fim.status_code == 200
    assert json.loads(res_fim.data)['status'] == 'FINALIZADA'
