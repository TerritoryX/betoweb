/**
 * Selector de tema Sistema / Claro / Oscuro y bloqueo del menú contextual.
 * El tema se guarda en localStorage y se aplica en <html data-theme>.
 */
(function () {
  'use strict';

  var ORDEN = ['system', 'light', 'dark'];
  var ETIQUETAS = { system: 'Sistema', light: 'Claro', dark: 'Oscuro' };
  var ICONOS = { system: 'bi-circle-half', light: 'bi-sun', dark: 'bi-moon-stars' };

  var boton = document.getElementById('boton-tema');
  var icono = document.getElementById('icono-tema');

  function leerTema() {
    try {
      var guardado = localStorage.getItem('tema');
      return ORDEN.indexOf(guardado) === -1 ? 'system' : guardado;
    } catch (e) {
      return 'system';
    }
  }

  function aplicarTema(tema) {
    if (tema === 'system') {
      document.documentElement.removeAttribute('data-theme');
    } else {
      document.documentElement.setAttribute('data-theme', tema);
    }

    try {
      if (tema === 'system') {
        localStorage.removeItem('tema');
      } else {
        localStorage.setItem('tema', tema);
      }
    } catch (e) {
      /* Sin localStorage: el tema vale solo para esta visita. */
    }

    if (boton && icono) {
      var siguiente = ORDEN[(ORDEN.indexOf(tema) + 1) % ORDEN.length];
      icono.className = 'bi ' + ICONOS[tema];
      boton.setAttribute('title', 'Tema: ' + ETIQUETAS[tema]);
      boton.setAttribute('aria-label', 'Tema: ' + ETIQUETAS[tema] + '. Cambiar a ' + ETIQUETAS[siguiente]);
    }
  }

  if (boton) {
    boton.addEventListener('click', function () {
      var actual = leerTema();
      aplicarTema(ORDEN[(ORDEN.indexOf(actual) + 1) % ORDEN.length]);
    });
  }

  aplicarTema(leerTema());

  // Año del copyright, para no dejarlo escrito a mano
  var anio = document.getElementById('copy-year');
  if (anio) {
    anio.textContent = String(new Date().getFullYear());
  }

  /**
   * Bloquea el clic derecho, salvo donde el usuario lo necesita de verdad.
   * Es disuasión, no seguridad: nada sensible depende de esto.
   */
  document.addEventListener('contextmenu', function (evento) {
    if (evento.target.closest('a, input, textarea, select, [contenteditable]')) {
      return;
    }
    evento.preventDefault();
  });
})();
