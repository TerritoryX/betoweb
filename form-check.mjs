// Comprueba que el formulario arma la URL de WhatsApp con lo que se escribió.
const PUERTO = 9333;
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const lista = await (await fetch(`http://127.0.0.1:${PUERTO}/json/list`)).json();
const ws = new WebSocket(lista.find((t) => t.type === 'page').webSocketDebuggerUrl);
let id = 0; const pend = new Map();
ws.addEventListener('message', (ev) => { const m = JSON.parse(ev.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); } });
await new Promise((r) => ws.addEventListener('open', r));
const enviar = (method, params = {}) => new Promise((res) => { const i = ++id; pend.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
const evaluar = async (e) => (await enviar('Runtime.evaluate', { expression: e, returnByValue: true })).result.value;
await enviar('Page.navigate', { url: 'http://localhost:8080/' });
await esperar(3500);
console.log(JSON.stringify(await evaluar(`(() => {
  const s = {};
  // Se intercepta window.open para no abrir nada de verdad
  let abierto = null;
  window.open = (url) => { abierto = url; return null; };
  document.getElementById('name').value = 'Ana Pérez';
  document.getElementById('telefono').value = '+56 9 1234 5678';
  document.getElementById('subject').value = 'Pedido para el sábado';
  document.getElementById('message').value = 'Hola, quiero 2 docenas de empanadas.';
  document.getElementById('form-contacto').dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
  s.abrioWhatsapp = !!abierto && abierto.startsWith('https://wa.me/56982556554?text=');
  s.mensaje = abierto ? decodeURIComponent(abierto.split('?text=')[1]) : null;
  // El envío no debe recargar la página
  s.sigueEnLaPagina = location.pathname === '/';
  s.campos = [...document.querySelectorAll('#form-contacto [required]')].length;
  s.camposConEtiqueta = [...document.querySelectorAll('#form-contacto input, #form-contacto textarea')].filter(c => document.querySelector('label[for="' + c.id + '"]')).length;
  return s;
})()`), null, 1));
ws.close(); process.exit(0);
