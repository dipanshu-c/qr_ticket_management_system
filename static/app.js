// QR Ticket Management System - JavaScript
// Global variables
let participants = [];
let currentStream = null;
let scannerInterval = null;
let validatedParticipant = null;

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
});

function initializeApp() {
    setupTabNavigation();
    checkEmailConfiguration();
}

function setupEventListeners() {
    // Tab navigation
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.addEventListener('click', (e) => switchTab(e.target.dataset.tab));
    });

    // Email configuration
    document.getElementById('testEmailConfig').addEventListener('click', testEmailConfiguration);

    // CSV upload
    document.getElementById('uploadCSV').addEventListener('click', uploadCSV);

    // QR generation
    document.getElementById('generateQR').addEventListener('click', generateQRCodes);

    // Email system
    document.getElementById('sendBulkEmails').addEventListener('click', sendBulkEmails);

    // Scanner
    document.getElementById('startScanner').addEventListener('click', startCamera);
    document.getElementById('stopScanner').addEventListener('click', stopCamera);
    document.getElementById('validateManualQR').addEventListener('click', validateManualQR);

    // Entry controls
    document.getElementById('grantEntry').addEventListener('click', () => processEntry('grant'));
    document.getElementById('denyEntry').addEventListener('click', () => processEntry('deny'));

    // Reports
    document.getElementById('refreshReports').addEventListener('click', loadReports);
}

function setupTabNavigation() {
    const tabs = document.querySelectorAll('.nav-tab');
    const contents = document.querySelectorAll('.tab-content');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const targetTab = tab.dataset.tab;

            tabs.forEach(t => t.classList.remove('active'));
            contents.forEach(c => c.classList.remove('active'));

            tab.classList.add('active');
            document.getElementById(targetTab).classList.add('active');
        });
    });
}

function switchTab(tabName) {
    const tabs = document.querySelectorAll('.nav-tab');
    const contents = document.querySelectorAll('.tab-content');

    tabs.forEach(t => t.classList.remove('active'));
    contents.forEach(c => c.classList.remove('active'));

    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    document.getElementById(tabName).classList.add('active');

    if (tabName === 'reports') {
        loadReports();
    }
}

// Email Configuration Functions
async function checkEmailConfiguration() {
    try {
        const response = await fetch('/api/config');
        const data = await response.json();

        if (data.email_configured) {
            showStatus('emailConfigStatus', 'Email configuration is active', 'success');
        } else {
            showStatus('emailConfigStatus', 'Email configuration required', 'warning');
        }
    } catch (error) {
        console.error('Error checking email config:', error);
    }
}

async function testEmailConfiguration() {
    const email = document.getElementById('senderEmail').value;
    const password = document.getElementById('senderPassword').value;
    const name = document.getElementById('senderName').value;

    if (!email || !password) {
        showStatus('emailConfigStatus', 'Please enter email and password', 'error');
        return;
    }

    const button = document.getElementById('testEmailConfig');
    button.disabled = true;
    button.textContent = 'Testing...';

    try {
        const response = await fetch('/api/email-config', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email, password, name })
        });

        const result = await response.json();

        if (result.success) {
            showStatus('emailConfigStatus', 'Email configuration successful!', 'success');
            enableButtons();
        } else {
            showStatus('emailConfigStatus', result.message, 'error');
        }
    } catch (error) {
        showStatus('emailConfigStatus', 'Configuration test failed', 'error');
    }

    button.disabled = false;
    button.textContent = 'Test & Save Email Configuration';
}

// Add other essential functions here (CSV upload, QR generation, etc.)
// ... (additional functions would be included in the full version)

function showStatus(elementId, message, type) {
    const element = document.getElementById(elementId);
    const alertClass = type === 'success' ? 'alert--success' : 
                     type === 'warning' ? 'alert--warning' : 'alert--danger';

    element.innerHTML = `<div class="alert ${alertClass}">${message}</div>`;
    element.style.display = 'block';
}
