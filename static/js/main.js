/* ==========================================================================
   ATS Resume Checker — Main JavaScript
   ========================================================================== */

document.addEventListener('DOMContentLoaded', function () {

    // -------------------------------------------------------------
    // 1. Drag and Drop File Upload Handler
    // -------------------------------------------------------------
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('resumeFile');
    const browseBtn = document.getElementById('browseBtn');
    const fileInfoBox = document.getElementById('fileInfoBox');
    const dropzoneContent = document.getElementById('dropzoneContent');
    const selectedFileName = document.getElementById('selectedFileName');
    const selectedFileSize = document.getElementById('selectedFileSize');
    const removeFileBtn = document.getElementById('removeFileBtn');
    const resumeForm = document.getElementById('resumeForm');
    const loadingOverlay = document.getElementById('loadingOverlay');

    if (dropZone && fileInput) {
        // Browse button trigger
        if (browseBtn) {
            browseBtn.addEventListener('click', function (e) {
                e.stopPropagation();
                fileInput.click();
            });
        }

        // Dropzone click trigger
        dropZone.addEventListener('click', function () {
            if (fileInput.files.length === 0) {
                fileInput.click();
            }
        });

        // Dragover
        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, function (e) {
                e.preventDefault();
                e.stopPropagation();
                dropZone.classList.add('dragover');
            });
        });

        // Dragleave
        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, function (e) {
                e.preventDefault();
                e.stopPropagation();
                dropZone.classList.remove('dragover');
            });
        });

        // Drop
        dropZone.addEventListener('drop', function (e) {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files && files.length > 0) {
                handleFileSelection(files[0]);
            }
        });

        // Input change
        fileInput.addEventListener('change', function () {
            if (fileInput.files && fileInput.files.length > 0) {
                handleFileSelection(fileInput.files[0]);
            }
        });

        // Remove file
        if (removeFileBtn) {
            removeFileBtn.addEventListener('click', function (e) {
                e.stopPropagation();
                fileInput.value = '';
                fileInfoBox.classList.add('d-none');
                dropzoneContent.classList.remove('d-none');
            });
        }
    }

    function handleFileSelection(file) {
        const ext = file.name.split('.').pop().toLowerCase();
        if (ext !== 'pdf' && ext !== 'docx') {
            alert('Invalid file format. Please upload a PDF or DOCX resume.');
            fileInput.value = '';
            return;
        }

        // Max 10MB
        if (file.size > 10 * 1024 * 1024) {
            alert('File size exceeds the 10MB limit. Please upload a smaller file.');
            fileInput.value = '';
            return;
        }

        // Sync with input files if dropped
        const dt = new DataTransfer();
        dt.items.add(file);
        fileInput.files = dt.files;

        // Update UI
        selectedFileName.textContent = file.name;
        selectedFileSize.textContent = formatBytes(file.size);
        dropzoneContent.classList.add('d-none');
        fileInfoBox.classList.remove('d-none');
    }

    function formatBytes(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // Form submit loading state
    if (resumeForm && loadingOverlay) {
        resumeForm.addEventListener('submit', function (e) {
            if (!fileInput || fileInput.files.length === 0) {
                e.preventDefault();
                alert('Please select a resume file before submitting.');
                return;
            }
            loadingOverlay.classList.remove('d-none');
        });
    }

    // -------------------------------------------------------------
    // 2. Score Counter Animation
    // -------------------------------------------------------------
    const scoreValEl = document.getElementById('scoreValue');
    if (scoreValEl) {
        const target = parseFloat(scoreValEl.textContent) || 0;
        let current = 0;
        const step = Math.max(1, Math.round(target / 40));
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                scoreValEl.textContent = target;
                clearInterval(timer);
            } else {
                scoreValEl.textContent = current;
            }
        }, 20);
    }

    // -------------------------------------------------------------
    // 3. Chart.js Renderers (Results Page)
    // -------------------------------------------------------------
    const scoreCanvas = document.getElementById('scoreChart');
    if (scoreCanvas && window.Chart) {
        const formatting = parseFloat(scoreCanvas.dataset.formatting) || 0;
        const keywords = parseFloat(scoreCanvas.dataset.keywords) || 0;
        const skills = parseFloat(scoreCanvas.dataset.skills) || 0;
        const sections = parseFloat(scoreCanvas.dataset.sections) || 0;
        const contact = parseFloat(scoreCanvas.dataset.contact) || 0;
        const readability = parseFloat(scoreCanvas.dataset.readability) || 0;

        new Chart(scoreCanvas, {
            type: 'bar',
            data: {
                labels: ['Formatting (20)', 'Keywords (25)', 'Skills (25)', 'Sections (15)', 'Contact (5)', 'Readability (10)'],
                datasets: [{
                    label: 'Score Awarded',
                    data: [formatting, keywords, skills, sections, contact, readability],
                    backgroundColor: [
                        '#7CFC00', // Primary Parrot Green
                        '#65CC00', // Vivid Lime Green
                        '#52B202', // Lush Parrot Green
                        '#8DFE1A', // Bright Parrot Green
                        '#3E8E00', // Forest Green
                        '#A3FF33'  // Light Parrot Tint
                    ],
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 25,
                        grid: { color: 'rgba(15, 23, 42, 0.06)' }
                    },
                    x: {
                        grid: { display: false }
                    }
                }
            }
        });
    }

    const sectionCanvas = document.getElementById('sectionChart');
    if (sectionCanvas && window.Chart) {
        const detected = parseInt(sectionCanvas.dataset.detected) || 0;
        const missing = parseInt(sectionCanvas.dataset.missing) || 0;

        new Chart(sectionCanvas, {
            type: 'doughnut',
            data: {
                labels: ['Detected Sections', 'Missing Sections'],
                datasets: [{
                    data: [detected, missing],
                    backgroundColor: ['#7CFC00', '#E2E8F0'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom' }
                },
                cutout: '70%'
            }
        });
    }

    // -------------------------------------------------------------
    // 4. Auto-dismiss Flash Alerts
    // -------------------------------------------------------------
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            if (typeof bootstrap !== 'undefined' && bootstrap.Alert) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });

    // -------------------------------------------------------------
    // 5. Dynamic Indian Standard Time (IST - Asia/Kolkata) Formatter
    // -------------------------------------------------------------
    const timestampElements = document.querySelectorAll('.ist-timestamp, [data-timestamp]');
    if (timestampElements.length > 0) {
        timestampElements.forEach(function (el) {
            const rawIso = el.getAttribute('data-timestamp');
            if (!rawIso) return;
            try {
                const dateObj = new Date(rawIso);
                if (isNaN(dateObj.getTime())) return;

                const formatType = el.getAttribute('data-format') || 'results';
                const timeStr = dateObj.toLocaleTimeString('en-US', {
                    timeZone: 'Asia/Kolkata',
                    hour: '2-digit',
                    minute: '2-digit',
                    hour12: true
                });

                if (formatType === 'results') {
                    const dateStr = dateObj.toLocaleDateString('en-US', {
                        timeZone: 'Asia/Kolkata',
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric'
                    });
                    el.textContent = `${dateStr} at ${timeStr}`;
                } else if (formatType === 'history') {
                    const dateStr = dateObj.toLocaleDateString('en-US', {
                        timeZone: 'Asia/Kolkata',
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric'
                    });
                    el.textContent = `${dateStr} - ${timeStr}`;
                } else if (formatType === 'dashboard') {
                    const dateStr = dateObj.toLocaleDateString('en-US', {
                        timeZone: 'Asia/Kolkata',
                        year: 'numeric',
                        month: 'short',
                        day: 'numeric'
                    });
                    el.textContent = `${dateStr}, ${timeStr}`;
                }
            } catch (err) {
                console.warn('IST dynamic formatting fallback used:', err);
            }
        });
    }
});

// -------------------------------------------------------------
// 5. Global Helpers (Delete Single & Clear History)
// -------------------------------------------------------------
function deleteAnalysis(id) {
    if (!confirm('Are you sure you want to permanently delete this resume analysis record?')) {
        return;
    }

    fetch(`/dashboard/analysis/${id}`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            const row = document.getElementById(`row-${id}`);
            if (row) {
                row.remove();
            } else {
                window.location.reload();
            }
        } else {
            alert(data.error || 'Failed to delete analysis record.');
        }
    })
    .catch(err => {
        console.error(err);
        alert('An error occurred while deleting the analysis.');
    });
}

function clearAllHistory() {
    if (!confirm('Are you sure you want to delete ALL your resume analysis records? This action cannot be undone.')) {
        return;
    }

    fetch('/dashboard/history/clear', {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            window.location.reload();
        } else {
            alert(data.error || 'Failed to clear analysis history.');
        }
    })
    .catch(err => {
        console.error(err);
        alert('An error occurred while clearing history.');
    });
}
