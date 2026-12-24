
const WebSocket = require('ws');

const server = new WebSocket.Server({ port: 3001 });
const clients = new Set();

function stamp() {
    return new Date().toLocaleTimeString('id-ID');
}

// Mengirim pesan ke semua klien
function broadcast(data) {
    const message = JSON.stringify(data);

    for (const client of clients) {
        if (client.readyState === WebSocket.OPEN) {
            client.send(message);
        }
    }
}

// Mengirim jumlah pengguna online
function sendOnlineCount(message) {
    const total = clients.size;

    broadcast({
        type: 'online',
        count: total,
        online: total,
        time: stamp(),
        message: message
    });
}

// Ketika klien terhubung
server.on('connection', socket => {
    clients.add(socket);

    sendOnlineCount('Klien terhubung');

    // Menerima pesan dari klien
    socket.on('message', data => {
        broadcast({
            type: 'chat',
            time: stamp(),
            message: data.toString()
        });
    });

    // Ketika klien terputus
    socket.on('close', () => {
        clients.delete(socket);
        sendOnlineCount('Klien terputus');
    });
});

// Server mengirim pembaruan otomatis setiap 5 detik
setInterval(() => {
    broadcast({
        type: 'push',
        time: stamp(),
        message: 'Pembaruan monitoring laundry otomatis'
    });
}, 5000);

console.log('WebSocket berjalan pada ws://localhost:3001');
