/* Language switch for the presentation pages. Norwegian (Bokmål) is the default;
   <html> carries class="en" for English. Choice is remembered per browser in the
   site-wide 'h.lang' key and can be forced with ?lang=en / ?lang=no or the shell's
   ?l=EN / ?l=NO (useful in a mail to a publisher). */
(function () {
  var root = document.documentElement;

  function apply(lang, remember) {
    var en = lang === 'en';
    root.classList.toggle('en', en);
    root.setAttribute('lang', en ? 'en' : 'no');
    var b = document.getElementById('langBtn');
    if (b) {
      b.textContent = en ? 'NO' : 'EN';
      b.setAttribute('aria-label', en ? 'Vis på norsk' : 'Show in English');
      b.title = en ? 'Vis på norsk' : 'Show in English';
    }
    if (remember) { try { localStorage.setItem('h.lang', lang); } catch (e) {} }
  }

  var q = null;
  try {
    var _qs = new URLSearchParams(location.search);
    q = (_qs.get('lang') || _qs.get('l') || '').toLowerCase();
  } catch (e) {}
  var saved = null;
  try { saved = localStorage.getItem('h.lang'); } catch (e) {}
  apply(q === 'en' || q === 'no' ? q : (saved === 'en' ? 'en' : 'no'), false);

  var b = document.getElementById('langBtn');
  if (b) b.addEventListener('click', function () {
    apply(root.classList.contains('en') ? 'no' : 'en', true);
  });
})();
