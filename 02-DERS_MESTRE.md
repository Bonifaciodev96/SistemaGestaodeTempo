# 📝 02-DERS_MESTRE.md: Especificação Mestre de Requisitos

## 📑 1. Identificação e Controle de Versão

- **Projeto:** Sistema para controle de tempo de tarefas
- **Versão:** 1.0 (Baseada no VEM).
- **Responsáveis:** Equipe de Engenharia.
- **Histórico:** Consolidação inicial pós-North Star.

---

## 🎯 2. Visão Geral e Escopo

- **Objetivo Central:** Permitir que prestadores de serviços de tecnologia registrem e acompanhem o tempo gasto em cada atividade, cliente e projeto, gerando dados precisos para análise de produtividade e rentabilidade.
- **Público-Alvo:** **João** (Prestador de Serviços que precisa controlar seu tempo de trabalho) e Ana (Gestora ou Proprietária de Agência que precisa acompanhar a distribuição das horas da equipe e a rentabilidade dos clientes).
- **Fora de Escopo:** Aplicativos nativos, integrações complexas com ferramentas de terceiros, monitoramento invasivo de atividades do computador e funcionalidades financeiras avançadas (Princípio Karpathy contra o bloat).

---

## 👥 3. Requisitos de Usuário (RU)

*Descrições abstratas das necessidades, escritas em linguagem natural para stakeholders.*

- **RU01:** O prestador de serviços deseja iniciar e encerrar o registro de tempo de suas atividades com poucos cliques.
- **RU02:** O prestador de serviços deseja visualizar quanto tempo foi dedicado a cada cliente, projeto e tarefa.
- **RU03:** O prestador de serviços deseja consultar seu histórico de atividades para entender como seu tempo está sendo distribuído ao longo do dia, semana e mês.
- **RU04:** OA gestora deseja acompanhar o tempo registrado por cada membro da equipe em tempo real.
- **RU05:**  A gestora deseja gerar relatórios consolidados para analisar a produtividade e a rentabilidade de clientes, projetos e colaboradores.
- **RU06:** A gestora deseja exportar os registros de tempo em formato compatível com planilhas para análises externas


---

## ⚙️ 4. Requisitos de Sistema (RS)

*Detalhamento técnico das funções para orientar a implementação pela IA.*

- **RS01:** O sistema deve validar que apenas uma atividade pode estar com status `EM_ANDAMENTO` simultaneamente por usuário.
- **RS02:** O motor de persistência deve utilizar **SQLite** local para garantir operação sem internet.
- **RS03:** O campo `tempo_total_segundos` deve ser calculado automaticamente pelo sistema (diferença entre `inicio_em` e `fim_em`), nunca informado manualmente.
- **RS04:** Toda atividade deve estar obrigatoriamente vinculada a um `cliente_id` válido cadastrado no sistema.

---

## ✅ 5. Requisitos Funcionais (RF) e Priorização

*Funcionalidades específicas mapeadas por prioridade.*

| ID | Descrição do Requisito | Tipo | Prioridade | Critério de Aceite (Sucesso) |
| :--- | :--- | :--- | :--- | :--- |
| **RF01** | Registrar início, pausa e finalização de atividades com cronômetro. | RS | **Essencial** | Prestador inicia/pausa/finaliza atividade em < 15s com tempo calculado automaticamente. |
| **RF02** | Cadastrar clientes e projetos vinculados. | RS | **Essencial** | Cliente/projeto cadastrado e disponível para seleção ao iniciar atividade. |
| **RF03** | Visualizar dashboard com métricas de tempo (horas hoje, semana, atividades concluídas). | RS | **Essencial** | Dashboard atualizado em tempo real após cada registro. |
| **RF04** | Consultar histórico de atividades com filtros por cliente, projeto, período e status. | RS | **Importante** | Tabela exibida com dados corretos e filtros funcionais. |
| **RF05** | Exportar registros de tempo em CSV com BOM. | RS | **Importante** | Arquivo gerado com cabeçalhos `cliente, projeto, atividade, data, inicio, termino, tempo_total, status`. |
| **RF06** | Painel administrativo com autenticação por token. | RS | **Essencial** | Token via Header `X-Admin-Token` (nunca na URL). |

> **Legenda de Prioridade:**
>
> - **Essencial:** Imprescindível para o funcionamento básico (Regra 80/20).
> - **Importante:** O sistema opera sem ele, mas com lacunas de controle.
> - **Desejável:** Funcionalidades acessórias para versões futuras (Giro do PDCA).

---

## 📏 6. Regras de Negócio (RN)

*Restrições que controlam a operação e a integridade do sistema.*

| ID | Descrição da Regra | Requisito Relacionado |
| :--- | :--- | :--- |
| **RN01** | Um prestador não pode possuir mais de uma atividade com status `EM_ANDAMENTO` simultaneamente. | RF01, RS01 |
| **RN02** | Toda atividade deve estar vinculada a um `cliente_id` válido cadastrado no sistema. | RF01, RS04 |
| **RN03** | A data/hora de término (`fim_em`) deve ser obrigatoriamente posterior à data/hora de início (`inicio_em`). | RF01, RS03 |
| **RN04** | Atividades finalizadas não podem ser excluídas fisicamente; devem ser apenas arquivadas para preservar o histórico. | RF04 |

---

## 🛡️ 7. Requisitos Não Funcionais (RNF)

*Atributos de qualidade seguindo o modelo **FURPS**.*

| ID | Nome / Atributo | Categoria | Prioridade | Descrição Técnica |
| :--- | :--- | :--- | :--- | :--- |
| **RNF01** | Latência Zero | Performance | **Essencial** | Resposta das APIs em menos de 2s em rede local. |
| **RNF02** | Acessibilidade AAA | Usabilidade | **Importante** | Seguir princípios **POUR** (WCAG). |
| **RNF03** | Offline-First | Confiabilidade | **Essencial** | Funcionar 100% sem dependência de internet ou CDNs. |

---

## ⚖️ 8. Diretrizes Karpathy de Implementação (VEM)

*Instruções comportamentais inegociáveis para a IA José e Ana.*

1. **Pense antes de codar:** Explicite suposições no `FINDINGS.md` se o RF for ambíguo.
2. **Simplicidade Radical:** Implementar o código mínimo (HTML/JS Vanilla) para satisfazer o contrato.
3. **Mudanças Cirúrgicas:** Ao corrigir erros de validação, altere apenas as linhas afetadas no `app.py`.

---

## 🔗 9. Matriz de Rastreabilidade Simples

*Mapeamento para garantir que nenhum objetivo do North Star foi esquecido.*

- **RU01** → RF01, RF02, RNF01, RN01 (registrar tempo com poucos cliques).
- **RU02** → RF03, RF04, RS03 (visualizar tempo por cliente/projeto/tarefa).
- **RU03** → RF04, RF05, RS02 (consultar histórico e exportar).
- **RU04** → RF03, RNF01 (acompanhar tempo em tempo real).
- **RU05** → RF03, RF04, RF05 (relatórios consolidados).
- **RU06** → RF05 (exportar registros em CSV).

---

**💡 Instrução para a IA:** Se durante o desenvolvimento for solicitada uma função que não esteja listada neste documento, você deve "empurrar de volta" (*push back*) citando a soberania do DERS e da Regra 80/20.
