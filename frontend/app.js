
const API = 'http://localhost:8000';
const WS_URL = 'ws://localhost:3001';

const app = document.getElementById('app');

let socket = null;
let onlineCount = 0;
let monitoringMessages = [];

async function request(path, options = {}) {
    const response = await fetch(API + path, {
        headers: { 'Content-Type': 'application/json' },
        ...options
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Permintaan gagal');
    }

    return response.json();
}

// DASHBOARD
async function dashboard() {
    app.innerHTML = '<p>Memuat dashboard...</p>';

    try {
        const d = await request('/api/dashboard');

        app.innerHTML = `
            <div class="grid">
                <section class="panel">
                    <h3>Total pelanggan</h3>
                    <div class="metric">${d.customers}</div>
                </section>

                <section class="panel">
                    <h3>Total pesanan</h3>
                    <div class="metric">${d.orders}</div>
                </section>

                <section class="panel">
                    <h3>Pesanan aktif</h3>
                    <div class="metric">${d.active_orders}</div>
                </section>

                <section class="panel">
                    <h3>Pendapatan</h3>
                    <div class="metric">
                        Rp ${Number(d.revenue).toLocaleString('id-ID')}
                    </div>
                </section>
            </div>

            <section class="panel">
                <h2>Selamat datang</h2>
                <p>Gunakan menu untuk mengelola operasional laundry.</p>
            </section>
        `;
    } catch (e) {
        app.textContent = 'Backend belum berjalan: ' + e.message;
    }
}

// PELANGGAN
async function customers() {
    app.innerHTML = `
        <section class="panel">
            <h2>Tambah pelanggan</h2>
            <form id="form">
                <input name="name" placeholder="Nama pelanggan"
                    required minlength="3">
                <input name="phone" placeholder="Nomor telepon"
                    required minlength="8">
                <input name="address" placeholder="Alamat">
                <button>Simpan</button>
            </form>
            <p id="msg"></p>
        </section>

        <section class="panel">
            <h2>Daftar pelanggan</h2>
            <div id="rows">Memuat...</div>
        </section>
    `;

    document.getElementById('form').onsubmit = async e => {
        e.preventDefault();

        const f = new FormData(e.target);

        try {
            await request('/api/customers', {
                method: 'POST',
                body: JSON.stringify(Object.fromEntries(f))
            });

            document.getElementById('msg').textContent =
                'Pelanggan tersimpan';

            customers();
        } catch (err) {
            document.getElementById('msg').textContent = err.message;
        }
    };

    try {
        const rows = await request('/api/customers');

        document.getElementById('rows').innerHTML =
            '<table><tr><th>Nama</th><th>Telepon</th><th>Alamat</th></tr>' +
            rows.map(x => `
                <tr>
                    <td>${x.name}</td>
                    <td>${x.phone}</td>
                    <td>${x.address}</td>
                </tr>
            `).join('') +
            '</table>';
    } catch (e) {
        document.getElementById('rows').textContent = e.message;
    }
}

// PESANAN
async function orders() {
    try {
        const rows = await request('/api/orders');

        app.innerHTML = `
            <section class="panel">
                <h2>Daftar pesanan</h2>
                <table>
                    <tr>
                        <th>Kode</th>
                        <th>Pelanggan ID</th>
                        <th>Berat</th>
                        <th>Status</th>
                        <th>Total</th>
                    </tr>
                    ${rows.map(x => `
                        <tr>
                            <td>${x.order_code}</td>
                            <td>${x.customer_id}</td>
                            <td>${x.weight_kg} kg</td>
                            <td>${x.status}</td>
                            <td>Rp ${x.total_price}</td>
                        </tr>
                    `).join('')}
                </table>
            </section>
        `;
    } catch (e) {
        app.textContent = e.message;
    }
}

// LAYANAN
async function services() {
    try {
        const rows = await request('/api/services');

        app.innerHTML = `
            <section class="panel">
                <h2>Layanan</h2>
                <p>Tambah layanan melalui API /docs.</p>
                <ul>
                    ${rows.map(x => `
                        <li>${x.name}: Rp ${x.price_per_kg}/kg</li>
                    `).join('')}
                </ul>
            </section>
        `;
    } catch (e) {
        app.textContent = e.message;
    }
}

// WEBSOCKET
function connectWebSocket() {
    if (socket && (
        socket.readyState === WebSocket.OPEN ||
        socket.readyState === WebSocket.CONNECTING
    )) {
        return;
    }

    socket = new WebSocket(WS_URL);

    socket.onopen = () => {
        console.log('WebSocket terhubung');
    };

    socket.onmessage = event => {
        const data = JSON.parse(event.data);

        if (data.type === 'online') {
            onlineCount = data.count;
        }

        monitoringMessages.unshift(data);
        monitoringMessages = monitoringMessages.slice(0, 20);

        if (document.querySelector('#monitoring-status')) {
            renderMonitoring();
        }
    };

    socket.onclose = () => {
        console.log('WebSocket terputus');

        if (document.querySelector('#monitoring-status')) {
            document.querySelector('#monitoring-status').textContent =
                'Koneksi terputus';
        }
    };

    socket.onerror = () => {
        console.log('Terjadi kesalahan WebSocket');
    };
}

// TAMPILAN MONITORING
function renderMonitoring() {
    const status = document.getElementById('monitoring-status');
    const count = document.getElementById('online-count');
    const messages = document.getElementById('monitoring-messages');

    if (!status || !count || !messages) return;

    status.textContent =
        socket && socket.readyState === WebSocket.OPEN
            ? 'Terhubung'
            : 'Tidak terhubung';

    count.textContent = onlineCount;

    messages.innerHTML = monitoringMessages.map(item => `
        <li>
            [${item.time || '-'}]
            ${item.message || ''}
            ${item.count !== undefined
                ? '(Online: ' + item.count + ')'
                : ''}
        </li>
    `).join('');
}

function monitoring() {
    app.innerHTML = `
        <section class="panel">
            <h2>Monitoring WebSocket</h2>

            <p>Status koneksi:
                <strong id="monitoring-status">
                    Menghubungkan...
                </strong>
            </p>

            <h3>Pengguna Online</h3>
            <div class="metric" id="online-count">
                ${onlineCount}
            </div>
        </section>

        <section class="panel">
            <h2>Pesan Monitoring Real-Time</h2>
            <ul id="monitoring-messages">
                Memuat pesan...
            </ul>
        </section>
    `;

    connectWebSocket();
    renderMonitoring();
}

// NAVIGASI
const pages = {
    dashboard,
    customers,
    orders,
    services,
    monitoring
};

document.querySelectorAll('nav button').forEach(button => {
    button.addEventListener('click', () => {
        const page = pages[button.dataset.page];

        if (page) page();
    });
});

// KONEKSI DAN HALAMAN AWAL
connectWebSocket();
dashboard();
