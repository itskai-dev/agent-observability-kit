// Main trace list page

let allTraces = [];
let currentFilter = 'all';

// Framework metadata
const frameworkMeta = {
    langchain: { emoji: '🟦', name: 'LangChain' },
    crewai: { emoji: '🟩', name: 'CrewAI' },
    autogen: { emoji: '🟧', name: 'AutoGen' },
    multi: { emoji: '🟣', name: 'Multi-Framework' }
};

async function loadTraces() {
    try {
        const response = await fetch('/api/traces');
        allTraces = await response.json();
        
        if (allTraces.length === 0) {
            document.getElementById('trace-list').innerHTML = `
                <div class="loading">
                    No traces yet. Run an example to generate traces!
                </div>
            `;
            return;
        }
        
        // Update stats
        updateStats(allTraces);
        
        // Update insights
        updateInsights(allTraces);
        
        // Render filtered trace list
        renderTraces();
        
    } catch (error) {
        document.getElementById('trace-list').innerHTML = `
            <div class="error-message">
                Error loading traces: ${error.message}
            </div>
        `;
    }
}

function updateStats(traces) {
    const totalTraces = traces.length;
    const successfulTraces = traces.filter(t => t.status === 'success').length;
    const successRate = (successfulTraces / totalTraces * 100).toFixed(1);
    const avgDuration = (traces.reduce((sum, t) => sum + (t.total_duration_ms || 0), 0) / totalTraces).toFixed(0);
    const totalSpans = traces.reduce((sum, t) => sum + (t.span_count || 0), 0);
    
    document.getElementById('total-traces').textContent = totalTraces;
    document.getElementById('success-rate').textContent = `${successRate}%`;
    document.getElementById('avg-duration').textContent = `${avgDuration}ms`;
    document.getElementById('total-spans').textContent = totalSpans;
}

function updateInsights(traces) {
    // Framework distribution
    const frameworkCounts = {};
    traces.forEach(trace => {
        const fw = trace.framework || 'unknown';
        frameworkCounts[fw] = (frameworkCounts[fw] || 0) + 1;
    });
    
    const distributionHtml = Object.entries(frameworkCounts)
        .sort((a, b) => b[1] - a[1])
        .map(([framework, count]) => {
            const percentage = (count / traces.length * 100).toFixed(1);
            const meta = frameworkMeta[framework] || { emoji: '⚪', name: framework };
            return `
                <div class="insight-metric">
                    <div class="insight-metric-label">
                        <span>${meta.emoji}</span>
                        <span>${meta.name}</span>
                    </div>
                    <div class="insight-metric-value">${percentage}%</div>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill ${framework}" style="width: ${percentage}%"></div>
                </div>
            `;
        })
        .join('');
    
    document.getElementById('framework-distribution').innerHTML = distributionHtml;
    
    // Performance by framework
    const frameworkPerf = {};
    traces.forEach(trace => {
        const fw = trace.framework || 'unknown';
        if (!frameworkPerf[fw]) {
            frameworkPerf[fw] = { total: 0, count: 0, success: 0 };
        }
        frameworkPerf[fw].total += trace.total_duration_ms || 0;
        frameworkPerf[fw].count += 1;
        if (trace.status === 'success') frameworkPerf[fw].success += 1;
    });
    
    const perfHtml = Object.entries(frameworkPerf)
        .sort((a, b) => (b[1].total / b[1].count) - (a[1].total / a[1].count))
        .map(([framework, stats]) => {
            const avgDuration = (stats.total / stats.count).toFixed(0);
            const successRate = (stats.success / stats.count * 100).toFixed(0);
            const meta = frameworkMeta[framework] || { emoji: '⚪', name: framework };
            return `
                <div class="insight-metric">
                    <div class="insight-metric-label">
                        <span>${meta.emoji} ${meta.name}</span>
                    </div>
                    <div class="insight-metric-value">${avgDuration}ms / ${successRate}%</div>
                </div>
            `;
        })
        .join('');
    
    document.getElementById('framework-performance').innerHTML = perfHtml || '<div class="loading">No data</div>';
    
    // Active adapters (detected frameworks)
    const activeFrameworks = [...new Set(traces.map(t => t.framework).filter(f => f))];
    const adaptersHtml = activeFrameworks.length > 0 
        ? activeFrameworks.map(fw => {
            const meta = frameworkMeta[fw] || { emoji: '⚪', name: fw };
            return `
                <div class="adapter-status active">
                    <span class="adapter-status-dot active"></span>
                    <span>${meta.emoji} ${meta.name} Adapter</span>
                </div>
            `;
        }).join('')
        : '<div class="loading">No adapters detected</div>';
    
    document.getElementById('adapter-status').innerHTML = adaptersHtml;
}

function renderTraces() {
    const filteredTraces = currentFilter === 'all' 
        ? allTraces 
        : allTraces.filter(t => t.framework === currentFilter);
    
    if (filteredTraces.length === 0) {
        document.getElementById('trace-list').innerHTML = `
            <div class="loading">
                No traces found for this filter.
            </div>
        `;
        return;
    }
    
    const traceList = document.getElementById('trace-list');
    traceList.innerHTML = filteredTraces.map(trace => {
        const frameworkBadge = trace.framework 
            ? `<span class="framework-badge ${trace.framework}">${frameworkMeta[trace.framework]?.emoji || '⚪'} ${frameworkMeta[trace.framework]?.name || trace.framework}</span>`
            : '';
        
        return `
            <div class="trace-item" onclick="window.location.href='/trace/${trace.trace_id}'">
                <div class="trace-header">
                    <span class="trace-name">${trace.name || 'Unnamed trace'}</span>
                    <div style="display: flex; gap: 0.5rem; align-items: center;">
                        ${frameworkBadge}
                        <span class="trace-status ${trace.status}">${trace.status}</span>
                    </div>
                </div>
                <div class="trace-meta">
                    <span>📊 ${trace.span_count || 0} spans</span>
                    <span>⏱️ ${(trace.total_duration_ms || 0).toFixed(0)}ms</span>
                    <span>🕐 ${new Date(trace.start_time).toLocaleString()}</span>
                    ${trace.agent_id ? `<span>🤖 ${trace.agent_id}</span>` : ''}
                </div>
            </div>
        `;
    }).join('');
}

// Filter button handling
document.addEventListener('DOMContentLoaded', () => {
    const filterButtons = document.querySelectorAll('.filter-btn');
    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            // Update active state
            filterButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Update filter
            currentFilter = btn.dataset.framework;
            
            // Re-render
            renderTraces();
        });
    });
    
    // Initial load
    loadTraces();
    
    // Auto-refresh every 5 seconds
    setInterval(loadTraces, 5000);
});
