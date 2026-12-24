const API = 'http://localhost:8000';
const WS_URL = 'ws://localhost:3001';

const app = document.getElementById('app');

let socket = null;
let onlineCount = 0;
let monitoringMessages = [];
let editingCustomerId = null;
let editingServiceId = null;
let editingOrderId = null;

function escapeHTML(value) {
    return String(value ?? '').replace(/[&<>"']/g, char => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    })[char]);
}

async function request(path, options = {}) {
    const response = await fetch(API + path, {
        headers: { 'Content-Type': 'application/json' },
        ...options
    });

    if (!response.ok) {
        let message = 'Permintaan gagal';

        try {
            const error = await response.json();
            message = error.detail || message;
        } catch (_) {}

        throw new Error(message);
    }

    if (response.status === 204) return null;

    return response.json();
}


// =====================================
// DASHBOARD
// =====================================

async function dashboard() {
    app.innerHTML = '<p>Memuat dashboard...</p>';

    try {
        const d = await request('/api/dashboard');

        app.innerHTML = `
            <div class="grid">
                <section class="panel">
                    <h3>Total Pelanggan</h3>
                    <div class="metric">${d.customers}</div>
                </section>

                <section class="panel">
                    <h3>Total Pesanan</h3>
                    <div class="metric">${d.orders}</div>
                </section>

                <section class="panel">
                    <h3>Pesanan Aktif</h3>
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
                <h2>Selamat Datang</h2>
                <p>Gunakan menu untuk mengelola operasional laundry.</p>
            </section>
        `;
    } catch (e) {
        app.textContent = 'Gagal memuat dashboard: ' + e.message;
    }
}


// =====================================
// PELANGGAN
// =====================================

async function customers() {
    editingCustomerId = null;

    app.innerHTML = `
        <section class="panel">
            <h2 id="customer-form-title">Tambah Pelanggan</h2>

            <form id="customer-form">
                <input name="name"
                    placeholder="Nama pelanggan"
                    required minlength="3">

                <input name="phone"
                    placeholder="Nomor telepon"
                    required minlength="8">

                <input name="address"
                    placeholder="Alamat">

                <button type="submit" id="customer-submit">
                    Simpan
                </button>

                <button type="button"
                    id="customer-cancel"
                    style="display:none">
                    Batal
                </button>
            </form>

            <p id="customer-message"></p>
        </section>

        <section class="panel">
            <h2>Daftar Pelanggan</h2>
            <div id="customer-rows">Memuat data...</div>
        </section>

        <section class="panel"
            id="customer-detail"
            style="display:none">
            <h2>Detail Pelanggan</h2>
            <div id="customer-detail-content"></div>
        </section>
    `;

    document.getElementById('customer-form').onsubmit =
        saveCustomer;

    document.getElementById('customer-cancel').onclick =
        resetCustomerForm;

    await loadCustomers();
}

async function loadCustomers() {
    const container = document.getElementById('customer-rows');

    if (!container) return;

    try {
        const rows = await request('/api/customers');

        if (!rows.length) {
            container.textContent = 'Belum ada data pelanggan.';
            return;
        }

        container.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Nama</th>
                        <th>Telepon</th>
                        <th>Alamat</th>
                        <th>Aksi</th>
                    </tr>
                </thead>

                <tbody>
                    ${rows.map(x => `
                        <tr>
                            <td>${escapeHTML(x.id)}</td>
                            <td>${escapeHTML(x.name)}</td>
                            <td>${escapeHTML(x.phone)}</td>
                            <td>${escapeHTML(x.address)}</td>

                            <td>
                                <button onclick="showCustomerDetail(${Number(x.id)})">
                                    Detail
                                </button>

                                <button onclick="editCustomer(${Number(x.id)})">
                                    Edit
                                </button>

                                <button onclick="deleteCustomer(${Number(x.id)})">
                                    Hapus
                                </button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (e) {
        container.textContent = 'Gagal memuat pelanggan: ' + e.message;
    }
}

async function saveCustomer(event) {
    event.preventDefault();

    const form = event.target;

    const data = {
        name: form.elements.name.value.trim(),
        phone: form.elements.phone.value.trim(),
        address: form.elements.address.value.trim()
    };

    try {
        if (editingCustomerId !== null) {
            await request(`/api/customers/${editingCustomerId}`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });

            document.getElementById('customer-message').textContent =
                'Pelanggan berhasil diperbarui.';
        } else {
            await request('/api/customers', {
                method: 'POST',
                body: JSON.stringify(data)
            });

            document.getElementById('customer-message').textContent =
                'Pelanggan berhasil ditambahkan.';
        }

        resetCustomerForm();
        await loadCustomers();

    } catch (e) {
        document.getElementById('customer-message').textContent =
            'Gagal menyimpan: ' + e.message;
    }
}


// =====================================
// PESANAN
// =====================================

async function orders() {
    editingOrderId = null;

    app.innerHTML = `
        <section class="panel">
            <h2 id="order-form-title">Tambah Pesanan</h2>

            <form id="order-form">
                <select name="customer_id" id="order-customer" required>
                    <option value="">Pilih Pelanggan</option>
                </select>

                <select name="service_id" id="order-service" required>
                    <option value="">Pilih Layanan</option>
                </select>

                <input name="weight_kg" type="number"
                    placeholder="Berat (kg)" min="0.1" step="0.1" required>

                <button type="submit" id="order-submit">Simpan</button>

                <button type="button" id="order-cancel"
                    style="display:none">Batal</button>
            </form>

            <p id="order-message"></p>
        </section>

        <section class="panel">
            <h2>Daftar Pesanan</h2>
            <div id="order-rows">Memuat data...</div>
        </section>

        <section class="panel" id="order-detail" style="display:none">
            <h2>Detail Pesanan</h2>
            <div id="order-detail-content"></div>
        </section>
    `;

    document.getElementById('order-form').onsubmit = saveOrder;
    document.getElementById('order-cancel').onclick = resetOrderForm;

    await loadOrderOptions();
    await loadOrders();
}

async function loadOrderOptions() {
    try {
        const customersData = await request('/api/customers');
        const servicesData = await request('/api/services');

        document.getElementById('order-customer').innerHTML =
            '<option value="">Pilih Pelanggan</option>' +
            customersData.map(x =>
                `<option value="${Number(x.id)}">${escapeHTML(x.name)}</option>`
            ).join('');

        document.getElementById('order-service').innerHTML =
            '<option value="">Pilih Layanan</option>' +
            servicesData.map(x =>
                `<option value="${Number(x.id)}">${escapeHTML(x.name)} - Rp ${Number(x.price_per_kg).toLocaleString('id-ID')}/kg</option>`
            ).join('');

    } catch (e) {
        document.getElementById('order-message').textContent = e.message;
    }
}

async function loadOrders() {
    const container = document.getElementById('order-rows');
    if (!container) return;

    try {
        const rows = await request('/api/orders');

        if (!rows.length) {
            container.textContent = 'Belum ada pesanan.';
            return;
        }

        container.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>Kode</th>
                        <th>Pelanggan</th>
                        <th>Layanan</th>
                        <th>Berat</th>
                        <th>Status</th>
                        <th>Total</th>
                        <th>Aksi</th>
                    </tr>
                </thead>
                <tbody>
                    ${rows.map(x => `
                        <tr>
                            <td>${escapeHTML(x.order_code)}</td>
                            <td>${escapeHTML(x.customer_name)}</td>
                            <td>${escapeHTML(x.service_name || '-')}</td>
                            <td>${escapeHTML(x.weight_kg)} kg</td>
                            <td>${escapeHTML(x.status)}</td>
                            <td>Rp ${Number(x.total_price).toLocaleString('id-ID')}</td>
                            <td>
                                <button onclick="showOrderDetail(${Number(x.id)})">Detail</button>
                                <button onclick="editOrder(${Number(x.id)})">Edit</button>
                                <button onclick="changeOrderStatus(${Number(x.id)})">Status</button>
                                <button onclick="deleteOrder(${Number(x.id)})">Hapus</button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (e) {
        container.textContent = 'Gagal memuat pesanan: ' + e.message;
    }
}

async function saveOrder(event) {
    event.preventDefault();

    const form = event.target;
    const data = {
        customer_id: Number(form.elements.customer_id.value),
        service_id: Number(form.elements.service_id.value),
        weight_kg: Number(form.elements.weight_kg.value)
    };

    try {
        let savedOrderId;

        if (editingOrderId !== null) {
            const result = await request(`/api/orders/${editingOrderId}`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });
            savedOrderId = result.id || editingOrderId;
        } else {
            const result = await request('/api/orders', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            savedOrderId = result.id;
        }

        resetOrderForm();
        await loadOrders();

        if (savedOrderId) await showOrderDetail(savedOrderId);

        document.getElementById('order-message').textContent =
            'Pesanan berhasil disimpan.';

    } catch (e) {
        document.getElementById('order-message').textContent =
            'Gagal menyimpan pesanan: ' + e.message;
    }
}

function resetOrderForm() {
    editingOrderId = null;

    const form = document.getElementById('order-form');
    if (form) form.reset();

    const title = document.getElementById('order-form-title');
    const submit = document.getElementById('order-submit');
    const cancel = document.getElementById('order-cancel');

    if (title) title.textContent = 'Tambah Pesanan';
    if (submit) submit.textContent = 'Simpan';
    if (cancel) cancel.style.display = 'none';
}


async function showOrderDetail(id) {
    const panel = document.getElementById('order-detail');
    const content = document.getElementById('order-detail-content');

    if (!panel || !content) return;

    panel.style.display = 'block';
    content.textContent = 'Memuat detail pesanan...';

    try {
        const x = await request(`/api/orders/${id}`);
        const payments = await request('/api/payments');

        const orderPayments = payments.filter(
            payment => Number(payment.order_id) === Number(id)
        );

        content.innerHTML = `
            <h3>Informasi Pesanan</h3>
            <p><strong>Kode:</strong> ${escapeHTML(x.order_code)}</p>
            <p><strong>Pelanggan:</strong> ${escapeHTML(x.customer_name)}</p>
            <p><strong>Layanan:</strong> ${escapeHTML(x.service_name || '-')}</p>
            <p><strong>Berat:</strong> ${escapeHTML(x.weight_kg)} kg</p>
            <p><strong>Status:</strong> ${escapeHTML(x.status)}</p>
            <p><strong>Total:</strong> Rp ${Number(x.total_price).toLocaleString('id-ID')}</p>

            <hr>
            <h3>Tambah Pembayaran</h3>

            <form id="payment-form">
                <input name="amount" type="number"
                    placeholder="Nominal pembayaran"
                    min="${Number(x.total_price)}"
                    step="0.01" required>

                <select name="method" required>
                    <option value="">Pilih Metode</option>
                    <option value="tunai">Tunai</option>
                    <option value="transfer">Transfer</option>
                    <option value="ewallet">E-Wallet</option>
                </select>

                <button type="submit">Simpan Pembayaran</button>
            </form>

            <p id="payment-message"></p>

            <hr>
            <h3>Daftar Pembayaran</h3>

            <div id="payment-rows">
                ${orderPayments.length ? orderPayments.map(p => `
                    <div class="panel">
                        <p>ID Pembayaran: ${escapeHTML(p.id)}</p>
                        <p>Nominal: Rp ${Number(p.amount).toLocaleString('id-ID')}</p>
                        <p>Metode: ${escapeHTML(p.method)}</p>
                        <p>Status: ${escapeHTML(p.payment_status)}</p>

                        <button onclick="editPayment(${Number(p.id)}, ${Number(id)})">
                            Edit
                        </button>

                        <button onclick="deletePayment(${Number(p.id)}, ${Number(id)})">
                            Hapus
                        </button>
                    </div>
                `).join('') : '<p>Belum ada pembayaran.</p>'}
            </div>
        `;

        document.getElementById('payment-form').onsubmit =
            event => savePayment(event, id);

    } catch (e) {
        content.textContent = 'Gagal memuat detail: ' + e.message;
    }
}

async function savePayment(event, orderId) {
    event.preventDefault();

    const form = event.target;

    const data = {
        amount: Number(form.elements.amount.value),
        method: form.elements.method.value
    };

    try {
        await request(`/api/orders/${orderId}/payments`, {
            method: 'POST',
            body: JSON.stringify(data)
        });

        await showOrderDetail(orderId);

    } catch (e) {
        const message = document.getElementById('payment-message');
        if (message) message.textContent = 'Gagal: ' + e.message;
    }
}

async function editPayment(paymentId, orderId) {
    try {
        const payment = await request(`/api/payments/${paymentId}`);

        const amount = prompt('Nominal pembayaran:', payment.amount);
        if (amount === null) return;

        const amountNumber = Number(amount);

        if (!Number.isFinite(amountNumber) || amountNumber <= 0) {
            alert('Nominal harus berupa angka lebih dari 0.');
            return;
        }

        const method = prompt(
            'Metode: tunai, transfer, atau ewallet',
            payment.method
        );

        if (method === null) return;

        const validMethods = ['tunai', 'transfer', 'ewallet'];
        const selectedMethod = method.trim().toLowerCase();

        if (!validMethods.includes(selectedMethod)) {
            alert('Metode pembayaran tidak valid.');
            return;
        }

        await request(`/api/payments/${paymentId}`, {
            method: 'PUT',
            body: JSON.stringify({
                amount: amountNumber,
                method: selectedMethod
            })
        });

        await showOrderDetail(orderId);

    } catch (e) {
        alert('Gagal mengedit pembayaran: ' + e.message);
    }
}

async function deletePayment(paymentId, orderId) {
    if (!confirm('Yakin ingin menghapus pembayaran ini?')) return;

    try {
        await request(`/api/payments/${paymentId}`, {
            method: 'DELETE'
        });

        await showOrderDetail(orderId);

    } catch (e) {
        alert('Gagal menghapus pembayaran: ' + e.message);
    }
}

// =====================================
// LAYANAN
// =====================================

async function services() {
    editingServiceId = null;

    app.innerHTML = `
        <section class="panel">
            <h2 id="service-form-title">Tambah Layanan</h2>

            <form id="service-form">
                <input name="name" placeholder="Nama layanan" required>
                <input name="price_per_kg" type="number"
                    placeholder="Harga per kg" min="1" required>

                <button type="submit" id="service-submit">Simpan</button>
                <button type="button" id="service-cancel"
                    style="display:none">Batal</button>
            </form>

            <p id="service-message"></p>
        </section>

        <section class="panel">
            <h2>Daftar Layanan</h2>
            <div id="service-rows">Memuat data...</div>
        </section>

        <section class="panel" id="service-detail" style="display:none">
            <h2>Detail Layanan</h2>
            <div id="service-detail-content"></div>
        </section>
    `;

    document.getElementById('service-form').onsubmit = saveService;
    document.getElementById('service-cancel').onclick = resetServiceForm;

    await loadServices();
}

async function loadServices() {
    const container = document.getElementById('service-rows');
    if (!container) return;

    try {
        const rows = await request('/api/services');

        if (!rows.length) {
            container.textContent = 'Belum ada layanan.';
            return;
        }

        container.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Nama Layanan</th>
                        <th>Harga per Kg</th>
                        <th>Aksi</th>
                    </tr>
                </thead>
                <tbody>
                    ${rows.map(x => `
                        <tr>
                            <td>${escapeHTML(x.id)}</td>
                            <td>${escapeHTML(x.name)}</td>
                            <td>Rp ${Number(x.price_per_kg).toLocaleString('id-ID')}</td>
                            <td>
                                <button onclick="showServiceDetail(${Number(x.id)})">Detail</button>
                                <button onclick="editService(${Number(x.id)})">Edit</button>
                                <button onclick="deleteService(${Number(x.id)})">Hapus</button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (e) {
        container.textContent = 'Gagal memuat layanan: ' + e.message;
    }
}

async function saveService(event) {
    event.preventDefault();

    const form = event.target;

    const data = {
        name: form.elements.name.value.trim(),
        price_per_kg: Number(form.elements.price_per_kg.value)
    };

    try {
        if (editingServiceId !== null) {
            await request(`/api/services/${editingServiceId}`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });
        } else {
            await request('/api/services', {
                method: 'POST',
                body: JSON.stringify(data)
            });
        }

        resetServiceForm();
        await loadServices();

        document.getElementById('service-message').textContent =
            'Layanan berhasil disimpan.';
    } catch (e) {
        document.getElementById('service-message').textContent =
            'Gagal menyimpan layanan: ' + e.message;
    }
}

async function showServiceDetail(id) {
    const panel = document.getElementById('service-detail');
    const content = document.getElementById('service-detail-content');

    panel.style.display = 'block';

    try {
        const x = await request(`/api/services/${id}`);

        content.innerHTML = `
            <p><strong>ID:</strong> ${escapeHTML(x.id)}</p>
            <p><strong>Nama:</strong> ${escapeHTML(x.name)}</p>
            <p><strong>Harga per kg:</strong> Rp ${Number(x.price_per_kg).toLocaleString('id-ID')}</p>
        `;
    } catch (e) {
        content.textContent = e.message;
    }
}

async function editService(id) {
    try {
        const x = await request(`/api/services/${id}`);

        editingServiceId = x.id;

        const form = document.getElementById('service-form');
        form.elements.name.value = x.name;
        form.elements.price_per_kg.value = x.price_per_kg;

        document.getElementById('service-form-title').textContent =
            'Edit Layanan';

        document.getElementById('service-submit').textContent =
            'Simpan Perubahan';

        document.getElementById('service-cancel').style.display =
            'inline-block';

        form.scrollIntoView({ behavior: 'smooth' });
    } catch (e) {
        alert('Gagal mengambil layanan: ' + e.message);
    }
}

async function deleteService(id) {
    if (!confirm('Yakin ingin menghapus layanan ini?')) return;

    try {
        await request(`/api/services/${id}`, { method: 'DELETE' });
        await loadServices();

        document.getElementById('service-message').textContent =
            'Layanan berhasil dihapus.';
    } catch (e) {
        document.getElementById('service-message').textContent =
            'Gagal menghapus layanan: ' + e.message;
    }
}

function resetServiceForm() {
    editingServiceId = null;

    const form = document.getElementById('service-form');
    if (form) form.reset();

    const title = document.getElementById('service-form-title');
    const submit = document.getElementById('service-submit');
    const cancel = document.getElementById('service-cancel');

    if (title) title.textContent = 'Tambah Layanan';
    if (submit) submit.textContent = 'Simpan';
    if (cancel) cancel.style.display = 'none';
}


// =====================================
// MONITORING WEBSOCKET
// =====================================

function connectWebSocket() {
    // Mencegah koneksi ganda
    if (socket && (
        socket.readyState === WebSocket.OPEN ||
        socket.readyState === WebSocket.CONNECTING
    )) {
        return;
    }

    try {
        socket = new WebSocket(WS_URL);

        // Ketika berhasil terhubung
        socket.onopen = () => {
            console.log('WebSocket terhubung.');
            renderMonitoring();
        };

        // Ketika menerima pesan dari server
        socket.onmessage = event => {
            try {
                const data = JSON.parse(event.data);

                // Memperbarui jumlah pengguna online
                if (data.count !== undefined) {
                    onlineCount = Number(data.count);
                } else if (data.online !== undefined) {
                    onlineCount = Number(data.online);
                }

                // Menyimpan riwayat pesan
                monitoringMessages.unshift(data);

                if (monitoringMessages.length > 30) {
                    monitoringMessages.pop();
                }

                renderMonitoring();

            } catch (e) {
                console.error('Pesan WebSocket tidak valid:', e);
            }
        };

        // Ketika koneksi terputus
        socket.onclose = () => {
            console.log('WebSocket terputus.');
            renderMonitoring();
        };

        // Ketika terjadi kesalahan koneksi
        socket.onerror = error => {
            console.error('WebSocket mengalami kesalahan:', error);
            renderMonitoring();
        };

    } catch (e) {
        console.error('Gagal menghubungkan WebSocket:', e);
        renderMonitoring();
    }
}


// Menampilkan data monitoring
function renderMonitoring() {
    const status = document.getElementById('monitoring-status');
    const count = document.getElementById('online-count');
    const messages = document.getElementById('monitoring-messages');

    if (status) {
        status.textContent =
            socket && socket.readyState === WebSocket.OPEN
                ? 'Terhubung'
                : socket && socket.readyState === WebSocket.CONNECTING
                    ? 'Menghubungkan...'
                    : 'Tidak terhubung';
    }

    if (count) {
        count.textContent = onlineCount;
    }

    if (!messages) return;

    if (monitoringMessages.length === 0) {
        messages.innerHTML = '<li>Menunggu data dari server...</li>';
        return;
    }

    messages.innerHTML = monitoringMessages.map(item => `
        <li>
            [${escapeHTML(item.time || '-')}]
            ${escapeHTML(item.message || JSON.stringify(item))}
            ${item.count !== undefined
                ? '(Online: ' + escapeHTML(item.count) + ')'
                : ''}
        </li>
    `).join('');
}


// Halaman monitoring
function monitoring() {
    app.innerHTML = `
        <section class="panel">
            <h2>Monitoring Real-Time</h2>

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
            <h2>Aktivitas Server</h2>
            <ul id="monitoring-messages">
                <li>Menunggu data dari server...</li>
            </ul>
        </section>
    `;

    connectWebSocket();
    renderMonitoring();
}

// =====================================
// NAVIGASI MENU
// =====================================

document.querySelectorAll('nav button[data-page]').forEach(button => {
    button.addEventListener('click', () => {
        const pages = {
            dashboard: dashboard,
            customers: customers,
            orders: orders,
            services: services,
            monitoring: monitoring
        };

        const selectedPage = pages[button.dataset.page];

        if (selectedPage) {
            selectedPage();
        }
    });
});

// Menampilkan dashboard saat aplikasi dibuka
dashboard();

// =====================================
// PELENGKAP FUNGSI PELANGGAN
// =====================================

function resetCustomerForm() {
    editingCustomerId = null;

    const form = document.getElementById('customer-form');
    if (form) form.reset();

    const title = document.getElementById('customer-form-title');
    const submit = document.getElementById('customer-submit');
    const cancel = document.getElementById('customer-cancel');

    if (title) title.textContent = 'Tambah Pelanggan';
    if (submit) submit.textContent = 'Simpan';
    if (cancel) cancel.style.display = 'none';
}

async function showCustomerDetail(id) {
    const panel = document.getElementById('customer-detail');
    const content = document.getElementById('customer-detail-content');

    if (!panel || !content) return;

    panel.style.display = 'block';
    content.textContent = 'Memuat detail pelanggan...';

    try {
        const x = await request(`/api/customers/${id}`);

        content.innerHTML = `
            <p><strong>ID:</strong> ${escapeHTML(x.id)}</p>
            <p><strong>Nama:</strong> ${escapeHTML(x.name)}</p>
            <p><strong>Telepon:</strong> ${escapeHTML(x.phone)}</p>
            <p><strong>Alamat:</strong> ${escapeHTML(x.address || '-')}</p>
        `;
    } catch (e) {
        content.textContent = 'Gagal memuat detail: ' + e.message;
    }
}

async function editCustomer(id) {
    try {
        const x = await request(`/api/customers/${id}`);

        editingCustomerId = x.id;

        const form = document.getElementById('customer-form');
        form.elements.name.value = x.name;
        form.elements.phone.value = x.phone;
        form.elements.address.value = x.address || '';

        document.getElementById('customer-form-title').textContent =
            'Edit Pelanggan';

        document.getElementById('customer-submit').textContent =
            'Simpan Perubahan';

        document.getElementById('customer-cancel').style.display =
            'inline-block';

        form.scrollIntoView({ behavior: 'smooth' });
    } catch (e) {
        alert('Gagal mengambil pelanggan: ' + e.message);
    }
}

async function deleteCustomer(id) {
    if (!confirm('Yakin ingin menghapus pelanggan ini?')) return;

    try {
        await request(`/api/customers/${id}`, { method: 'DELETE' });
        await loadCustomers();
        alert('Pelanggan berhasil dihapus.');
    } catch (e) {
        alert('Gagal menghapus pelanggan: ' + e.message);
    }
}

async function editOrder(id) {
    try {
        const x = await request(`/api/orders/${id}`);

        await loadOrderOptions();

        editingOrderId = x.id;

        const form = document.getElementById('order-form');

        form.elements.customer_id.value = x.customer_id;
        form.elements.service_id.value = x.service_id;
        form.elements.weight_kg.value = x.weight_kg;

        document.getElementById('order-form-title').textContent =
            'Edit Pesanan';

        document.getElementById('order-submit').textContent =
            'Simpan Perubahan';

        document.getElementById('order-cancel').style.display =
            'inline-block';

        form.scrollIntoView({ behavior: 'smooth' });

    } catch (e) {
        alert('Gagal mengambil pesanan: ' + e.message);
    }
}

// =====================================
// FUNGSI UBAH STATUS PESANAN
// =====================================

async function changeOrderStatus(id) {
    const statuses = [
        'diterima',
        'dicuci',
        'dikeringkan',
        'disetrika',
        'selesai',
        'diambil'
    ];

    const status = prompt(
        'Masukkan status baru:\n' + statuses.join(', ')
    );

    if (status === null) return;

    const selectedStatus = status.trim().toLowerCase();

    if (!statuses.includes(selectedStatus)) {
        alert('Status tidak valid.');
        return;
    }

    try {
        await request(`/api/orders/${id}/status`, {
            method: 'PUT',
            body: JSON.stringify({ status: selectedStatus })
        });

        await loadOrders();
        alert('Status pesanan berhasil diperbarui.');
    } catch (e) {
        alert('Gagal mengubah status: ' + e.message);
    }
}

// =====================================
// FUNGSI HAPUS PESANAN
// =====================================

async function deleteOrder(id) {
    if (!confirm('Yakin ingin menghapus pesanan ini?')) {
        return;
    }

    try {
        await request(`/api/orders/${id}`, {
            method: 'DELETE'
        });

        await loadOrders();

        alert('Pesanan berhasil dihapus.');
    } catch (e) {
        alert('Gagal menghapus pesanan: ' + e.message);
    }
}