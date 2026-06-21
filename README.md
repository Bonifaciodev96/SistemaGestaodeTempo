# ⏱️ Sistema de Controle de Tempo

Um sistema prático e eficiente de gestão de tempo, desenvolvido para rastrear horas trabalhadas em diferentes projetos e clientes.

## 🚀 Tecnologias Utilizadas

- **Backend:** Python com Flask
- **Banco de Dados:** SQLite (leve e embutido)
- **Frontend:** HTML, CSS e JavaScript (Vanilla)

## 📋 Funcionalidades

- **Clientes e Projetos:** Cadastro e organização de clientes e projetos vinculados.
- **Rastreamento de Tempo:** Cronômetro integrado para medir exatamente o tempo gasto em cada atividade.
- **Pausas e Retomadas:** Permite pausar uma atividade e retomá-la depois sem perder o progresso.
- **Dashboard:** Visão geral rápida das métricas de hoje e da semana atual.
- **Exportação:** Geração de relatórios em formato CSV compatível com Excel para análise ou faturamento.

## ⚙️ Como Executar o Projeto Localmente

1. **Pré-requisitos:** Certifique-se de ter o Python instalado na sua máquina.
2. Clone o repositório ou baixe a pasta do projeto.
3. Se necessário, instale as dependências (neste caso, o Flask):
   ```bash
   pip install flask
   ```
4. Execute o servidor:
   ```bash
   python app.py
   ```
5. Abra o navegador e acesse:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

## 📁 Estrutura Básica

- `app.py`: Arquivo principal com rotas e lógica do servidor Flask.
- `database.db`: Banco de dados gerado automaticamente.
- `static/`: Contém os arquivos da interface (HTML, CSS e JS).
