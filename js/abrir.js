// Peacock.r: abre o jogo. Se algum arquivo não chegar (internet caiu no meio), mostra o que houve e um botão, em vez de ficar parado.
(() => {
  const falhou = () => {
    const app = document.getElementById('app'); if (!app || !app.querySelector('.carregando')) return;
    const en = document.documentElement.lang.startsWith('en') || /[?&]lang=en/.test(location.search), cx = document.createElement('section');
    cx.className = 'papel erro-carga'; cx.setAttribute('role', 'alert');
    const t = document.createElement('h1'), p = document.createElement('p'), b = document.createElement('button');
    t.textContent = en ? 'The game didn\'t finish loading' : 'O jogo não terminou de abrir';
    p.textContent = en ? 'Part of it didn\'t arrive. Your progress is saved on this device. Check your connection and try again.' : 'Uma parte não chegou. O seu progresso está guardado neste aparelho. Confira a conexão e tente de novo.';
    b.type = 'button'; b.className = 'btn tinta'; b.textContent = en ? 'Try again' : 'Tentar de novo'; b.onclick = () => location.reload();
    cx.append(t, p, b); app.replaceChildren(cx); b.focus();
  };
  import('./jogo/app.js').catch(falhou);
})();
