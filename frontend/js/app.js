// frontend/js/app.js

const API_BASE_URL = 'http://localhost:5000/api';

// Utility function to handle authenticated requests
async function fetchSecure(endpoint, options = {}) {
    const token = localStorage.getItem('govfleet_token');
    
    if (!token) {
        window.location.href = '/login.html';
        return;
    }

    const headers = {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...options.headers
    };

    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, { ...options, headers });
        
        if (response.status === 401) {
            // Token expired or invalid
            localStorage.removeItem('govfleet_token');
            window.location.href = '/login.html';
            throw new Error('Unauthorized');
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Request Failed:', error);
        showToast('System Error', 'Failed to communicate with the server.', 'error');
    }
}

// ------------------------------------------------------------------
// Vehicle Management Module
// ------------------------------------------------------------------

async function loadVehicles() {
    const tableBody = document.querySelector('#vehicleTable tbody');
    tableBody.innerHTML = '<tr><td colspan="5" class="text-center">Loading fleet data...</td></tr>';
    
    const vehicles = await fetchSecure('/vehicles');
    
    if (!vehicles) return;

    tableBody.innerHTML = ''; // Clear loading state
    
    vehicles.forEach(vehicle => {
        const statusBadgeClass = vehicle.status === 'Active' ? 'bg-success' : 
                               vehicle.status === 'Maintenance' ? 'bg-warning' : 'bg-danger';
                               
        const row = `
            <tr>
                <td class="fw-bold">${vehicle.fleet_number}</td>
                <td>${vehicle.vehicle_type}</td>
                <td><span class="badge ${statusBadgeClass}">${vehicle.status}</span></td>
                <td>${vehicle.last_service_date || 'No record'}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="editVehicle(${vehicle.id})">
                        <i class="fa-solid fa-pen"></i>
                    </button>
                </td>
            </tr>
        `;
        tableBody.insertAdjacentHTML('beforeend', row);
    });
}

// Simple Toast Notification System for UX
function showToast(title, message, type = 'success') {
    // Requires a toast container in the HTML
    const toastHtml = `
        <div class="toast align-items-center text-white bg-${type === 'error' ? 'danger' : 'success'} border-0 show" role="alert" aria-live="assertive" aria-atomic="true">
          <div class="d-flex">
            <div class="toast-body">
              <strong>${title}</strong>: ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
          </div>
        </div>
    `;
    const toastContainer = document.getElementById('toastContainer');
    if(toastContainer) toastContainer.insertAdjacentHTML('beforeend', toastHtml);
}

// Initialize Dashboard
document.addEventListener('DOMContentLoaded', () => {
    // If on the vehicle page, load vehicles
    if (document.getElementById('vehicleTable')) {
        loadVehicles();
    }
});

// frontend/js/app.js (Append this to your existing file)

// ------------------------------------------------------------------
// Reporting Module
// ------------------------------------------------------------------
async function downloadReport(type) {
    const token = localStorage.getItem('govfleet_token');
    if (!token) return;

    const url = `${API_BASE_URL}/reports/maintenance/${type}`;
    
    try {
        const response = await fetch(url, {
            method: 'GET',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (!response.ok) throw new Error('Report generation failed');

        // Convert the response to a Blob (file data)
        const blob = await response.blob();
        
        // Create a temporary hidden link to trigger the download
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = `GovFleet_Report.${type}`;
        document.body.appendChild(a);
        a.click();
        
        // Cleanup
        a.remove();
        window.URL.revokeObjectURL(downloadUrl);
        showToast('Success', `${type.toUpperCase()} Report generated successfully.`, 'success');
        
    } catch (error) {
        console.error(error);
        showToast('Error', 'Failed to generate report.', 'error');
    }
}

// ------------------------------------------------------------------
// Blockchain Verification Module
// ------------------------------------------------------------------
async function loadBlockchain() {
    const container = document.getElementById('blockchainContainer');
    if (!container) return;

    const data = await fetchSecure('/blockchain/chain');
    if (!data) return;

    container.innerHTML = ''; // Clear loading state

    data.chain.forEach((block, index) => {
        // Truncate hashes for UI cleanliness
        const shortHash = block.hash.substring(0, 15) + '...';
        const shortPrevHash = block.previous_hash === '0' ? '0 (Genesis)' : block.previous_hash.substring(0, 15) + '...';
        const dateStr = new Date(block.timestamp * 1000).toLocaleString();

        const blockHtml = `
            <div class="col-md-12 mb-4">
                <div class="card stat-card border-start border-4 border-info">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <h5 class="fw-bold mb-0 text-primary">Block #${block.index}</h5>
                            <small class="text-muted"><i class="fa-regular fa-clock"></i> ${dateStr}</small>
                        </div>
                        
                        <div class="row">
                            <div class="col-md-6">
                                <p class="mb-1 text-muted small">Current Block Hash:</p>
                                <code class="bg-light p-1 rounded text-dark d-block mb-3 border">${block.hash}</code>
                                
                                <p class="mb-1 text-muted small">Previous Block Hash:</p>
                                <code class="bg-light p-1 rounded text-secondary d-block border">${block.previous_hash}</code>
                            </div>
                            <div class="col-md-6">
                                <p class="mb-1 text-muted small">Stored Maintenance Data (Immutable):</p>
                                <pre class="bg-dark text-success p-2 rounded small" style="max-height: 100px; overflow-y: auto;">${JSON.stringify(block.maintenance_data, null, 2)}</pre>
                            </div>
                        </div>
                    </div>
                </div>
                <!-- Link visual -->
                ${index !== data.chain.length - 1 ? '<div class="text-center text-info fs-4 my-2"><i class="fa-solid fa-link"></i></div>' : ''}
            </div>
        `;
        container.insertAdjacentHTML('beforeend', blockHtml);
    });
}

async function verifyChainIntegrity() {
    const alertBox = document.getElementById('integrityAlert');
    
    // UI Feedback: Checking...
    alertBox.className = 'alert alert-info';
    alertBox.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Running cryptographic hashes on all blocks...';
    
    const data = await fetchSecure('/blockchain/validate');
    if (!data) return;

    if (data.is_valid) {
        alertBox.className = 'alert alert-success fw-bold';
        alertBox.innerHTML = `<i class="fa-solid fa-check-circle"></i> System Secure: ${data.message}`;
    } else {
        alertBox.className = 'alert alert-danger fw-bold';
        alertBox.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> SECURITY BREACH: ${data.message}`;
        // Visually flag the UI container to red
        document.getElementById('blockchainContainer').style.border = '2px solid red';
    }
}

// Ensure blockchain loads if we are on the blockchain view
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('blockchainContainer')) {
        loadBlockchain();
    }
});

