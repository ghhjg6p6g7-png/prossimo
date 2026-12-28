/* Prossimo Tech Blog Newsletter: Schalter für die Anmeldung. Hier gehören keine Zugangsdaten hin.
   Die endpoints sind öffentliche Brevo-Formularadressen, kein Geheimnis.
   Solange enabled=false ist, ist das Formular gesperrt und es wird nichts erhoben oder gesendet.
   Erst einschalten, wenn (1) bei Brevo eine Anmelde-Adresse angelegt, (2) Double-Opt-in dort eingerichtet und getestet,
   (3) die Datenschutzerklärung ergänzt und (4) von Dario freigegeben ist.
   Eine Sprache ohne Adresse bleibt auch bei enabled=true gesperrt. */
window.PROSSIMO_BRIEF = {
  enabled: true,   // Dario 28.12.2026: freigegeben (DE)
  endpoints: {
    de: "https://135b3d09.sibforms.com/serve/MUIFAPVkjJDJPNs2vb-1gm6pq2M5Zx0KhbQsqtYlx4ZtKB23xYL4w-MDLasTTQunRCpXPr_dSW1AdDlnv7qYaV2zU-zDHciI8JjCuE9J5L5zYDr8XsNEY7tGF_9DjGlBtscwDJG7DbOigNB2gWWJCXOmhxTn-QjGb_XP2rs5lznP2JzmKuL6EXFivIHjVyGgohOeBksnlJvfTcjWbw==",
    en: "",
    fr: "",
    it: ""
  },
  doubleOptIn: true    // Bestätigungs-Mail wird von Brevo verschickt
};
