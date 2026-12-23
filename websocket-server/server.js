const WebSocket = require('ws');
const server = new WebSocket.Server({ port: 3001 });
const clients = new Set();
const stamp = () => new Date().toLocaleTimeString('id-ID');
function broadcast(data){const message=JSON.stringify(data);for(const client of clients){if(client.readyState===WebSocket.OPEN)client.send(message)}}
server.on('connection', socket=>{
  clients.add(socket);
  broadcast({type:'online',count:clients.size,time:stamp(),message:'Klien terhubung'});
  socket.on('message',data=>broadcast({type:'chat',time:stamp(),message:data.toString()}));
  socket.on('close',()=>{clients.delete(socket);broadcast({type:'online',count:clients.size,time:stamp(),message:'Klien terputus'})});
});
setInterval(()=>broadcast({type:'push',time:stamp(),message:'Pembaruan monitoring laundry otomatis'}),5000);
console.log('WebSocket berjalan pada ws://localhost:3001');
