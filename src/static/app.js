/**
 * ContractGuard AI — Frontend Single Page Application Logic
 */

const API_BASE = '/api/v1';

// Global application state
const state = {
    token: localStorage.getItem('cg_token') || null,
    currentUser: null,
    contracts: [],
    selectedContractId: null,
    currentAnalysis: null,
    agentTelemetry: [],
};

// Agent metadata directory for UI
const AGENTS_META = [
    { index: 0, name: 'DocumentIntakeAgent', role: 'Document Intake Specialist', icon: '📥' },
    { index: 1, name: 'ContractParsingAgent', role: 'Document Parser & OCR Specialist', icon: '🔍' },
    { index: 2, name: 'SecurityAuditAgent', role: 'Data Privacy & Security Auditor', icon: '🛡️' },
    { index: 3, name: 'ClauseExtractionAgent', role: 'Clause Identification & Boundary Parser', icon: '✂️' },
    { index: 4, name: 'ComplianceAgent', role: 'Regulatory & Corporate Policy Validator', icon: '📋' },
    { index: 5, name: 'HistoricalComparisonAgent', role: 'Legal Precedent & Knowledge Base Matcher', icon: '🏛️' },
    { index: 6, name: 'RiskAssessmentAgent', role: 'Quantitative Risk Assessor & Scorer', icon: '⚖️' },
    { index: 7, name: 'NegotiationAgent', role: 'Contract Redline & Counter-Offer Strategist', icon: '✍️' },
    { index: 8, name: 'ExecutiveSummaryAgent', role: 'C-Suite Legal Briefing Compiler', icon: '📊' },
];

// Document Ready Initialization
document.addEventListener('DOMContentLoaded', async () => {
    initAuth();
    initUploadAndSamples();
    initTabNavigation();
    initStepperListeners();
    initReportExportButtons();
    initApprovalForm();
    await checkCurrentUser();
    await loadContractsVault();
});

// Helper for authenticated fetch
async function apiFetch(endpoint, options = {}) {
    const headers = options.headers || {};
    if (state.token) {
        headers['Authorization'] = `Bearer ${state.token}`;
    }
    options.headers = headers;
    const res = await fetch(`${API_BASE}${endpoint}`, options);
    return res;
}

