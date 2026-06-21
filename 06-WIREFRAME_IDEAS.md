# 🗺️ 06-WIREFRAME_IDEAS.md: Arquitetura Visual e Esboços

## 📑 1. Objetivo da Arquitetura

Este documento serve como o "esqueleto" e guia visual para a implementação. Ele garante a aplicação da **Regra 80/20** (foco no que entrega valor) e do princípio **Data-First**, onde a interface respeita rigorosamente o contrato do `SCHEMA.md`.

---

## 👥 2. Diagrama de Caso de Uso (DCU)

*Visão funcional de alto nível descrevendo quem faz o quê no sistema.*

```mermaid
useCaseDiagram
    actor "Luis (Prestador)" as J
    actor "Admin (Gestor)" as A
    
    package "Sistema de Controle de Tempo VEM" {
        usecase "Iniciar/Pausar/Finalizar Atividade" as UC1
        usecase "Cadastrar Cliente/Projeto" as UC2
        usecase "Visualizar Dashboard" as UC3
        usecase "Exportar Relatório CSV" as UC4
    }
    
    J --> UC1
    J --> UC2
    J --> UC3
    A --> UC3
    A --> UC4
```

---

## 📱 3. Wireframe: Tela do João (Mobile-First)

*Foco: Registro ultra-rápido (< 15s) com design Glassmorphism.*

**Estrutura Visual:**

1. Header
Nome do sistema.
Logo da empresa ou avatar do usuário com efeito translúcido.
Exibição da data atual e cronômetro ativo (quando houver uma atividade em andamento).
2. Card Central (Glassmorphism)
Fundo com efeito blur e borda branca semitransparente.
Campo Cliente (seleção ou cadastro rápido).
Campo Projeto (opcional).
Campo Atividade/Tarefa com descrição clara do trabalho executado.
Botão Iniciar Cronômetro.
Botão Pausar Cronômetro.
Botão Finalizar Atividade.
3. Painel de Atividade Atual
Exibição do tempo decorrido em destaque.
Nome do cliente e atividade em execução.
Indicador visual de status (Em andamento, Pausado ou Finalizado).
4. Dashboard Resumido
Horas trabalhadas hoje.
Horas trabalhadas na semana.
Quantidade de atividades concluídas.
Cliente com maior volume de horas.
5. Botão CTA Principal
"Iniciar Atividade" quando não houver cronômetro ativo.
Cor sólida e contraste AAA para máxima visibilidade.
Posicionado de forma destacada em dispositivos móveis e desktop.

---

## 🖥️ 4. Wireframe: Painel da Ana (Desktop Admin)

*Foco: Gestão de dados e exportação limpa.*

**Estrutura Visual:**

1. Dashboard
Total de horas registradas hoje.
Total de horas registradas na semana.
Quantidade de atividades concluídas.
Quantidade de clientes ativos.
Indicadores atualizados em tempo real.
2. Tabela de Registros
Colunas:
Cliente
Projeto
Atividade
Data
Hora de Início
Hora de Término
Tempo Total
Status
3. Barra de Ação
Botão "Nova Atividade" para iniciar um novo registro.
Botão "Exportar CSV" para gerar relatórios compatíveis com Excel e Google Planilhas.
Filtros por:
Cliente
Projeto
Período
Status da atividade
4. Painel de Análise
Ranking de clientes por horas trabalhadas.
Ranking de atividades mais executadas.
Resumo de produtividade por período.
Identificação dos clientes que consomem mais tempo da operação.
---

## 🔄 5. Diagrama de Sequência (Fluxo de Dados)

Detalhamento da interação entre o usuário e o sistema de controle de tempo.

sequenceDiagram
    participant U as Prestador de Serviços (Frontend)
    participant S as Flask Server (Backend)
    participant DB as SQLite (database.db)

    U->>S: POST /api/atividades/iniciar
    Note over S: Valida os dados da atividade
    S->>DB: INSERT atividade + timestamp_inicio
    DB-->>S: Confirmação de persistência
    S-->>U: Status 200 (Atividade iniciada)

    U->>S: POST /api/atividades/finalizar
    S->>DB: UPDATE timestamp_fim + tempo_total
    DB-->>S: Confirmação de persistência
    S-->>U: Status 200 (Atividade finalizada)


---

## 🎨 6. Mock Data e Estética (The Vibe)

6. Mock Data e Estética (The Vibe)

Para validar a interface antes da conexão real com o backend, o Agente José deve usar:

Paleta de Cores: Gradientes lineares premium (Deep Blue → Dark Purple) com elementos Glassmorphism, transparências sutis e efeito de profundidade.
Mock Data: Utilizar clientes, projetos e atividades fictícias para simular cenários reais de uma agência ou prestador de serviços:
Cliente: GB Tráfego
Projeto: Campanha Google Ad
Atividade: Otimização de Palavras-Chave
Tempo Registrado: 01h42min
Comportamento: Ao iniciar uma atividade, o cronômetro deve aparecer com uma animação suave. Ao finalizar uma atividade, exibir uma confirmação visual elegante com um ícone de "Check" animado (SVG embutido) e atualizar automaticamente os indicadores do dashboard.
---

### 🛂 Instrução para a IA
>
> *"José, use este wireframe como base inegociável para o `index.html`. Não adicione 'enfeites' que aumentem a latência ou o consumo de dados. Ana, certifique-se de que o motor backend suporte exatamente o fluxo descrito no Diagrama de Sequência."*
