(function () {
  var b = document.querySelector('.menu-toggle'), m = document.getElementById('menu-principal');
  if (b && m) b.addEventListener('click', function () {
    var open = m.classList.toggle('is-open');
    b.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
})();
