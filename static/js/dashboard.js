// static/js/dashboard.js

// Global state
let evaluationResults = null;
let autoRefreshInterval = null;

// DOM Elements
const eligibleCountEl = document.getElementById('eligibleCount');
const notEligibleCountEl = document.getElementById('notEligibleCount');
const manualCountEl = document.getElementById('manualCount');
const totalCountEl = document.getElementById('totalCount');
const statusMessageEl = document.getElementById('statusMessage');
const evaluationStatusEl = document.getElementById('evaluationStatus');

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard initialized');
    loadDashboardStatus();
    startAutoRefresh();
});

// Load dashboard status from server
function loadDashboardStatus() {
    fetch('/api/dashboard/status')
        .then(response => response.json())
        .then(data => {
            updateDashboardStats(data);
        })
        .catch(error => {
            console.error('Error loading status:', error);
        });
}

// Update dashboard statistics
function updateDashboardStats(data) {
    if (eligibleCountEl) eligibleCountEl.innerText = data.eligible || 0;
    if (notEligibleCountEl) notEligibleCountEl.innerText = data.not_eligible || 0;
    if (manualCountEl) manualCountEl.innerText = data.manual_review || 0;
    if (totalCountEl) totalCountEl.innerText = data.total || 0;
    
    if (statusMessageEl && data.message) {
        statusMessageEl.innerHTML = data.message;
    }
}

// Run evaluation
function runEvaluation() {
    showLoading();
    
    fetch('/evaluation/run', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        hideLoading();
        
        if (data.success) {
            evaluationResults = data;
            updateDashboardStats({
                eligible: data.eligible,
                not_eligible: data.not_eligible,
                manual_review: data.manual_review,
                total: data.total_bidders,
                message: `✅ Evaluation complete! ${data.eligible} eligible, ${data.not_eligible} not eligible, ${data.manual_review} need review.`
            });
            
            showStatus(`✅ Evaluation complete! View report for details.`, 'success');
            
            // Auto-open report
            if (data.report_url) {
                setTimeout(() => {
                    window.open(data.report_url, '_blank');
                }, 1000);
            }
        } else {
            showStatus(`❌ Evaluation failed: ${data.error}`, 'error');
        }
    })
    .catch(error => {
        hideLoading();
        showStatus(`❌ Error: ${error.message}`, 'error');
        console.error('Evaluation error:', error);
    });
}

// Reset system
function resetSystem() {
    if (!confirm('⚠️ Are you sure? This will delete all uploaded tender documents and bidder data. This action cannot be undone.')) {
        return;
    }
    
    showLoading();
    
    fetch('/reset', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        hideLoading();
        
        if (data.success) {
            evaluationResults = null;
            updateDashboardStats({
                eligible: 0,
                not_eligible: 0,
                manual_review: 0,
                total: 0,
                message: '🔄 System reset successfully. Upload a tender to begin.'
            });
            showStatus('✅ System reset successfully!', 'success');
            
            // Reload page after 1 second
            setTimeout(() => {
                location.reload();
            }, 1500);
        } else {
            showStatus(`❌ Reset failed: ${data.error}`, 'error');
        }
    })
    .catch(error => {
        hideLoading();
        showStatus(`❌ Error: ${error.message}`, 'error');
    });
}

