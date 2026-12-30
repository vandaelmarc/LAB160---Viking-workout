// Toont enkel de gekozen taal: uit het adres (#en), anders de taal van de browser. Zonder script staan alle talen onder elkaar.
(function () {
  var L = ["nl", "en", "fr", "de"];
  function show() {
    var l = location.hash.slice(1), b = (navigator.language || "").slice(0, 2);
    if (L.indexOf(l) < 0) l = L.indexOf(b) < 0 ? "en" : b;
    document.documentElement.lang = l;
    L.forEach(function (x) { document.getElementById(x).hidden = x !== l; });
    document.querySelectorAll("nav a").forEach(function (a) { a.setAttribute("aria-current", a.lang === l); });
    scrollTo(0, 0);
  }
  addEventListener("hashchange", show);
  show();
  // in de Android-app: de terugknop gaat terug naar de app zelf
  window.LTV = { touch: true, key: function () {}, say: function () {}, wake: function () {}, hold: function () { return true; }, back: function () { location.href = "../"; return true; } };
})();
