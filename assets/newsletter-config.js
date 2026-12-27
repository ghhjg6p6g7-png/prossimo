/* The Prossimo Brief: Schalter für die Anmeldung. Hier gehören keine Zugangsdaten hin.
   Solange enabled=false ist, ist das Formular gesperrt und es wird nichts erhoben oder gesendet.
   Erst einschalten, wenn (1) ein Anbieter gewählt, (2) Double-Opt-in dort eingerichtet und getestet,
   (3) die Datenschutzerklärung ergänzt und (4) von Dario freigegeben ist. */
window.PROSSIMO_BRIEF = {
  enabled: false,
  endpoint: "",        // öffentliche Anmelde-Adresse (POST, JSON)
  doubleOptIn: false,  // erst auf true, wenn die Bestätigungs-Mail wirklich verschickt wird
  provider: ""         // Name des Anbieters, erscheint im Datenschutzhinweis
};
