// app.js — Lógica Frontend do Sistema de Controle de Tempo VEM
// Stack: JavaScript Vanilla | Offline-First | JSON is Law (SCHEMA.md)

(function () {
    'use strict';

    // === Estado da Aplicação ===
    const state = {
        atividadeAtiva: null,     // Atividade EM_ANDAMENTO atual
        timerInterval: null,      // Intervalo do cronômetro
        timerStartTime: null,     // Timestamp de início do timer visual
        timerAccumulated: 0,      // Tempo acumulado (para pausas)
        clientes: [],
        projetos: [],
        atividades: []
    };

    // === API Helper ===
    const API = {
        async get(url) {
            try {
                const res = await fetch(url);
                if (!res.ok) throw new Error(await res.text());
                return await res.json();
            } catch (err) {
                console.error(`❌ GET ${url}:`, err);
                throw err;
            }
        },

        async post(url, data) {
            try {
                const res = await fetch(url, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                const json = await res.json();
                if (!res.ok) throw new Error(json.erro || 'Erro desconhecido');
                return json;
            } catch (err) {
                console.error(`❌ POST ${url}:`, err);
                throw err;
            }
        }
    };

    // === Toast Notifications ===
    function showToast(message, type = 'info') {
        const container = document.getElementById('toast-container');
        const icons = { success: '✅', error: '❌', info: 'ℹ️' };
        const toast = document.createElement('div');
        toast.className = `toast toast--${type}`;
        toast.innerHTML = `
            <span class="toast__icon">${icons[type]}</span>
            <span class="toast__message">${message}</span>
            <button class="toast__close" aria-label="Fechar notificação">&times;</button>
        `;

        toast.querySelector('.toast__close').addEventListener('click', () => removeToast(toast));
        container.appendChild(toast);

        setTimeout(() => removeToast(toast), 4000);
    }

    function removeToast(toast) {
        if (!toast.parentNode) return;
        toast.classList.add('removing');
        setTimeout(() => toast.remove(), 300);
    }

    // === Formatação ===
    function formatSeconds(totalSeconds) {
        const h = Math.floor(totalSeconds / 3600);
        const m = Math.floor((totalSeconds % 3600) / 60);
        const s = totalSeconds % 60;
        return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    }

    function formatDateTime(isoString) {
        if (!isoString) return '—';
        const d = new Date(isoString);
        return d.toLocaleString('pt-BR', {
            day: '2-digit', month: '2-digit', year: 'numeric',
            hour: '2-digit', minute: '2-digit'
        });
    }

    function formatDate(isoString) {
        if (!isoString) return '—';
        const d = new Date(isoString);
        return d.toLocaleDateString('pt-BR');
    }

    function formatTime(isoString) {
        if (!isoString) return '—';
        const d = new Date(isoString);
        return d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
    }

    // === Timer Display ===
    function startTimerDisplay(initialSeconds) {
        stopTimerDisplay();
        state.timerStartTime = Date.now() - (initialSeconds * 1000);
        
        updateTimerDisplay();
        state.timerInterval = setInterval(updateTimerDisplay, 1000);
    }

    function pauseTimerDisplay() {
        stopTimerDisplay();
        if (state.timerStartTime) {
            const elapsed = Date.now() - state.timerStartTime;
            state.timerAccumulated += Math.floor(elapsed / 1000);
        }
    }

    function resetTimerDisplay() {
        stopTimerDisplay();
        state.timerAccumulated = 0;
        state.timerStartTime = null;
        document.getElementById('timer-display').textContent = '00:00:00';
    }

    function stopTimerDisplay() {
        if (state.timerInterval) {
            clearInterval(state.timerInterval);
            state.timerInterval = null;
        }
    }

    function updateTimerDisplay() {
        if (!state.timerStartTime) return;
        
        const elapsed = Date.now() - state.timerStartTime;
        const totalSeconds = state.timerAccumulated + Math.floor(elapsed / 1000);
        
        const display = document.getElementById('timer-display');
        display.textContent = formatSeconds(totalSeconds);
        display.className = 'timer-display__time timer-display__time--active';
    }

    // === UI Updates ===
    function updateUIForState(newState) {
        const buttons = {
            'iniciar': document.getElementById('btn-iniciar'),
            'pausar': document.getElementById('btn-pausar'),
            'retomar': document.getElementById('btn-retomar'),
            'finalizar': document.getElementById('btn-finalizar')
        };

        const statusDot = document.querySelector('.status-dot');
        const statusText = document.getElementById('header-status-text');
        const timerDisplay = document.getElementById('timer-display');
        const timerActiveBadge = document.getElementById('timer-active-badge');

        // Resetar todos os botões
        Object.values(buttons).forEach(btn => btn.classList.add('hidden'));

        switch (newState) {
            case 'idle':
                buttons.iniciar.classList.remove('hidden');
                statusDot.style.background = '#64748b';
                statusText.textContent = 'Ocioso';
                timerDisplay.className = 'timer-display__time';
                timerActiveBadge.classList.add('hidden');
                break;
            
            case 'running':
                buttons.pausar.classList.remove('hidden');
                buttons.finalizar.classList.remove('hidden');
                statusDot.style.background = '#10b981';
                statusText.textContent = 'Ativo';
                timerActiveBadge.classList.remove('hidden');
                break;
            
            case 'paused':
                buttons.retomar.classList.remove('hidden');
                buttons.finalizar.classList.remove('hidden');
                statusDot.style.background = '#f59e0b';
                statusText.textContent = 'Pausado';
                timerDisplay.className = 'timer-display__time timer-display__time--paused';
                break;
        }
    }

    function showSuccessFeedback() {
        const feedback = document.getElementById('success-feedback');
        if (feedback) {
            feedback.classList.add('active');
            setTimeout(() => {
                feedback.classList.remove('active');
            }, 3000);
        }
    }

    // === Select Population ===
    function populateSelect(selectId, data, valueField, labelField, placeholder = '') {
        const select = document.getElementById(selectId);
        select.innerHTML = placeholder ? `<option value="">${placeholder}</option>` : '';
        
        data.forEach(item => {
            const option = document.createElement('option');
            option.value = item[valueField];
            option.textContent = item[labelField];
            select.appendChild(option);
        });
    }

    // === Data Loading ===
    async function loadClientes() {
        try {
            state.clientes = await API.get('/api/clientes');
            populateSelect('select-cliente', state.clientes, 'id', 'nome', 'Selecione o cliente');
            populateSelect('filter-cliente', state.clientes, 'id', 'nome', 'Todos os clientes');
            populateSelect('modal-projeto-cliente', state.clientes, 'id', 'nome', 'Selecione o cliente');
        } catch (err) {
            console.error('Erro ao carregar clientes:', err);
            showToast('Erro ao carregar clientes', 'error');
        }
    }

    async function loadProjetos(clienteId) {
        try {
            state.projetos = clienteId ? 
                await API.get(`/api/projetos?cliente_id=${clienteId}`) : 
                [];
            
            populateSelect('select-projeto', state.projetos, 'id', 'nome', 'Sem projeto');
        } catch (err) {
            console.error('Erro ao carregar projetos:', err);
            showToast('Erro ao carregar projetos', 'error');
        }
    }

    async function loadDashboard() {
        try {
            const data = await API.get('/api/dashboard');
            
            document.getElementById('metric-hours-today').textContent = data.horas_hoje;
            document.getElementById('metric-hours-week').textContent = data.horas_semana;
            document.getElementById('metric-completed').textContent = data.atividades_concluidas;
            document.getElementById('metric-clients').textContent = data.clientes_ativos;

            // Restaurar timer ativo se existir
            if (data.atividade_em_andamento) {
                state.atividadeAtiva = data.atividade_em_andamento;
                updateUIForState('running');

                const activityInfo = document.getElementById('timer-activity-info');
                activityInfo.textContent = `${data.atividade_em_andamento.cliente} — ${data.atividade_em_andamento.atividade_nome}`;

                // Calcular tempo já decorrido e iniciar timer visual
                startTimerDisplay(data.atividade_em_andamento.tempo_decorrido_segundos);
            }
        } catch (err) {
            console.error('Erro ao carregar dashboard:', err);
        }
    }

    async function loadAtividades() {
        try {
            const clienteFilter = document.getElementById('filter-cliente').value;
            const statusFilter = document.getElementById('filter-status').value;

            let url = '/api/atividades?';
            if (clienteFilter) url += `cliente_id=${clienteFilter}&`;
            if (statusFilter) url += `status=${statusFilter}&`;

            state.atividades = await API.get(url);
            renderHistoryTable(state.atividades);
        } catch (err) {
            console.error('Erro ao carregar atividades:', err);
            showToast('Erro ao carregar atividades', 'error');
        }
    }

    function renderHistoryTable(atividades) {
        const tbody = document.getElementById('history-tbody');
        const emptyState = document.getElementById('history-empty');
        
        tbody.innerHTML = '';
        
        if (atividades.length === 0) {
            emptyState.classList.remove('hidden');
            return;
        }
        
        emptyState.classList.add('hidden');

        atividades.forEach(a => {
            const tr = document.createElement('tr');
            const badgeClass = a.status === 'EM_ANDAMENTO' ? 'badge--em-andamento'
                : a.status === 'PAUSADA' ? 'badge--pausada'
                : 'badge--finalizada';

            tr.innerHTML = `
                <td>${a.cliente || '—'}</td>
                <td>${a.projeto || '—'}</td>
                <td>${a.atividade_nome}</td>
                <td class="cell-time">${formatDateTime(a.inicio_em)}</td>
                <td class="cell-time">${a.fim_em ? formatDateTime(a.fim_em) : '—'}</td>
                <td class="cell-time">${formatSeconds(a.tempo_total_segundos)}</td>
                <td><span class="badge ${badgeClass}">${a.status.replace('_', ' ')}</span></td>
            `;
            tbody.appendChild(tr);
        });
    }

    // === Ações do Cronômetro ===
    async function iniciarAtividade() {
        const clienteId = document.getElementById('select-cliente').value;
        const projetoId = document.getElementById('select-projeto').value;
        const atividade = document.getElementById('input-atividade').value.trim();
        const observacoes = document.getElementById('input-observacoes').value.trim();

        if (!clienteId) {
            showToast('Selecione um cliente.', 'error');
            document.getElementById('select-cliente').focus();
            return;
        }

        if (!atividade) {
            showToast('Informe o nome da atividade.', 'error');
            document.getElementById('input-atividade').focus();
            return;
        }

        try {
            const result = await API.post('/api/atividades', {
                cliente_id: parseInt(clienteId),
                projeto_id: projetoId ? parseInt(projetoId) : null,
                atividade_nome: atividade,
                observacoes: observacoes || null,
                inicio_em: new Date().toISOString()
            });

            state.atividadeAtiva = result;

            // Encontrar nomes para exibição
            const clienteNome = document.getElementById('select-cliente').selectedOptions[0].textContent;
            const activityInfo = document.getElementById('timer-activity-info');
            activityInfo.textContent = `${clienteNome} — ${atividade}`;

            updateUIForState('running');
            startTimerDisplay(0);
            showToast('Atividade iniciada!', 'success');

            // Atualizar dados
            loadDashboard();
            loadAtividades();
        } catch (err) {
            showToast(err.message, 'error');
        }
    }

    async function pausarAtividade() {
        if (!state.atividadeAtiva) return;

        try {
            const result = await API.post('/api/atividades/pausar', {
                atividade_id: state.atividadeAtiva.id
            });

            pauseTimerDisplay();
            // Atualizar tempo acumulado com resposta do servidor
            state.timerAccumulated = result.tempo_total_segundos;

            updateUIForState('paused');
            showToast(`Pausado — ${result.tempo_formatado}`, 'info');

            loadDashboard();
            loadAtividades();
        } catch (err) {
            showToast(err.message, 'error');
        }
    }

    async function retomarAtividade() {
        if (!state.atividadeAtiva) return;

        try {
            const result = await API.post('/api/atividades/retomar', {
                atividade_id: state.atividadeAtiva.id
            });

            state.atividadeAtiva = { ...state.atividadeAtiva, ...result };

            const badge = document.getElementById('timer-active-badge');
            if (badge) {
                badge.querySelector('.badge').className = 'badge badge--em-andamento';
                badge.querySelector('.badge').innerHTML = '<span class="status-dot"></span> Em Andamento';
            }

            updateUIForState('running');
            startTimerDisplay(state.timerAccumulated);
            showToast('Atividade retomada!', 'success');

            loadDashboard();
            loadAtividades();
        } catch (err) {
            showToast(err.message, 'error');
        }
    }

    async function finalizarAtividade() {
        if (!state.atividadeAtiva) return;

        try {
            const result = await API.post('/api/atividades/finalizar', {
                atividade_id: state.atividadeAtiva.id,
                fim_em: new Date().toISOString()
            });

            resetTimerDisplay();
            state.atividadeAtiva = null;
            updateUIForState('idle');

            // Mostrar feedback de sucesso simples
            showSuccessFeedback();
            showToast(`Finalizado — ${result.tempo_formatado}`, 'success');

            // Limpar formulário
            document.getElementById('input-atividade').value = '';
            document.getElementById('input-observacoes').value = '';

            loadDashboard();
            loadAtividades();
        } catch (err) {
            showToast(err.message, 'error');
        }
    }

    // === Modais ===
    function openModal(modalId) {
        document.getElementById(modalId).classList.add('active');
    }

    function closeModal(modalId) {
        document.getElementById(modalId).classList.remove('active');
    }

    async function salvarCliente() {
        const nome = document.getElementById('modal-cliente-nome').value.trim();
        const empresa = document.getElementById('modal-cliente-empresa').value.trim();

        if (!nome) {
            showToast('Nome do cliente é obrigatório.', 'error');
            return;
        }

        try {
            const novoCliente = await API.post('/api/clientes', {
                nome: nome,
                empresa: empresa || null
            });

            closeModal('modal-cliente');
            // Limpar campos do modal
            document.getElementById('modal-cliente-nome').value = '';
            document.getElementById('modal-cliente-empresa').value = '';

            showToast('Cliente salvo com sucesso!', 'success');
            // Aguardar carregamento completo e então selecionar o novo cliente
            await loadClientes();
            const select = document.getElementById('select-cliente');
            select.value = novoCliente.id;
            await loadProjetos(novoCliente.id);
        } catch (err) {
            showToast(err.message, 'error');
        }
    }

    async function salvarProjeto() {
        const clienteId = document.getElementById('modal-projeto-cliente').value;
        const nome = document.getElementById('modal-projeto-nome').value.trim();

        if (!clienteId) {
            showToast('Selecione um cliente.', 'error');
            return;
        }

        if (!nome) {
            showToast('Nome do projeto é obrigatório.', 'error');
            return;
        }

        try {
            await API.post('/api/projetos', {
                cliente_id: parseInt(clienteId),
                nome: nome
            });

            closeModal('modal-projeto');
            showToast('Projeto salvo com sucesso!', 'success');
            loadProjetos(clienteId);
        } catch (err) {
            showToast(err.message, 'error');
        }
    }

    // === Exportar CSV ===
    function exportarCSV() {
        const clienteId = document.getElementById('filter-cliente').value;
        let url = '/api/exportar/csv?';
        if (clienteId) url += `cliente_id=${clienteId}&`;

        window.open(url, '_blank');
        showToast('Download do relatório iniciado.', 'info');
    }

    // === Event Listeners ===
    function initEventListeners() {
        // Cronômetro
        document.getElementById('btn-iniciar').addEventListener('click', iniciarAtividade);
        document.getElementById('btn-pausar').addEventListener('click', pausarAtividade);
        document.getElementById('btn-retomar').addEventListener('click', retomarAtividade);
        document.getElementById('btn-finalizar').addEventListener('click', finalizarAtividade);

        // Filtro de cliente → carregar projetos
        document.getElementById('select-cliente').addEventListener('change', (e) => {
            loadProjetos(e.target.value);
        });

        // Filtros do histórico
        document.getElementById('filter-cliente').addEventListener('change', loadAtividades);
        document.getElementById('filter-status').addEventListener('change', loadAtividades);

        // CSV
        document.getElementById('btn-export-csv').addEventListener('click', exportarCSV);

        // Modal Cliente
        document.getElementById('btn-add-cliente').addEventListener('click', () => openModal('modal-cliente'));
        document.getElementById('modal-cliente-close').addEventListener('click', () => closeModal('modal-cliente'));
        document.getElementById('modal-cliente-cancel').addEventListener('click', () => closeModal('modal-cliente'));
        document.getElementById('modal-cliente-save').addEventListener('click', salvarCliente);

        // Modal Projeto
        document.getElementById('btn-add-projeto').addEventListener('click', () => {
            // Pre-selecionar o cliente atual no modal
            const clienteId = document.getElementById('select-cliente').value;
            if (clienteId) {
                document.getElementById('modal-projeto-cliente').value = clienteId;
            }
            openModal('modal-projeto');
        });
        document.getElementById('modal-projeto-close').addEventListener('click', () => closeModal('modal-projeto'));
        document.getElementById('modal-projeto-cancel').addEventListener('click', () => closeModal('modal-projeto'));
        document.getElementById('modal-projeto-save').addEventListener('click', salvarProjeto);

        // Click outside to close modals
        document.querySelectorAll('.modal-overlay').forEach(modal => {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    closeModal(modal.id);
                }
            });
        });
    }

    // === Inicialização ===
    function init() {
        // Configurar data atual
        const dateElement = document.getElementById('header-date');
        if (dateElement) {
            const now = new Date();
            dateElement.textContent = now.toLocaleDateString('pt-BR', {
                weekday: 'long',
                day: 'numeric',
                month: 'long',
                year: 'numeric'
            });
        }

        // Inicializar listeners
        initEventListeners();

        // Carregar dados iniciais
        loadClientes();
        loadDashboard();
        loadAtividades();

        console.log('VEM Time Tracker inicializado com sucesso!');
    }

    // Iniciar aplicação quando DOM estiver pronto
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();