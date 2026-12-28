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
    en: "https://135b3d09.sibforms.com/serve/MUIFAGi5XCwquH_sQvLvIz5Hclfk4dk4TOXXuyvhRxolLbJKni0Rb_RoBDzQ1gnz6Oig0-qQ9-3bEg8xzCHTYLsOHF54iLOxORTshDtiDHfFQfqqUnVwiJC6t-C6PbsbbY5Csh_NqGApvnm2RuenfGo_A-HWb7A_d_XbEnCqkhkmSGwlgNQldPLF57gHbSK5rr0Pt8W3Yk2ts_Rvhg==",
    fr: "https://135b3d09.sibforms.com/serve/MUIFAERoxlj1h8iT4pOAeuxbkOATKt4_-6BnrNqwKDya4UY8QISFyWAwvW5H6jv3zqHKg5C7r00qNUrT4eSAeUT3tspRfnZfP4a6Ical0iJq4j-5s2WnHcRB8RQJyKlStGeR_WU1hJeXCdIojTqDPDzUBYggX-WSiQTd5KxSZGhYSSgp8piU-7cWHha3XRMqZJ5yxEPQWyXLAGxpPQ==",
    it: "https://135b3d09.sibforms.com/serve/MUIFAKxM2gzYopsqBCn9MVUC9uM5VYOdUQotxz023NBMngAfn6xVumrVJTLGsxQolRFdG5vuIy696cbmujVGT2cMYgD7JmyWD-STIK-PVYiIbtPW6e2Y8dmJ5tBowzTegZ4k50L0_SF-7GsTpOyMMpz23FvgttnfzKiFtk1jXVr_Q1D4EFQ7FEytOKF6hwatYiyLufxcUKnk2tScdQ=="
  },
  doubleOptIn: true    // Bestätigungs-Mail wird von Brevo verschickt
};