// Add bidder function
function addBidder() {
    const bidderName = document.getElementById('bidderName')?.value.trim();
    const fileInput = document.getElementById('documents');
    const files = fileInput?.files;
    
    if (!bidderName) {
        showStatus('❌ Please enter bidder name', 'error');
        return;
    }
    
    if (!files || files.length === 0) {
        showStatus('❌ Please select at least one document', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('bidder_name', bidderName);
    
    for (let i = 0; i < files.length; i++) {
        formData.append('documents', files[i]);
    }
    
    showLoading();
    
    fetch('/bidder/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        hideLoading();
        
        if (data.success) {
            showStatus(`✅ ${bidderName} added with ${data.files_uploaded} documents`, 'success');
            
            // Clear form
            if (document.getElementById('bidderName')) {
                document.getElementById('bidderName').value = '';
            }
            if (fileInput) {
                fileInput.value = '';
            }
            
            // Refresh bidder list
            loadBiddersList();
        } else {
            showStatus(`❌ Failed to add bidder: ${data.error}`, 'error');
        }
    })
    .catch(error => {
        hideLoading();
        showStatus(`❌ Error: ${error.message}`, 'error');
    });
}

// Load bidders list
function loadBiddersList() {
    fetch('/api/bidders/list')
        .then(response => response.json())
        .then(data => {
            const container = document.getElementById('bidderList');
            if (container) {
                if (data.bidders && data.bidders.length > 0) {
                    container.innerHTML = data.bidders.map(bidder => `
                        <div class="bidder-item">
                            <div>
                                <div class="bidder-name">🏢 ${bidder.name}</div>
                                <div class="bidder-docs">📄 ${bidder.document_count} document(s)</div>
                            </div>
                            <span class="badge">Uploaded</span>
                        </div>
                    `).join('');
                } else {
                    container.innerHTML = '<p style="color:#666; text-align:center;">No bidders added yet. Use the form above to add bidders.</p>';
                }
            }
        })
        .catch(error => {
            console.error('Error loading bidders:', error);
        });
}

// Upload tender function
function uploadTender() {
    const fileInput = document.getElementById('tenderFile');
    const file = fileInput?.files[0];
    
    if (!file) {
        showStatus('❌ Please select a tender file', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('tender_file', file);
    
    showLoading();
    
    fetch('/tender/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        hideLoading();
        
        if (data.success) {
            showStatus(`✅ Tender uploaded! Extracted ${data.criteria_count} criteria.`, 'success');
            
            // Display criteria
            displayCriteria(data.criteria);
        } else {
            showStatus(`❌ Upload failed: ${data.error}`, 'error');
        }
    })
    .catch(error => {
        hideLoading();
        showStatus(`❌ Error: ${error.message}`, 'error');
    });
}

// Display extracted criteria
function displayCriteria(criteria) {
    const container = document.getElementById('criteriaContainer');
    if (container) {
        let html = '<h3>📋 Extracted Criteria:</h3>';
        criteria.forEach(c => {
            html += `
                <div class="criteria-item">
                    <strong>${c.id}:</strong> ${c.description || c.field}<br>
                    <small>Type: ${c.type} | Mandatory: ${c.mandatory ? 'Yes' : 'No'}</small>
                </div>
            `;
        });
        html += '<br><button class="btn" onclick="window.location.href=\'/dashboard\'">Continue to Dashboard →</button>';
        container.innerHTML = html;
        container.style.display = 'block';
    }
}

// View audit trail
function viewAuditTrail() {
    window.location.href = '/audit/view';
}

// View latest report
function viewReport() {
    if (evaluationResults && evaluationResults.report_url) {
        window.open(evaluationResults.report_url, '_blank');
    } else {
        showStatus('❌ No report available. Run evaluation first.', 'error');
    }
}

// Export results as JSON
function exportResults() {
    if (evaluationResults) {
        const dataStr = JSON.stringify(evaluationResults, null, 2);
        const dataBlob = new Blob([dataStr], {type: 'application/json'});
        const url = URL.createObjectURL(dataBlob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `evaluation_results_${new Date().toISOString()}.json`;
        a.click();
        URL.revokeObjectURL(url);
        showStatus('✅ Results exported successfully!', 'success');
    } else {
        showStatus('❌ No results to export. Run evaluation first.', 'error');
    }
}

// Show status message
function showStatus(message, type) {
    const statusBar = document.getElementById('statusBar');
    if (statusBar) {
        statusBar.textContent = message;
        statusBar.style.backgroundColor = type === 'error' ? '#dc3545' : '#28a745';
        statusBar.style.display = 'block';
        
        setTimeout(() => {
            statusBar.style.display = 'none';
        }, 3000);
    }
}

// Show loading spinner
function showLoading() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.style.display = 'block';
    }
}

// Hide loading spinner
function hideLoading() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.style.display = 'none';
    }
}

// Start auto-refresh
function startAutoRefresh() {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
    }
    autoRefreshInterval = setInterval(() => {
        loadDashboardStatus();
    }, 30000); // Refresh every 30 seconds
}

// Stop auto-refresh
function stopAutoRefresh() {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
        autoRefreshInterval = null;
    }
}

// File upload drag and drop support
function setupDragAndDrop(dropZoneId, fileInputId) {
    const dropZone = document.getElementById(dropZoneId);
    const fileInput = document.getElementById(fileInputId);
    
    if (!dropZone || !fileInput) return;
    
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#667eea';
        dropZone.style.background = '#f8f9fa';
    });
    
    dropZone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#ccc';
        dropZone.style.background = 'transparent';
    });
    
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#ccc';
        dropZone.style.background = 'transparent';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            dropZone.innerHTML = `<div>✅ ${files[0].name}</div>`;
        }
    });
}

// Initialize drag and drop on tender upload page
if (document.getElementById('uploadArea')) {
    setupDragAndDrop('uploadArea', 'fileInput');
}