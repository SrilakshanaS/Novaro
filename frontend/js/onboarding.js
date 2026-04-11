/**
 * Onboarding Assessment Module
 * ─────────────────────────────
 * Multi-step wizard: psychological well-being → subject selection → subject tests → results
 */

// ── State ──
let currentStep = 1;
let questionData = null;          // from /api/assessment/questions
let psychResponses = {};          // { question_id: answer_index }
let selectedSubjects = [];        // ['mathematics', 'science', ...]
let subjectResponses = {};        // { mathematics: { math_1: 2, ... }, ... }
let activeTestSubject = null;     // currently shown subject tab

// ── Init ──
document.addEventListener('DOMContentLoaded', async () => {
    // Must be authenticated
    if (!API.isAuthenticated()) {
        window.location.href = '/';
        return;
    }

    // Check if already completed onboarding
    const user = API.getUser();
    if (user && user.onboarding_completed) {
        window.location.href = '/dashboard';
        return;
    }

    try {
        const resp = await API.get('/api/assessment/questions');
        questionData = resp;
        renderPsychQuestions();
        renderSubjectGrid();
    } catch (err) {
        console.error('Failed to load assessment questions:', err);
    }
});


// ═══════════════════════════════════════════════════════
//  STEP NAVIGATION
// ═══════════════════════════════════════════════════════

function goToStep(step) {
    // Validation before advancing
    if (step === 2 && Object.keys(psychResponses).length < 10) {
        return;
    }
    if (step === 3) {
        if (selectedSubjects.length < 2 || selectedSubjects.length > 4) return;
        initSubjectTests();
    }

    // Hide all steps
    document.querySelectorAll('.onboarding-step').forEach(el => {
        el.classList.remove('active');
    });

    // Show target step
    const target = document.getElementById(`step-${step}`);
    if (target) {
        target.classList.add('active');
    }

    // Update progress bar
    currentStep = step;
    updateProgress();
}

function updateProgress() {
    const fill = document.getElementById('progress-fill');
    const pct = ((currentStep) / 3) * 100;
    fill.style.width = `${pct}%`;

    document.querySelectorAll('.step-dot').forEach(dot => {
        const s = parseInt(dot.dataset.step);
        dot.classList.toggle('active', s <= currentStep);
        dot.classList.toggle('completed', s < currentStep);
    });
}


// ═══════════════════════════════════════════════════════
//  STEP 1 — PSYCHOLOGICAL QUESTIONNAIRE
// ═══════════════════════════════════════════════════════

function renderPsychQuestions() {
    const container = document.getElementById('psych-questions');
    if (!questionData) return;

    container.innerHTML = questionData.psychological_questions.map((q, idx) => `
        <div class="question-card" data-qid="${q.id}">
            <div class="question-number">${idx + 1}</div>
            <p class="question-text">${q.text}</p>
            <div class="option-group psych-options">
                ${q.options.map((opt, oi) => `
                    <button class="option-btn psych-opt" 
                            data-qid="${q.id}" 
                            data-idx="${oi}"
                            onclick="selectPsychAnswer('${q.id}', ${oi}, this)">
                        <span class="opt-indicator"></span>
                        ${opt}
                    </button>
                `).join('')}
            </div>
        </div>
    `).join('');
}

function selectPsychAnswer(qId, idx, el) {
    psychResponses[qId] = idx;

    // Update UI — unselect siblings, select this
    const card = el.closest('.question-card');
    card.querySelectorAll('.option-btn').forEach(b => b.classList.remove('selected'));
    el.classList.add('selected');

    // Mark card as answered
    card.classList.add('answered');

    // Enable/disable next button
    const answered = Object.keys(psychResponses).length;
    const btn = document.getElementById('btn-step1-next');
    btn.disabled = answered < 10;

    // Update counter badge if present
    const total = questionData.psychological_questions.length;
    btn.innerHTML = answered < total
        ? `${answered}/${total} answered`
        : `Continue <span class="btn-arrow">→</span>`;
}


// ═══════════════════════════════════════════════════════
//  STEP 2 — SUBJECT SELECTION
// ═══════════════════════════════════════════════════════

function renderSubjectGrid() {
    const grid = document.getElementById('subject-grid');
    if (!questionData) return;

    grid.innerHTML = questionData.available_subjects.map(s => `
        <div class="subject-card" data-subject="${s.id}" onclick="toggleSubject('${s.id}', this)">
            <div class="subject-icon">${s.icon}</div>
            <h3>${s.name}</h3>
            <p>${s.description}</p>
            <div class="subject-check">✓</div>
        </div>
    `).join('');
}

