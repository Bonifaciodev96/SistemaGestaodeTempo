# 01-NORTH_STAR.md: Intenção e Limites do Projeto

## 🎯 1. Intenção Central (The North Star)

Criar um sistema que cronometre e reistre o tempo das atividades.

## 😫 2. O Problema Real (A Dor)

Prestadores de serviço de tecnologia (Gestortes de tráfego, desenvolvedores web, designers) não conseguem gerenciar o tempo gasto em cada terefa, gernado assim falta de organização de tempo das tarefas.

## 👥 3. Público-Alvo (As Personas)

Gestores de Tráfego
Criadores de site
Designers

## 🔍 4. Checklist de Descoberta (5 Questões)

Critérios fundamentais que a IA deve respeitar ao propor soluções:

Fonte do Dado: O próprio prestador de serviços registra o início, pausa e término das atividades através de uma interface web.

Entrega: Os registros de tempo devem ser armazenados imediatamente no banco de dados e disponibilizados em relatórios e dashboards em tempo real.

Regra de Ouro: O sistema deve eliminar controles manuais em planilhas, permitindo o acompanhamento automático e centralizado das horas trabalhadas.

Resiliência: O sistema deve preservar os registros de tempo mesmo em caso de queda de conexão, sincronizando os dados automaticamente quando a conexão for restabelecida.

Interface: Design Glassmorphism, premium, intuitivo e otimizado para desktop e dispositivos móveis, permitindo o registro rápido de atividades com o mínimo de cliques possível.

## 🚫 5. Limites e Fora de Escopo

🚫 5. Limites e Fora de Escopo

Para evitar o "scope creep" e manter a simplicidade Karpathy-style.

NÃO implementaremos integração com ferramentas externas de gestão de projetos (Trello, Asana, Monday, ClickUp) na primeira versão.

NÃO criaremos aplicativos nativos para App Store ou Play Store; o sistema será totalmente baseado na web.

NÃO utilizaremos monitoramento invasivo, como captura automática de tela, gravação de teclado ou rastreamento de atividades do computador.

NÃO implementaremos recursos financeiros avançados, como emissão de notas fiscais, cobrança de clientes ou controle contábil.

NÃO utilizaremos frameworks pesados (React, Vue ou Angular) se HTML, CSS e JavaScript Vanilla atenderem aos requisitos de desempenho e simplicidade.

## ⚖️ 6. Mindset de Simplicidade (Karpathy Style)

Este projeto segue a Regra 80/20: 80% do valor operacional será entregue com 20% do código.

Foco: Um sistema simples de controle de tempo que permita ao profissional iniciar, pausar e finalizar atividades, registrando automaticamente o tempo gasto em cada tarefa.

O MVP deve concentrar-se apenas nas funcionalidades essenciais:

Cadastro de clientes;
Cadastro de atividades/tarefas;
Cronômetro para registrar o tempo trabalhado;
Histórico de registros;
Relatórios básicos por cliente e atividade.

Qualquer funcionalidade que não contribua diretamente para o controle e análise do tempo trabalhado deve ser considerada secundária e deixada para versões futuras.

### 🛂 Instrução para a IA

"Antes de iniciar a Fase 2 (Requisitos), leia este arquivo. Qualquer funcionalidade sugerida que fira os limites do Item 5 ou o Mindset do Item 6 deve ser descartada imediatamente".