// -------------------------------------------------------------
// 1. AUTHENTICATION & IDENTITY
// -------------------------------------------------------------
function initAuth() {
    const authModal = document.getElementById('auth-modal');
    const btnOpenAuth = document.getElementById('btn-open-auth');
    const btnCloseAuth = document.getElementById('btn-close-auth');
    const btnLogout = document.getElementById('btn-logout');
    const tabLogin = document.getElementById('auth-tab-login');
    const tabRegister = document.getElementById('auth-tab-register');
    const formLogin = document.getElementById('login-form');
    const formRegister = document.getElementById('register-form');

    btnOpenAuth.addEventListener('click', () => authModal.classList.add('open'));
    btnCloseAuth.addEventListener('click', () => authModal.classList.remove('open'));

    tabLogin.addEventListener('click', () => {
        tabLogin.classList.add('active');
        tabRegister.classList.remove('active');
        formLogin.style.display = 'block';
        formRegister.style.display = 'none';
    });

    tabRegister.addEventListener('click', () => {
        tabRegister.classList.add('active');
        tabLogin.classList.remove('active');
        formRegister.style.display = 'block';
        formLogin.style.display = 'none';
    });

    // Quick demo account fills
    document.getElementById('btn-quick-counsel').addEventListener('click', () => {
        document.getElementById('login-email').value = 'counsel@contractguard.ai';
        document.getElementById('login-password').value = 'CounselPass2026!';
    });

    document.getElementById('btn-quick-admin').addEventListener('click', () => {
        document.getElementById('login-email').value = 'admin@contractguard.ai';
        document.getElementById('login-password').value = 'AdminPass2026!';
    });

    formLogin.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('login-email').value.trim();
        const password = document.getElementById('login-password').value.trim();

        try {
            const res = await fetch(`${API_BASE}/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password }),
            });
            if (!res.ok) {
                const err = await res.json();
                alert(err.detail || 'Login failed');
                return;
            }
            const data = await res.json();
            setSession(data.access_token, data.user);
            authModal.classList.remove('open');
        } catch (err) {
            alert('Login request failed: ' + err.message);
        }
    });

    formRegister.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('reg-email').value.trim();
        const password = document.getElementById('reg-password').value.trim();
        const role = document.getElementById('reg-role').value;

        try {
            const res = await fetch(`${API_BASE}/auth/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password, role }),
            });
            if (!res.ok) {
                const err = await res.json();
                alert(err.detail || 'Registration failed');
                return;
            }
            // Auto login
            const loginRes = await fetch(`${API_BASE}/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password }),
            });
            const data = await loginRes.json();
            setSession(data.access_token, data.user);
            authModal.classList.remove('open');
        } catch (err) {
            alert('Registration request failed: ' + err.message);
        }
    });

    btnLogout.addEventListener('click', () => {
        localStorage.removeItem('cg_token');
        state.token = null;
        state.currentUser = null;
        updateUserUI();
    });
}

function setSession(token, user) {
    state.token = token;
    state.currentUser = user;
    localStorage.setItem('cg_token', token);
    updateUserUI();
}

async function checkCurrentUser() {
    if (!state.token) {
        // Try logging in default counsel silently for seamless instant trial
        try {
            const res = await fetch(`${API_BASE}/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email: 'counsel@contractguard.ai', password: 'CounselPass2026!' }),
            });
            if (res.ok) {
                const data = await res.json();
                setSession(data.access_token, data.user);
                return;
            }
        } catch (_) {}
        updateUserUI();
        return;
    }

    try {
        const res = await apiFetch('/auth/me');
        if (res.ok) {
            const user = await res.json();
            state.currentUser = user;
        } else {
            localStorage.removeItem('cg_token');
            state.token = null;
            state.currentUser = null;
        }
    } catch (_) {
        state.token = null;
    }
    updateUserUI();
}

function updateUserUI() {
    const userBadge = document.getElementById('user-badge');
    const btnOpenAuth = document.getElementById('btn-open-auth');
    const headerEmail = document.getElementById('header-user-email');
    const headerRole = document.getElementById('header-user-role');

    if (state.currentUser) {
        userBadge.style.display = 'flex';
        btnOpenAuth.style.display = 'none';
        headerEmail.textContent = state.currentUser.email;
        headerRole.textContent = (state.currentUser.role || 'user').replace('_', ' ');
    } else {
        userBadge.style.display = 'none';
        btnOpenAuth.style.display = 'inline-block';
    }
}