function toggleSubject(subjectId, el) {
    const idx = selectedSubjects.indexOf(subjectId);
    if (idx >= 0) {
        selectedSubjects.splice(idx, 1);
        el.classList.remove('selected');
    } else {
        if (selectedSubjects.length >= 4) return; // max 4
        selectedSubjects.push(subjectId);
        el.classList.add('selected');
    }

    // Update count
    const countEl = document.getElementById('subject-count');
    countEl.textContent = `${selectedSubjects.length} of 2–4 selected`;
    countEl.classList.toggle('valid', selectedSubjects.length >= 2 && selectedSubjects.length <= 4);

    // Enable/disable next
    const btn = document.getElementById('btn-step2-next');
    btn.disabled = selectedSubjects.length < 2 || selectedSubjects.length > 4;
}


// ═══════════════════════════════════════════════════════
//  STEP 3 — SUBJECT TESTS
// ═══════════════════════════════════════════════════════

function initSubjectTests() {
    // Init response containers
    selectedSubjects.forEach(sid => {
        if (!subjectResponses[sid]) subjectResponses[sid] = {};
    });

    // Render tabs
    renderTestTabs();

    // Show first subject
    activeTestSubject = selectedSubjects[0];
    showSubjectTest(activeTestSubject);
}

function renderTestTabs() {
    const tabs = document.getElementById('test-tabs');
    tabs.innerHTML = selectedSubjects.map(sid => {
        const subj = questionData.subject_questions[sid];
        return `
            <button class="test-tab ${sid === activeTestSubject ? 'active' : ''}" 
                    data-subject="${sid}"
                    onclick="showSubjectTest('${sid}')">
                <span>${subj.icon}</span>
                <span>${subj.name}</span>
                <span class="tab-badge" id="tab-badge-${sid}">0/5</span>
            </button>
        `;
    }).join('');
}

function showSubjectTest(subjectId) {
    activeTestSubject = subjectId;

    // Update tab active state
    document.querySelectorAll('.test-tab').forEach(t => {
        t.classList.toggle('active', t.dataset.subject === subjectId);
    });

    // Get questions
    const subj = questionData.subject_questions[subjectId];
    const area = document.getElementById('test-question-area');

    // Update header
    document.getElementById('test-title').textContent = `${subj.icon} ${subj.name}`;

    area.innerHTML = subj.questions.map((q, idx) => `
        <div class="question-card test-question" data-qid="${q.id}">
            <div class="question-number">${idx + 1}</div>
            <p class="question-text">${q.text}</p>
            <div class="option-group test-options">
                ${q.options.map((opt, oi) => `
                    <button class="option-btn test-opt ${subjectResponses[subjectId]?.[q.id] === oi ? 'selected' : ''}"
                            data-qid="${q.id}" 
                            data-idx="${oi}"
                            onclick="selectTestAnswer('${subjectId}', '${q.id}', ${oi}, this)">
                        <span class="opt-letter">${String.fromCharCode(65 + oi)}</span>
                        ${opt}
                    </button>
                `).join('')}
            </div>
        </div>
    `).join('');
}

function selectTestAnswer(subjectId, qId, idx, el) {
    if (!subjectResponses[subjectId]) subjectResponses[subjectId] = {};
    subjectResponses[subjectId][qId] = idx;

    // Update UI
    const card = el.closest('.question-card');
    card.querySelectorAll('.option-btn').forEach(b => b.classList.remove('selected'));
    el.classList.add('selected');
    card.classList.add('answered');

    // Update tab badge
    const answered = Object.keys(subjectResponses[subjectId]).length;
    const badge = document.getElementById(`tab-badge-${subjectId}`);
    if (badge) {
        badge.textContent = `${answered}/5`;
        if (answered === 5) badge.classList.add('complete');
    }

    // Check if ALL subject tests are completed
    checkAllTestsComplete();
}

function checkAllTestsComplete() {
    let allDone = true;
    for (const sid of selectedSubjects) {
        const answered = Object.keys(subjectResponses[sid] || {}).length;
        const total = questionData.subject_questions[sid].questions.length;
        if (answered < total) {
            allDone = false;
            break;
        }
    }
    document.getElementById('btn-submit').disabled = !allDone;
}


// ═══════════════════════════════════════════════════════
//  SUBMISSION
// ═══════════════════════════════════════════════════════

