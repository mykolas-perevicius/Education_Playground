// Registering the shell never fetches Python. Its five assets are cached on first Run.
const standalone = document.documentElement.dataset.built !== 'yes' || location.protocol === 'file:';
async function prepareOffline() {
  if (standalone) return;
  try {
    await navigator.serviceWorker.register('./sw.js');
    await navigator.serviceWorker.ready;
    if (!navigator.serviceWorker.controller) {
      await new Promise(resolve => navigator.serviceWorker.addEventListener('controllerchange', resolve, {once:true}));
    }
    offlineStatus();
  } catch {
    document.querySelector('#offline').textContent = 'First Run downloads up to ' + (sqlMode ? 15 : 14) + ' MB. Offline storage unavailable.';
  }
}
function offlineStatus() {
  const controller = navigator.serviceWorker?.controller;
  if (!controller) return;
  const channel = new MessageChannel();
  channel.port1.onmessage = event => {
    if (event.data) document.querySelector('#offline').textContent = 'Ready offline · Practice saved on this device';
    channel.port1.close();
  };
  controller.postMessage({type:'offline-status', sql:sqlMode}, [channel.port2]);
}
const prepared = prepareOffline();