// -------------------------------------------------------------
// 2. DOCUMENT UPLOAD & SAMPLE CONTRACTS
// -------------------------------------------------------------
function initUploadAndSamples() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const btnBrowse = document.getElementById('btn-browse-file');
    const btnSampleMsa = document.getElementById('btn-sample-msa');
    const btnSampleVendor = document.getElementById('btn-sample-vendor');
    const btnRunAnalysis = document.getElementById('btn-run-analysis');

    btnBrowse.addEventListener('click', () => fileInput.click());

    ['dragenter', 'dragover'].forEach(name => {
        dropZone.addEventListener(name, (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach(name => {
        dropZone.addEventListener(name, (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
        });
    });

    dropZone.addEventListener('drop', async (e) => {
        const files = e.dataTransfer.files;
        if (files && files.length > 0) {
            await uploadFile(files[0]);
        }
    });

    fileInput.addEventListener('change', async (e) => {
        if (fileInput.files && fileInput.files.length > 0) {
            await uploadFile(fileInput.files[0]);
        }
    });

    btnSampleMsa.addEventListener('click', async () => {
        await createSample('msa');
    });

    btnSampleVendor.addEventListener('click', async () => {
        await createSample('high_risk_vendor');
    });

    btnRunAnalysis.addEventListener('click', async () => {
        if (state.selectedContractId) {
            await runPipeline(state.selectedContractId);
        }
    });
}

async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);

    try {
        const res = await apiFetch('/contracts/upload', {
            method: 'POST',
            body: formData,
        });
        if (!res.ok) {
            const err = await res.json();
            alert('Upload error: ' + (err.detail || 'Upload failed'));
            return;
        }
        const contract = await res.json();
        await loadContractsVault();
        await selectContract(contract.id);
    } catch (err) {
        alert('File upload failed: ' + err.message);
    }
}

async function createSample(sampleKey) {
    const formData = new FormData();
    formData.append('sample_key', sampleKey);

    try {
        const res = await apiFetch('/contracts/sample', {
            method: 'POST',
            body: formData,
        });
        if (!res.ok) {
            const err = await res.json();
            alert('Sample creation failed: ' + err.detail);
            return;
        }
        const contract = await res.json();
        await loadContractsVault();
        await selectContract(contract.id);
    } catch (err) {
        alert('Sample error: ' + err.message);
    }
}

// -------------------------------------------------------------
// 3. CONTRACT VAULT
// -------------------------------------------------------------
async function loadContractsVault() {
    const vaultList = document.getElementById('vault-list');
    const vaultCount = document.getElementById('vault-count');

    try {
        const res = await apiFetch('/contracts');
        if (!res.ok) return;
        const data = await res.json();
        state.contracts = data.contracts || [];
        vaultCount.textContent = state.contracts.length;

        if (state.contracts.length === 0) {
            vaultList.innerHTML = '<div class="empty-tab-state">No contracts in vault. Upload one or load a sample contract.</div>';
            return;
        }

        vaultList.innerHTML = '';
        state.contracts.forEach(c => {
            const item = document.createElement('div');
            item.className = `vault-item ${c.id === state.selectedContractId ? 'active' : ''}`;
            item.id = `vault-item-${c.id}`;

            const riskTier = (c.severity || 'low').toLowerCase();
            const riskClass = `vault-risk-${riskTier}`;

            item.innerHTML = `
                <div class="vault-item-title" title="${c.title}">${c.title}</div>
                <div class="vault-item-meta">
                    <span class="status-badge status-${c.status}">${c.status}</span>
                    <span class="vault-risk-pill ${riskClass}">${c.risk_score_100}/100</span>
                </div>
            `;
            item.addEventListener('click', () => selectContract(c.id));
            vaultList.appendChild(item);
        });

        // Automatically select first contract if none selected
        if (!state.selectedContractId && state.contracts.length > 0) {
            await selectContract(state.contracts[0].id);
        }
    } catch (err) {
        vaultList.innerHTML = `<div class="empty-tab-state">Failed to load vault: ${err.message}</div>`;
    }
}

async function selectContract(contractId) {
    state.selectedContractId = contractId;

    // Highlight active vault item
    document.querySelectorAll('.vault-item').forEach(el => el.classList.remove('active'));
    const activeEl = document.getElementById(`vault-item-${contractId}`);
    if (activeEl) activeEl.classList.add('active');

    // Enable Run Pipeline button
    const btnRunAnalysis = document.getElementById('btn-run-analysis');
    btnRunAnalysis.disabled = false;

    // Fetch contract details
    try {
        const res = await apiFetch(`/contracts/${contractId}`);
        if (!res.ok) return;
        const contract = await res.json();

        // Update banner
        document.getElementById('active-contract-title').textContent = contract.title;
        const statusBadge = document.getElementById('active-contract-status');
        statusBadge.textContent = contract.status.toUpperCase();
        statusBadge.className = `status-badge status-${contract.status}`;

        document.getElementById('meta-upload-date').textContent = new Date(contract.created_at).toLocaleDateString();
        document.getElementById('meta-contract-id').textContent = `#${contract.id}`;
        document.getElementById('meta-contract-hash').textContent = (contract.metadata && contract.metadata.sha256) 
            ? contract.metadata.sha256.substring(0, 16) + '...' 
            : 'Pending Calculation';

        // Check if contract has already been analyzed
        if (contract.status === 'completed' && contract.metadata) {
            renderAnalysisResults(contract.metadata, contract);
        } else {
            resetWorkspaceForUnanalyzed();
        }

        // Load approval decision history
        await loadApprovalHistory(contractId);
    } catch (err) {
        console.error('Error selecting contract:', err);
    }
}

function resetWorkspaceForUnanalyzed() {
    state.currentAnalysis = null;
    state.agentTelemetry = [];
    resetStepperUI();

    document.getElementById('kpi-risk-score').textContent = '0';
    document.getElementById('kpi-meter-fill').style.width = '0%';
    const sevBadge = document.getElementById('kpi-severity-badge');
    sevBadge.textContent = 'LOW';
    sevBadge.className = 'severity-badge-lg sev-low';
    document.getElementById('kpi-severity-caption').textContent = 'Awaiting pipeline analysis';
    document.getElementById('kpi-violations-count').textContent = '0';
    document.getElementById('kpi-precedent-match').textContent = '-- %';

    document.getElementById('briefing-container').innerHTML = `
        <div class="empty-tab-state">
            <p>Ready for review. Click <strong>"Run 9-Agent Pipeline"</strong> above to trigger analysis.</p>
        </div>`;
    document.getElementById('redlines-list').innerHTML = '<div class="empty-tab-state">No redlines generated yet.</div>';
    document.getElementById('clauses-list').innerHTML = '<div class="empty-tab-state">No clauses extracted yet.</div>';
    document.getElementById('redline-tab-count').textContent = '0';

    document.getElementById('sec-emails-count').textContent = '0';
    document.getElementById('sec-phones-count').textContent = '0';
    document.getElementById('sec-ssns-count').textContent = '0';
    document.getElementById('sec-cards-count').textContent = '0';

    document.getElementById('btn-export-pdf').disabled = true;
    document.getElementById('btn-export-txt').disabled = true;
    document.getElementById('btn-submit-decision').disabled = true;
}

// -------------------------------------------------------------
// 4. LIVE 9-AGENT PIPELINE EXECUTION
// -------------------------------------------------------------
async function runPipeline(contractId) {
    const btnRunAnalysis = document.getElementById('btn-run-analysis');
    btnRunAnalysis.disabled = true;
    btnRunAnalysis.innerHTML = '<span>Executing 9 Agents...</span>';

    // Animate stepper progressively
    resetStepperUI();
    const progressText = document.getElementById('pipeline-progress-text');
    const progressBar = document.getElementById('pipeline-progress-bar');
    progressText.textContent = 'Running Agents...';

    let currentStep = 0;
    const interval = setInterval(() => {
        if (currentStep < 9) {
            const stepEl = document.getElementById(`step-${currentStep}`);
            if (stepEl) {
                const pill = stepEl.querySelector('.step-status-pill');
                pill.textContent = 'Active';
                pill.className = 'step-status-pill status-running';
            }
            currentStep++;
            progressBar.style.width = `${(currentStep / 9) * 85}%`;
        }
    }, 150);

    try {
        const res = await apiFetch(`/analysis/${contractId}`, {
            method: 'POST',
        });
        clearInterval(interval);

        if (!res.ok) {
            const err = await res.json();
            alert('Pipeline execution failed: ' + (err.detail || 'Unknown error'));
            progressText.textContent = 'Failed';
            progressBar.style.width = '100%';
            progressBar.style.background = 'var(--crimson-risk)';
            return;
        }

        const data = await res.json();
        progressBar.style.width = '100%';
        progressBar.style.background = 'linear-gradient(90deg, #0284c7, #10b981)';
        progressText.textContent = 'Complete';

        // Re-fetch full contract details to refresh state
        await selectContract(contractId);
        await loadContractsVault();
    } catch (err) {
        clearInterval(interval);
        alert('Network or pipeline error: ' + err.message);
    } finally {
        btnRunAnalysis.disabled = false;
        btnRunAnalysis.innerHTML = `
            <svg class="run-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <polygon points="5 3 19 12 5 21 5 3"/>
            </svg>
            <span>Run 9-Agent Pipeline</span>`;
    }
}

function resetStepperUI() {
    for (let i = 0; i < 9; i++) {
        const stepEl = document.getElementById(`step-${i}`);
        if (stepEl) {
            const pill = stepEl.querySelector('.step-status-pill');
            pill.textContent = 'Idle';
            pill.className = 'step-status-pill status-idle';
            stepEl.querySelector('.step-time').textContent = '—';
        }
    }
    document.getElementById('pipeline-progress-bar').style.width = '0%';
    document.getElementById('pipeline-progress-text').textContent = 'Ready';
}

function renderAnalysisResults(meta, contract) {
    state.currentAnalysis = meta;
    state.agentTelemetry = meta.telemetry || [];

    // 1. Update Stepper with actual execution timings and Done status
    state.agentTelemetry.forEach((t, i) => {
        const stepEl = document.getElementById(`step-${i}`);
        if (stepEl) {
            const pill = stepEl.querySelector('.step-status-pill');
            pill.textContent = 'Done';
            pill.className = 'step-status-pill status-done';
            stepEl.querySelector('.step-time').textContent = `${t.execution_time_ms} ms`;
        }
    });

    // 2. Update KPI Cards
    const score100 = meta.risk_score_100 || 0;
    document.getElementById('kpi-risk-score').textContent = score100;
    document.getElementById('kpi-meter-fill').style.width = `${score100}%`;

    const sev = (meta.severity || 'low').toLowerCase();
    const sevBadge = document.getElementById('kpi-severity-badge');
    sevBadge.textContent = sev.toUpperCase();
    sevBadge.className = `severity-badge-lg sev-${sev}`;

    const captions = {
        low: 'Acceptable commercial risk with standard terms',
        medium: 'Moderate risk requiring advisory revision',
        high: 'High corporate exposure; redlines required',
        critical: 'Severe risk; immediate counter-proposals required',
    };
    document.getElementById('kpi-severity-caption').textContent = captions[sev] || captions.low;
    document.getElementById('kpi-violations-count').textContent = meta.flagged_clauses || 0;

    // Calculate average precedent match
    let precedentMatchPct = '82%';
    if (meta.telemetry && meta.telemetry[5] && meta.telemetry[5].output_data) {
        const sim = meta.telemetry[5].output_data.average_precedent_similarity;
        if (sim !== undefined) {
            precedentMatchPct = `${Math.round(sim * 100)}%`;
        }
    }
    document.getElementById('kpi-precedent-match').textContent = precedentMatchPct;

    // 3. Render Tab 1: Executive Briefing
    const briefingContainer = document.getElementById('briefing-container');
    const rawMd = meta.executive_summary || 'Review complete.';
    briefingContainer.innerHTML = renderMarkdown(rawMd);

    // 4. Render Tab 2: Redlines
    const redlinesList = document.getElementById('redlines-list');
    const redlines = meta.redlines || [];
    document.getElementById('redline-tab-count').textContent = redlines.length;

    if (redlines.length === 0) {
        redlinesList.innerHTML = '<div class="empty-tab-state">No clauses required redline counter-drafting. Terms conform to policy.</div>';
    } else {
        redlinesList.innerHTML = '';
        redlines.forEach((rl, idx) => {
            const card = document.createElement('div');
            card.className = 'redline-card';

            const insPills = (rl.insertions || []).map(ins => `<span class="pill-ins">+ ${escapeHtml(ins)}</span>`).join('');
            const delPills = (rl.deletions || []).map(del => `<span class="pill-del">- ${escapeHtml(del)}</span>`).join('');

            card.innerHTML = `
                <div class="redline-card-header">
                    <div class="redline-tag-row">
                        <span class="redline-tag">${escapeHtml((rl.clause_type || 'General').toUpperCase())}</span>
                        <span class="redline-rationale">${escapeHtml(rl.rationale || '')}</span>
                    </div>
                    <span class="status-badge status-failed">Risk: ${rl.risk_score || 0.75}</span>
                </div>
                <div class="redline-grid">
                    <div class="redline-column col-orig">
                        <div class="col-header">[-] Counterparty Original Draft</div>
                        <div class="redline-text-orig">${escapeHtml(rl.original || '')}</div>
                    </div>
                    <div class="redline-column col-prop">
                        <div class="col-header">[+] ContractGuard Proposed Counter-Draft</div>
                        <div class="redline-text-prop">${escapeHtml(rl.proposed_redline || '')}</div>
                    </div>
                </div>
                <div class="diff-pills-row">
                    ${insPills}
                    ${delPills}
                </div>
            `;
            redlinesList.appendChild(card);
        });
    }

    // 5. Render Tab 3: Clauses
    const clausesList = document.getElementById('clauses-list');
    const clauses = (contract.clauses && contract.clauses.length > 0) 
        ? contract.clauses 
        : (meta.telemetry && meta.telemetry[3] ? meta.telemetry[3].output_data.clauses : []);

    if (!clauses || clauses.length === 0) {
        clausesList.innerHTML = '<div class="empty-tab-state">No clauses recorded.</div>';
    } else {
        clausesList.innerHTML = '';
        clauses.forEach((c, idx) => {
            const item = document.createElement('div');
            item.className = 'clause-item-card';

            const statusClass = c.compliance_status === 'compliant' ? 'status-completed' : (c.compliance_status === 'partial' ? 'status-processing' : 'status-failed');

            item.innerHTML = `
                <div class="clause-card-top">
                    <span class="clause-badge-tag">${escapeHtml((c.type_tag || 'general').toUpperCase())}</span>
                    <span class="status-badge ${statusClass}">${escapeHtml((c.compliance_status || 'Audited').toUpperCase())}</span>
                </div>
                <p class="clause-body-text">${escapeHtml(c.text || '')}</p>
                <div class="clause-policy-note"><strong>Assessment:</strong> ${escapeHtml(c.compliance_notes || 'Standard clause structure.')}</div>
            `;
            clausesList.appendChild(item);
        });
    }

    // 6. Render Tab 4: Security Stats & Audit Trail
    const pii = meta.pii_summary || {};
    document.getElementById('sec-emails-count').textContent = pii.emails || 0;
    document.getElementById('sec-phones-count').textContent = pii.phones || 0;
    document.getElementById('sec-ssns-count').textContent = pii.ssns || 0;
    document.getElementById('sec-cards-count').textContent = pii.credit_cards || 0;

    loadAuditTrail(contract.id);

    // 7. Enable action buttons
    document.getElementById('btn-export-pdf').disabled = false;
    document.getElementById('btn-export-txt').disabled = false;
    document.getElementById('btn-submit-decision').disabled = false;
}

async function loadAuditTrail(contractId) {
    const timeline = document.getElementById('audit-timeline');
    try {
        const res = await apiFetch(`/reports/${contractId}`);
        if (!res.ok) return;
        const report = await res.json();
        const logs = report.audit_logs || [];

        if (logs.length === 0) {
            timeline.innerHTML = '<div class="empty-tab-state">No audit logs found.</div>';
            return;
        }

        timeline.innerHTML = '';
        logs.forEach(log => {
            const row = document.createElement('div');
            row.className = 'audit-event-row';
            row.innerHTML = `
                <div>
                    <span class="audit-action-tag">[${escapeHtml(log.action)}]</span>
                    <span>${escapeHtml(log.details || '')}</span>
                </div>
                <span class="audit-time">${new Date(log.created_at).toLocaleTimeString()} UTC</span>
            `;
            timeline.appendChild(row);
        });
    } catch (_) {}
}

// -------------------------------------------------------------
// 5. ISOLATED AGENT TELEMETRY INSPECTOR MODAL
// -------------------------------------------------------------
function initStepperListeners() {
    const telemetryModal = document.getElementById('telemetry-modal');
    const btnClose = document.getElementById('btn-close-telemetry');
    const btnCopy = document.getElementById('btn-copy-telemetry');

    btnClose.addEventListener('click', () => telemetryModal.classList.remove('open'));

    // Close on background click
    telemetryModal.addEventListener('click', (e) => {
        if (e.target === telemetryModal) {
            telemetryModal.classList.remove('open');
        }
    });

    btnCopy.addEventListener('click', () => {
        const code = document.getElementById('modal-json-content').textContent;
        navigator.clipboard.writeText(code).then(() => {
            btnCopy.textContent = 'Copied!';
            setTimeout(() => (btnCopy.textContent = 'Copy JSON'), 1800);
        });
    });

    // Make all 9 step cards clickable!
    for (let i = 0; i < 9; i++) {
        const stepEl = document.getElementById(`step-${i}`);
        if (stepEl) {
            stepEl.addEventListener('click', () => openTelemetryModal(i));
        }
    }
}

function openTelemetryModal(agentIndex) {
    const meta = AGENTS_META[agentIndex] || AGENTS_META[0];
    const modal = document.getElementById('telemetry-modal');

    document.getElementById('modal-agent-icon').textContent = meta.icon;
    document.getElementById('modal-agent-name').textContent = meta.name;
    document.getElementById('modal-agent-role').textContent = meta.role;

    // Check if telemetry exists for this agent
    const record = state.agentTelemetry && state.agentTelemetry[agentIndex] 
        ? state.agentTelemetry[agentIndex] 
        : null;

    if (record) {
        document.getElementById('modal-exec-time').textContent = `${record.execution_time_ms} ms`;
        document.getElementById('modal-status').textContent = record.status;
        document.getElementById('modal-status').className = `badge-status-${record.status}`;
        document.getElementById('modal-input-summary').textContent = record.input_summary || 'Standard pipeline payload';
        document.getElementById('modal-json-content').textContent = JSON.stringify(record.output_data, null, 2);
    } else {
        document.getElementById('modal-exec-time').textContent = '0 ms';
        document.getElementById('modal-status').textContent = 'idle';
        document.getElementById('modal-input-summary').textContent = 'Pipeline has not executed this agent yet.';
        document.getElementById('modal-json-content').textContent = JSON.stringify({
            agent: meta.name,
            role: meta.role,
            status: "idle",
            message: "Execute the 9-Agent Pipeline to view real-time isolated inputs, outputs, and telemetry."
        }, null, 2);
    }

    modal.classList.add('open');
}

// -------------------------------------------------------------
// 6. DUAL-FORMAT REPORT EXPORTS (PDF & TXT)
// -------------------------------------------------------------
function initReportExportButtons() {
    const btnPdf = document.getElementById('btn-export-pdf');
    const btnTxt = document.getElementById('btn-export-txt');

    btnPdf.addEventListener('click', () => {
        if (!state.selectedContractId) return;
        window.open(`${API_BASE}/reports/${state.selectedContractId}/export?format=pdf`, '_blank');
    });

    btnTxt.addEventListener('click', () => {
        if (!state.selectedContractId) return;
        window.open(`${API_BASE}/reports/${state.selectedContractId}/export?format=txt`, '_blank');
    });
}

// -------------------------------------------------------------
// 7. LEGAL COUNSEL APPROVAL WORKFLOW
// -------------------------------------------------------------
function initApprovalForm() {
    const form = document.getElementById('approval-form');
    const feedback = document.getElementById('decision-feedback');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!state.selectedContractId) return;

        const choice = form.querySelector('input[name="approval-choice"]:checked')?.value || 'approved';
        const comments = document.getElementById('approval-notes').value.trim();

        try {
            const res = await apiFetch(`/approvals/${state.selectedContractId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ decision: choice, comments }),
            });

            if (!res.ok) {
                const err = await res.json();
                feedback.textContent = err.detail || 'Decision submission failed.';
                feedback.style.color = 'var(--crimson-risk)';
                return;
            }

            feedback.textContent = `Decision '${choice.toUpperCase()}' successfully recorded.`;
            feedback.style.color = 'var(--emerald-safe)';
            document.getElementById('approval-notes').value = '';
            await loadApprovalHistory(state.selectedContractId);
        } catch (err) {
            feedback.textContent = 'Error: ' + err.message;
            feedback.style.color = 'var(--crimson-risk)';
        }
    });
}

async function loadApprovalHistory(contractId) {
    const list = document.getElementById('decision-history-list');
    try {
        const res = await apiFetch(`/approvals/${contractId}`);
        if (!res.ok) return;
        const data = await res.json();
        const approvals = data.approvals || [];

        if (approvals.length === 0) {
            list.innerHTML = '<div class="empty-tab-state">No prior decisions recorded for this contract.</div>';
            return;
        }

        list.innerHTML = '';
        approvals.forEach(a => {
            const card = document.createElement('div');
            card.className = 'decision-history-card';
            card.innerHTML = `
                <div><strong>Decision:</strong> <span style="text-transform: uppercase;">${escapeHtml(a.decision)}</span></div>
                <div><strong>Counsel Notes:</strong> ${escapeHtml(a.comments || 'No comments.')}</div>
                <div style="font-size: 0.7rem; color: var(--text-muted); margin-top: 4px;">Recorded on ${new Date(a.created_at).toLocaleString()}</div>
            `;
            list.appendChild(card);
        });
    } catch (_) {}
}

// -------------------------------------------------------------
// 8. TAB CONTROLS & MARKDOWN HELPER
// -------------------------------------------------------------
function initTabNavigation() {
    const tabs = document.querySelectorAll('.tab-btn');
    tabs.forEach(btn => {
        btn.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

            btn.classList.add('active');
            const targetId = btn.getAttribute('data-tab');
            const targetContent = document.getElementById(targetId);
            if (targetContent) targetContent.classList.add('active');
        });
    });
}

function renderMarkdown(md) {
    if (!md) return '';
    let html = escapeHtml(md);

    // Headers
    html = html.replace(/^### (.*$)/gim, '<h3>$1</h3>');
    html = html.replace(/^#### (.*$)/gim, '<h4>$1</h4>');
    html = html.replace(/^## (.*$)/gim, '<h2>$1</h2>');

    // Bold
    html = html.replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>');

    // Italics
    html = html.replace(/\*(.*?)\*/gim, '<em>$1</em>');

    // Code inline
    html = html.replace(/`(.*?)`/gim, '<code class="hash-code">$1</code>');

    // Unordered lists
    html = html.replace(/^\- (.*$)/gim, '<li>$1</li>');

    // Numbered lists
    html = html.replace(/^\d+\. (.*$)/gim, '<li>$1</li>');

    // Horizontal rule
    html = html.replace(/^---$/gim, '<hr/>');

    // Paragraph line breaks
    html = html.replace(/\n\n/gim, '<br/><br/>');

    return html;
}

function escapeHtml(str) {
    if (!str) return '';
    return str
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}