async function submitAssessment() {
    const btn = document.getElementById('btn-submit');
    btn.classList.add('btn-loading');
    btn.disabled = true;

    // Build payload
    const psychPayload = Object.entries(psychResponses).map(([qid, aidx]) => ({
        question_id: qid,
        answer_index: aidx
    }));

    const subjPayload = {};
    for (const sid of selectedSubjects) {
        subjPayload[sid] = Object.entries(subjectResponses[sid]).map(([qid, aidx]) => ({
            question_id: qid,
            answer_index: aidx
        }));
    }

    try {
        const resp = await API.post('/api/assessment', {
            psychological_responses: psychPayload,
            selected_subjects: selectedSubjects,
            subject_responses: subjPayload
        });

        // Mark onboarding complete in local user data
        const user = API.getUser();
        if (user) {
            user.onboarding_completed = true;
            API.setUser(user);
        }

        showResults(resp.results);
    } catch (err) {
        console.error('Assessment submission failed:', err);
        btn.classList.remove('btn-loading');
        btn.disabled = false;
        alert('Failed to submit assessment. Please try again.');
    }
}


// ═══════════════════════════════════════════════════════
//  RESULTS DISPLAY
// ═══════════════════════════════════════════════════════

function showResults(results) {
    // Hide all steps, show results
    document.querySelectorAll('.onboarding-step').forEach(el => el.classList.remove('active'));
    const resultsEl = document.getElementById('step-results');
    resultsEl.style.display = '';
    resultsEl.classList.add('active');

    // Update progress to 100%
    document.getElementById('progress-fill').style.width = '100%';
    document.querySelectorAll('.step-dot').forEach(d => {
        d.classList.add('active', 'completed');
    });

    const container = document.getElementById('results-container');

    // Psychological result card
    const psych = results.psychological;
    const riskColors = {
        healthy: { bg: 'rgba(16, 185, 129, 0.12)', color: '#10b981', label: '😊 Healthy', desc: 'You seem to be in a great mental space! We\'ll keep your learning pace comfortable.' },
        needs_attention: { bg: 'rgba(245, 158, 11, 0.12)', color: '#f59e0b', label: '🤔 Needs Attention', desc: 'We noticed some areas that could use support. We\'ll adjust your workload to be more manageable.' },
        at_risk: { bg: 'rgba(239, 68, 68, 0.12)', color: '#ef4444', label: '💙 Support Recommended', desc: 'We care about your well-being. Your learning pace will be lighter, and we encourage you to talk to a trusted adult.' }
    };
    const risk = riskColors[psych.risk_level] || riskColors.healthy;

    // Subject result cards
    const levelColors = {
        strong: { bg: 'rgba(16, 185, 129, 0.12)', color: '#10b981', label: 'Strong', icon: '🌟' },
        average: { bg: 'rgba(245, 158, 11, 0.12)', color: '#f59e0b', label: 'Average', icon: '📊' },
        weak: { bg: 'rgba(239, 68, 68, 0.12)', color: '#ef4444', label: 'Needs Practice', icon: '💪' }
    };

    container.innerHTML = `
        <!-- Psychological Result -->
        <div class="result-card result-psych">
            <div class="result-header">
                <h3>🧠 Well-being Assessment</h3>
                <div class="result-badge" style="background:${risk.bg};color:${risk.color}">
                    ${risk.label}
                </div>
            </div>
            <p class="result-desc">${risk.desc}</p>
            <div class="result-meter">
                <div class="meter-track">
                    <div class="meter-fill" style="width:${(psych.score / psych.max_score) * 100}%;background:${risk.color}"></div>
                </div>
                <span class="meter-label">${psych.score} / ${psych.max_score}</span>
            </div>
        </div>

        <!-- Subject Results -->
        <h3 class="results-section-title">📚 Subject Assessment Results</h3>
        <div class="result-subjects-grid">
            ${results.subjects.map(s => {
                const lc = levelColors[s.level] || levelColors.average;
                const pct = (s.correct_count / s.total) * 100;
                return `
                    <div class="result-card result-subject">
                        <div class="result-header">
                            <h4>${s.subject_name}</h4>
                            <div class="result-badge" style="background:${lc.bg};color:${lc.color}">
                                ${lc.icon} ${lc.label}
                            </div>
                        </div>
                        <div class="result-score-ring">
                            <svg viewBox="0 0 80 80" class="score-svg">
                                <circle cx="40" cy="40" r="34" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="6"/>
                                <circle cx="40" cy="40" r="34" fill="none" stroke="${lc.color}" stroke-width="6"
                                    stroke-dasharray="${2 * Math.PI * 34}" 
                                    stroke-dashoffset="${2 * Math.PI * 34 * (1 - pct / 100)}"
                                    stroke-linecap="round" transform="rotate(-90 40 40)"
                                    class="score-circle"/>
                            </svg>
                            <span class="score-text">${s.correct_count}/${s.total}</span>
                        </div>
                    </div>
                `;
            }).join('')}
        </div>
    `;
}

function goToDashboard() {
    window.location.href = '/dashboard';
}
