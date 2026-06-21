# 📊 SCHEMA.md: Constituição dos Dados e Contratos de API

## 📑 1. Identificação do Modelo

**Projeto:** Sistema de Controle de Tempo  
**Arquiteta de Dados:** Ana (Backend)  
**Revisora:** Maria (Conformidade/LGPD)  
**Versão:** 1.0  

---

## 🏛️ 2. Entidades e Atributos (The Law)

*Esta tabela define os campos que serão persistidos no banco de dados SQLite local. Nenhuma implementação pode adicionar campos "enfeite" fora desta lista.*

### 📋 Tabela: `atividades`

Tabela: atividades
Campo	Tipo	Restrição	Descrição
id	Integer	Primary Key	Identificador único autoincremento.
cliente_id	Integer	Not Null	Identificador do cliente vinculado à atividade.
projeto_id	Integer	Nullable	Identificador do projeto vinculado.
atividade_nome	String	Not Null	Nome ou descrição da atividade executada.
observacoes	Text	Nullable	Observações adicionais sobre a atividade.
status	String	Default: 'EM_ANDAMENTO'	Estado da atividade (EM_ANDAMENTO, PAUSADA ou FINALIZADA).
inicio_em	DateTime	Not Null	Data e hora de início da atividade.
fim_em	DateTime	Nullable	Data e hora de finalização da atividade.
tempo_total_segundos	Integer	Default: 0	Tempo total registrado na atividade em segundos.
criado_em	DateTime	Default: NOW	Data e hora de criação do registro.
👤 Tabela: clientes
Campo	Tipo	Restrição	Descrição
id	Integer	Primary Key	Identificador único autoincremento.
nome	String	Not Null	Nome do cliente.
empresa	String	Nullable	Empresa ou marca do cliente.
status	String	Default: 'ATIVO'	Situação do cliente no sistema.
criado_em	DateTime	Default: NOW	Data de cadastro do cliente.
👤 Tabela: projetos
Campo	Tipo	Restrição	Descrição
id	Integer	Primary Key	Identificador único autoincremento.
cliente_id	Integer	Foreign Key	Cliente proprietário do projeto.
nome	String	Not Null	Nome do projeto.
status	String	Default: 'ATIVO'	Situação do projeto.
criado_em	DateTime	Default: NOW	Data de cadastro do projeto.

---

## 📜 3. Contrato de API (JSON is Law)

*Este é o formato exato que as requisições e respostas devem seguir para garantir o funcionamento Offline-First.*


### 📥 Entrada (POST /api/atividades)

```json
{
  "cliente_id": 1,
  "projeto_id": 1,
  "atividade_nome": "Otimização de campanha Google Ads",
  "observacoes": "Ajuste de palavras-chave e anúncios",
  "inicio_em": "2026-06-02T09:00:00"
}
```

### ⏸️ Pausar Atividade (POST /api/atividades/pausar)

```json
{
  "atividade_id": 15
}
```

### ✅ Finalizar Atividade (POST /api/atividades/finalizar)

```json
{
  "atividade_id": 15,
  "fim_em": "2026-06-02T10:42:35"
}
```


### 📤 Saída (GET /api/atividades)

```json
[
  {
    "id": 15,
    "cliente": "Adv Plus Marketing Jurídico",
    "projeto": "Google Ads",
    "atividade_nome": "Otimização de campanha",
    "status": "FINALIZADA",
    "tempo_total_segundos": 6155,
    "inicio_em": "2026-06-02T09:00:00Z",
    "fim_em": "2026-06-02T10:42:35Z"
  }
]
```

### 📤 Saída (GET /api/dashboard)

```json
{
  "horas_hoje": "05:42:15",
  "horas_semana": "28:15:40",
  "atividades_concluidas": 18,
  "clientes_ativos": 7,
  "atividade_em_andamento": {
    "cliente": "Adv Plus Marketing Jurídico",
    "atividade_nome": "Criação de anúncios Meta Ads",
    "tempo_decorrido": "00:34:12"
  }
}
```


---

## 🛡️ ## 🛡️ 4. Regras de Integridade e Validação

1. **Uma Atividade por Vez:** Um usuário não pode possuir mais de uma atividade com status `EM_ANDAMENTO` simultaneamente.

2. **Integridade Temporal:** A data e hora de término (`fim_em`) devem ser obrigatoriamente posteriores à data e hora de início (`inicio_em`).

3. **Tempo Válido:** O campo `tempo_total_segundos` deve ser calculado automaticamente pelo sistema, não podendo ser informado manualmente pelo usuário.

4. **Vinculação Obrigatória:** Toda atividade deve estar vinculada a um cliente válido cadastrado no sistema.

5. **Minimização de Dados:** Não é permitida a coleta de dados pessoais desnecessários como CPF, RG, endereço residencial ou informações bancárias nesta fase do MVP.

6. **Segurança:** Todas as rotas administrativas (`/api/dashboard`, `/api/clientes`, `/api/projetos` e `/api/relatorios`) exigem autenticação através do Header `X-Admin-Token` definido no `PROMPTS.md`.

7. **Imutabilidade do Histórico:** Atividades finalizadas não podem ser excluídas fisicamente do banco de dados. Caso necessário, devem ser apenas arquivadas ou marcadas como inativas para preservar o histórico operacional.

8. **Consistência Offline-First:** Registros criados durante períodos sem conexão devem ser armazenados localmente e sincronizados automaticamente quando a conexão for restabelecida.


---

## 🛂 5. Protocolo de Governança para Agentes

- **Ana (Backend):** Você está proibida de criar migrações de banco ou rotas que retornem dados fora deste esquema. Use nomes descritivos em português conforme este documento.
- **José (Frontend):** Seus `inputs` no `index.html` e os nomes de chaves no `fetch()` devem ser idênticos aos nomes dos campos desta constituição.
- **Maria (Auditora):** Reprove qualquer código que introduza campos não documentados ou que viole a regra de minimização de dados.

---

### 💡 Por que este arquivo é vital?

O `SCHEMA.md` elimina o **Vibe Coding** desordenado onde a IA "adivinha" os nomes das colunas. Ele funciona como o alicerce técnico que permite que o frontend e o backend sejam construídos em paralelo com a certeza de que "conversarão" a mesma língua.
