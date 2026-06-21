(function(){
  // notifications.js - WebSocket client + service worker registration + simple toast
  const toastsContainerId = 'notif-toasts-container';

  function createToastsContainer(){
    if(document.getElementById(toastsContainerId)) return;
    const c = document.createElement('div');
    c.id = toastsContainerId;
    c.style.position = 'fixed';
    c.style.right = '20px';
    c.style.top = '80px';
    c.style.zIndex = 99999;
    document.body.appendChild(c);
  }

  function showToast(text){
    createToastsContainer();
    const c = document.getElementById(toastsContainerId);
    const t = document.createElement('div');
    t.className = 'notif-toast';
    t.textContent = text;
    c.appendChild(t);
    setTimeout(()=>{
      t.classList.add('hide');
      setTimeout(()=> t.remove(), 500);
    }, 6000);
  }

  function updateBadge(increment=1){
    const el = document.getElementById('notif-badge');
    if(!el) return;
    let count = parseInt(el.textContent) || 0;
    count = count + increment;
    el.textContent = count;
    if(count > 0){
      el.classList.remove('invisible');
    }
  }

  // Register service worker for offline CSS/JS caching and notification display
  if('serviceWorker' in navigator){
    // register SW at site root so scope is '/'
    navigator.serviceWorker.register('/sw.js')
      .then(()=> console.log('Service Worker registered'))
      .catch(e=> console.warn('SW register failed', e));
  }

  // Request Notification permission early
  function ensurePermission(){
    if(!('Notification' in window)) return;
    if(Notification.permission === 'default'){
      Notification.requestPermission();
    }
  }
  ensurePermission();

  // WebSocket connection
  function connect(){
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const url = protocol + '://' + window.location.host + '/ws/notifications/';
    let socket = new WebSocket(url);

    socket.onopen = function(){
      console.log('Notif socket open');
    }
    socket.onmessage = function(e){
      try{
        const data = JSON.parse(e.data);
        const text = data.message || 'Nouvelle notification';
        showToast(text);
        updateBadge(1);
        // Show native notification via service worker if available
        if(navigator.serviceWorker && Notification.permission === 'granted'){
          navigator.serviceWorker.ready.then(reg=>{
            reg.showNotification('Perle du Nord', { body: text, tag: 'notif-'+(data.id||Date.now()) });
          });
        } else if(Notification.permission === 'granted'){
          new Notification('Perle du Nord', { body: text });
        }
      }catch(err){
        console.error('Invalid notification payload', err);
      }
    }
    socket.onclose = function(){
      console.log('Notif socket closed, reconnect in 3s');
      setTimeout(connect, 3000);
    }
    socket.onerror = function(e){
      console.error('Socket error', e);
      socket.close();
    }
  }

  // Start when DOM ready
  document.addEventListener('DOMContentLoaded', function(){
    createToastsContainer();
    connect();
  });
})();
