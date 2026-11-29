/* Quiz Atomik : fonctionne entièrement dans le navigateur.
   Aucune donnée n'est envoyée ni enregistrée. */
(function () {
  'use strict';
  var zone = document.getElementById('quiz');
  var source = document.getElementById('quiz-donnees');
  if (!zone || !source) return;
  var questions = JSON.parse(source.textContent);
  var LETTRES = 'ABCDEFGH';
  var BRAVO = ['Bravo !', 'Exact !', 'Bien joué !', 'Parfait !', 'Oui !'];
  var OUPS = ['Pas tout à fait…', 'Raté, mais tu vas retenir !', 'Presque…'];
  var i, score;

  function el(tag, classe, texte) {
    var e = document.createElement(tag);
    if (classe) e.className = classe;
    if (texte !== undefined) e.textContent = texte;
    return e;
  }
  function hasard(t) { return t[Math.floor(Math.random() * t.length)]; }

  function demarrer() { i = 0; score = 0; afficher(); }

  function afficher() {
    var q = questions[i];
    zone.innerHTML = '';
    var barre = el('div', 'quiz__progres');
    barre.setAttribute('role', 'progressbar');
    barre.setAttribute('aria-valuemin', '0');
    barre.setAttribute('aria-valuemax', String(questions.length));
    barre.setAttribute('aria-valuenow', String(i));
    barre.setAttribute('aria-label', 'Progression');
    var remplissage = el('span');
    remplissage.style.width = (100 * i / questions.length) + '%';
    barre.appendChild(remplissage);
    zone.appendChild(barre);
    zone.appendChild(el('p', 'quiz__compteur', 'Question ' + (i + 1) + ' sur ' + questions.length + ' · Score : ' + score));
    var titre = el('h2', 'quiz__question', q.question);
    titre.tabIndex = -1;
    zone.appendChild(titre);
    var liste = el('ul', 'quiz__choix');
    var boutons = [];
    q.choix.forEach(function (c, k) {
      var li = el('li');
      var b = el('button', 'quiz__btn');
      b.type = 'button';
      b.appendChild(el('span', 'quiz__lettre', LETTRES[k]));
      b.appendChild(el('span', '', c));
      b.addEventListener('click', function () { repondre(k, boutons); });
      boutons.push(b);
      li.appendChild(b);
      liste.appendChild(li);
    });
    zone.appendChild(liste);
    if (i > 0) titre.focus();
  }

  function repondre(k, boutons) {
    var q = questions[i];
    var juste = k === q.reponse;
    if (juste) score++;
    boutons.forEach(function (b, n) {
      b.disabled = true;
      if (n === q.reponse) { b.classList.add('bon'); b.setAttribute('aria-label', b.textContent + ' (bonne réponse)'); }
      else if (n === k) { b.classList.add('faux'); b.setAttribute('aria-label', b.textContent + ' (ta réponse)'); }
    });
    var retour = el('div', 'quiz__retour ' + (juste ? 'bon' : 'faux'));
    retour.setAttribute('role', 'status');
    retour.appendChild(el('strong', '', juste ? hasard(BRAVO) : hasard(OUPS)));
    if (!juste) retour.appendChild(el('p', '', 'La bonne réponse était : ' + q.choix[q.reponse] + '.'));
    if (q.explication) retour.appendChild(el('p', '', q.explication));
    zone.appendChild(retour);
    var dernier = i === questions.length - 1;
    var suivant = el('button', 'quiz__suivant', dernier ? 'Voir mon score' : 'Question suivante →');
    suivant.type = 'button';
    suivant.addEventListener('click', function () { i++; if (dernier) fin(); else afficher(); });
    zone.appendChild(suivant);
    suivant.focus();
  }

  function fin() {
    zone.innerHTML = '';
    var bloc = el('div', 'quiz__fin');
    bloc.setAttribute('role', 'status');
    var ratio = score / questions.length;
    bloc.appendChild(el('p', 'quiz__compteur', 'Ton score'));
    bloc.appendChild(el('p', 'quiz__score', score + ' / ' + questions.length));
    bloc.appendChild(el('p', 'quiz__message',
      ratio === 1 ? 'Sans faute, tu es un vrai scientifique !' :
      ratio >= 0.7 ? 'Très bien ! Encore un petit effort pour le sans-faute.' :
      ratio >= 0.4 ? 'Pas mal ! Relis la trace écrite et retente ta chance.' :
      'Relis tes leçons « À retenir », puis recommence : tu vas progresser !'));
    var again = el('button', 'quiz__recommencer', 'Recommencer');
    again.type = 'button';
    again.addEventListener('click', demarrer);
    bloc.appendChild(again);
    zone.appendChild(bloc);
    again.focus();
  }

  demarrer();
})();
