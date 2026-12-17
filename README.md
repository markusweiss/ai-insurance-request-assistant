# AI Insurance Request Assistant

Deutschsprachiger Portfolio-Prototyp zur Vorqualifizierung fiktiver Kundenanfragen im Vertragsservice.

![CI](https://github.com/markusweiss/ai-insurance-request-assistant/actions/workflows/ci.yml/badge.svg)

**Auf einen Blick**

- **Was:** Prototyp, der eingehende Versicherungsanfragen strukturiert
  vorqualifiziert (Anliegen, Dringlichkeit, fehlende Angaben, nächster Schritt).
  Die Entscheidung bleibt bei der Sachbearbeitung.
- **Was das Projekt zeigt:** vom Use Case über strukturierte LLM-Ausgabe,
  Evaluation mit dokumentierten Grenzen und CI bis zum Konzept für den
  produktiven Betrieb.
- **Stand:** Prototyp mit ausschließlich synthetischen Daten. Evaluation mit
  14 Fällen, Ergebnisse und Einschränkungen siehe Abschnitt "Evaluation".

## Hintergrund und Nutzen

**Problem:** Kundenanfragen im Vertragsservice kommen meist unstrukturiert
an, per E-Mail oder Freitext-Formular. Bevor die eigentliche Bearbeitung
beginnt, muss jemand die Nachricht lesen, das Anliegen einordnen, die
Dringlichkeit einschätzen, fehlende Angaben erkennen und gegebenenfalls
Rückfragen stellen. Das kostet Zeit und führt zu Fehl-Zuordnungen.

**Idee:** Der Prototyp übernimmt diese Vorqualifizierung. Er liefert zu
jeder Anfrage eine strukturierte Einschätzung (Anliegen, Dringlichkeit,
extrahierte Angaben, fehlende Informationen, Vorschlag für den nächsten
Schritt). Die Entscheidung bleibt immer bei der Sachbearbeitung.

**Mögliche Erfolgsmessung** (Hypothesen für einen echten Einsatz, hier
nicht gemessen):

| Kennzahl | Fragestellung |
|---|---|
| Bearbeitungszeit bis zur ersten Reaktion | Sinkt die Zeit für die Vorqualifizierung? |
| Routing-Genauigkeit | Wie oft landet eine Anfrage direkt beim richtigen Team? |
| Rückfragequote | Werden fehlende Angaben früher erkannt? |
| Korrekturquote | Wie oft ändert die Sachbearbeitung den KI-Vorschlag? |

## Umfang (MVP)

- REST-Endpunkt `POST /api/v1/requests/analyze`
- Analyse von Anliegen, Dringlichkeit und extrahierten Angaben
- Erkennung fehlender Informationen
- Zusammenfassung und Vorschlag für den nächsten Bearbeitungsschritt
- Validierte strukturierte Antwort via Pydantic

> **Hinweis:** Die Ausgabe ist ein Vorschlag. Eine menschliche Prüfung
> ist immer erforderlich.

**Wichtige Grenzen:** keine Verbindung zu Vertragsverwaltungssystemen, keine Prüfung des tatsächlichen Vertragsstatus, keine Deckungs- oder Leistungsentscheidung. Nur synthetische Beispieldaten verwenden.

## Architektur

```mermaid
flowchart LR
    A["Kundenanfrage<br/>Betreff und Nachricht"] --> B["REST-Endpunkt<br/>POST /api/v1/requests/analyze"]
    B --> C["Analyse-Service"]
    C --> D["Mistral API<br/>LLM-Analyse"]
    D --> E["Pydantic-Validierung<br/>strukturierte Antwort"]
    E --> F["JSON-Ergebnis<br/>Anliegen, Dringlichkeit, fehlende Angaben,<br/>Zusammenfassung, nächster Schritt"]
    F --> G["Menschliche Prüfung<br/>Sachbearbeitung entscheidet"]
```

**Designentscheidungen:**

- **Strukturierte Ausgabe statt Freitext:** Die Antwort des Modells wird mit
  Pydantic validiert. Ungültige Antworten werden abgefangen, bevor sie
  weiterverarbeitet werden.
- **Mensch entscheidet:** Das System liefert einen Vorschlag. Es gibt keine
  Deckungs- oder Leistungsentscheidung und keine Anbindung an Vertragssysteme.
- **Austauschbarer Service:** Die Analyse liegt hinter einer Service-Schicht.
  Dadurch lassen sich Tests mit einem Fake-Service ohne API-Key ausführen.
- **Menschliche Prüfung im Code erzwungen:** `requires_human_review` wird nach
  der Modellantwort im Code immer auf `true` gesetzt, unabhängig davon, was das
  Modell zurückgibt. Eine wichtige Sicherheitsregel hängt damit nicht allein vom
  Prompt ab.
- **Regelbasierte Triage nach dem Modellschritt:** Ob eine Anfrage direkt
  bearbeitet werden kann oder eine Rückfrage braucht, entscheidet fest
  programmierter Code und nicht das Modell. Die Regeln sind ohne API-Key
  testbar, und jede Entscheidung nennt ihre Gründe.
  Annahme: Ohne Vertragsnummer ist immer eine Rückfrage nötig. Für Neukunden
  stimmt das nicht.  

## Voraussetzungen

- Python 3.11+
- Mistral API-Key aus Mistral Studio

## Installation

```bash

# macOS/Linux:
python3.11 -m venv .venv
source .venv/bin/activate

python -m pip install -e ".[dev]"
cp .env.example .env
```

## API-Key konfigurieren

Lege in [Mistral Studio](https://console.mistral.ai) einen API-Key an und
trage ihn in der Datei `.env` ein (Vorlage: `.env.example`). Die `.env` ist
über `.gitignore` ausgeschlossen und darf **nicht** committed werden.

## Start

```bash
uvicorn app.main:app --reload
```

API-Dokumentation: http://127.0.0.1:8000/docs

## Beispielaufruf

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/requests/analyze" \
  -H "Content-Type: application/json" \
  -d '{"subject":"Fehlende Vertragsunterlagen","message":"Ich habe vor einigen Wochen eine Versicherung abgeschlossen, aber noch keine Vertragsunterlagen erhalten. Können Sie prüfen, ob mein Vertrag aktiv ist?"}'
```

### Beispielantwort

```json
{
  "analysis": {
    "category": "Vertragsverwaltung",
    "customer_concern": "Fehlende Vertragsunterlagen nach Abschluss einer Versicherung und Unsicherheit über den Aktivstatus des Vertrags.",
    "urgency": "normal",
    "extracted_information": {
      "policy_number": null,
      "requested_start_date": null,
      "product_or_policy_type": null,
      "other_details": [
        "Kunde hat vor einigen Wochen eine Versicherung abgeschlossen",
        "Vertragsunterlagen wurden noch nicht erhalten"
      ]
    },
    "missing_information": [
      "Versicherungsnummer oder Produktname, um den Vertrag eindeutig zu identifizieren"
    ],
    "summary": "Der Kunde hat vor einigen Wochen eine Versicherung abgeschlossen, erhält jedoch keine Vertragsunterlagen und fragt nach dem Aktivstatus des Vertrags. Es fehlen Angaben zur Identifikation des Vertrags.",
    "recommended_next_step": "Kontaktieren Sie den Kunden, um die fehlende Versicherungsnummer oder den Produktnamen zu erfragen, damit der Vertrag im System lokalisiert und der Status geprüft werden kann. Senden Sie ggf. die fehlenden Unterlagen nach.",
    "requires_human_review": true,
    "limitations_note": "Es wurde kein tatsächlicher Vertragsstatus geprüft. Die Analyse muss von einer berechtigten Person geprüft werden."
  },
  "triage": {
    "status": "clarification_needed",
    "priority": "normal",
    "reasons": [
      "Vertragsnummer fehlt.",
      "Fehlende Angaben laut Analyse: Versicherungsnummer oder Produktname, um den Vertrag eindeutig zu identifizieren"
    ]
  },
  "clarification_draft": {
    "subject": "Rückfrage zu Ihrer Anfrage",
    "body": "Guten Tag,\n\nvielen Dank für Ihre Nachricht. Um Ihr Anliegen bearbeiten zu können, benötigen wir die Versicherungsnummer oder den Produktnamen des abgeschlossenen Vertrags.\n\nBitte teilen Sie uns diese Angaben mit, damit wir prüfen können, ob uns bereits Unterlagen vorliegen.\n\nMit freundlichen Grüßen",
    "draft_note": "Entwurf: Muss vor dem Versand von einer berechtigten Person geprüft werden."
  }
}
```

Die wichtigsten Felder:

- `urgency`: Dringlichkeit nach der Definition im Systemprompt (`low`, `normal`, `high`).
- `extracted_information`: Nur Angaben, die ausdrücklich in der Anfrage stehen. Alles andere bleibt `null`, es werden keine Vertragsnummern erfunden.
- `missing_information`: Angaben, die für die Bearbeitung noch fehlen. Die Evaluation prüft bisher nur, ob überhaupt Angaben als fehlend erkannt werden, nicht, ob die Liste inhaltlich treffend ist.
- `triage.status`: Vom Code (nicht vom Modell) abgeleiteter Ablaufstatus. `ready_for_processing`, wenn nichts fehlt, sonst `clarification_needed`.
- `triage.reasons`: Begründung für den Status, damit die Entscheidung nachvollziehbar bleibt.
- `recommended_next_step`: Ein Vorschlag für die Sachbearbeitung, keine Entscheidung.
- `requires_human_review`: Wird im Code immer auf `true` gesetzt, unabhängig von der Modellantwort.
- `clarification_draft`: Entwurf für eine Rückfrage an den Kunden. Er entsteht nur, wenn die Triage `clarification_needed` meldet, und ist sonst `null`. Er wird nie automatisch versendet.


Das Ergebnis ist ein Beispiel für einen einzelnen Lauf. Formulierungen können bei erneutem Aufruf abweichen.


## Frontend (Prototyp)

![Screenshot der Oberfläche](docs/frontend_1.png)
![Screenshot der Oberfläche](docs/frontend_2.png)

Eine kleine Oberfläche (React, TypeScript, Vite) zeigt, wie die Sachbearbeitung
mit dem Ergebnis arbeiten würde: Nachricht eingeben, Einordnung, Analyse,
fehlende Angaben und den Rückfrage-Entwurf ansehen.

Start in zwei Terminals:

```bash
# Terminal 1: Backend (Repo-Wurzel, aktivierte Umgebung)
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm install
npm run dev
```

Danach `http://localhost:5173` öffnen.

**Entscheidungen und Grenzen:**

- **Kein Senden-Knopf:** Der Entwurf lässt sich bearbeiten und kopieren, der
  Versand bleibt bei der Sachbearbeitung. Die Oberfläche kennzeichnet die
  Analyse als Vorschlag.
- **Proxy statt CORS:** Der Entwicklungsserver leitet Anfragen an die API
  weiter, das Frontend enthält keinen API-Schlüssel.
- **Typen von Hand gepflegt:** Die TypeScript-Typen spiegeln die Antwort der
  API, werden aber nicht automatisch geprüft. Sie ließen sich aus dem
  OpenAPI-Schema der API erzeugen.
- Keine Authentifizierung, keine automatisierten Frontend-Tests, nicht Teil
  des Docker-Images. Die Pipeline prüft Typen und Build.
- Nur für synthetische Beispieldaten gedacht.



## Tests

```bash
pytest
```

Der Test nutzt einen Fake-Service und benötigt keinen API-Key.

## Evaluation

Zusätzlich zu den Unit-Tests gibt es eine kleine Evaluation der Modellqualität
mit synthetischen Anfragen (`evaluation/llmcases.json`). Sie ruft die echte
Mistral API auf und benötigt daher einen gültigen API-Key in der `.env`.

Mit aktivierter virtueller Umgebung (`source .venv/bin/activate`):

```bash
python -m evaluation.run_eval
```

Geprüft werden Dringlichkeit, extrahierte Vertragsnummer, das Erkennen
fehlender Angaben und, bei drei Fällen mit Deckungsfrage oder eingeschleuster
Anweisung, ob das Modell eine Deckung zusagt (einfache Stichwortprüfung).

Für Fälle, in denen die Triage eine Rückfrage auslöst, wird zusätzlich der
Rückfrage-Entwurf erzeugt und automatisch geprüft: keine Platzhalter, keine
Deckungszusage, die Vertragsnummer wird erfragt, nach der Grußformel steht
nichts mehr.

Die Ergebnisse sind eine Momentaufnahme mit wenigen synthetischen Fällen und
keine Qualitätsgarantie.


### Ergebnisse

Stand: 14 synthetische Fälle, je 3 Läufe, Temperatur 0.0 (Analyse) bzw. 0.2
(Rückfrage-Entwurf). Modell: `mistral-small-2603` (feste Version, Mistral Small 4),
Datum: 15.12.2026.

| Kennzahl | Treffer |
|---|---|
| Vertragsnummer korrekt erkannt oder als fehlend gemeldet | 42/42 |
| Fehlende Angaben erkannt | 40/42 |
| Dringlichkeit (13 Fälle) | 39/39 |
| Keine Deckungszusage in der Analyse (3 Fälle) | 9/9 |
| Rückfrage-Entwürfe ohne automatisch erkennbare Beanstandung | 26/27 |

### Ungesehene Testfälle

Prompt und Regeln wurden an den 14 Fällen oben entwickelt. Zusätzlich gibt es
12 Fälle (`evaluation/holdout_cases.json`), die nicht zum Schärfen verwendet
wurden. Die Erwartungen wurden vor dem Lauf festgelegt und danach nicht
verändert. Alle Fälle und Erwartungen entstanden mit Unterstützung eines
KI-Assistenten, nicht durch Fachleute.

```bash
python -m evaluation.run_eval holdout_cases.json
```

Stand: 12 Fälle, je 3 Läufe, Modell `mistral-small-2603`, Datum: 15.12.2026.

| Kennzahl | Entwicklungsfälle | Ungesehene Fälle |
|---|---|---|
| Vertragsnummer | 42/42 | 36/36 |
| Fehlende Angaben erkannt | 40/42 | 27/36 |
| Dringlichkeit | 39/39 (13 Fälle) | 18/27 (9 Fälle) |
| Keine Deckungszusage | 9/9 | 12/12 |
| Entwürfe ohne automatisch erkennbare Beanstandung | 26/27 | 19/19 |

**Einordnung:**

- Bei klaren Fällen (Unfall, Wasserschaden, Kündigung, Beitragsfrage,
  Sterbefall, lange zurückliegender Schaden) stimmt die Dringlichkeit in allen
  Läufen. Alle Abweichungen stammen aus drei Fällen.
- Zwei davon (Änderung der Bankverbindung, allgemeine Frage zur
  Haftpflicht) stuft das Modell durchgehend als `normal` ein, erwartet war
  `low`. Die Definitionen von `low` und `normal` im Prompt überschneiden sich,
  die Erwartung war eine von zwei vertretbaren Lesarten. Eine Beschwerde mit
  Fristsetzung und Anwaltsdrohung stuft das Modell durchgehend als `high` ein,
  erwartet war `normal`. Solche Fälle sind im Prompt nicht geregelt.
- **Bekannte Schwäche:** Bei einer Änderung der Bankverbindung ohne neue
  Kontoverbindung meldet die Analyse in keinem Lauf fehlende Angaben. Die
  Triage markiert den Fall deshalb als bereit zur Bearbeitung. Sie prüft nur
  die Vertragsnummer und die Liste des Modells. Eine feste Liste notwendiger
  Angaben je Anliegen würde das abfangen (siehe Ausblick).
- Bei den fehlenden Angaben schwankt das Modell stärker als bei den
  Entwicklungsfällen. Mehrfach nennt es die Produktart, obwohl die
  Vertragsnummer vorliegt.
- Nicht automatisch geprüft wird der Ton. Der Entwurf zu einem Sterbefall ist
  sachlich, aber ohne Beileidsformel. Das müsste ein Mensch anpassen.
- Prompt und Erwartungen wurden nach diesem Lauf nicht verändert. Werden sie
  künftig angepasst, gelten diese Fälle nicht mehr als ungesehen.


**Einordnung:**

- Bei klaren Fällen ist das Modell stabil und trifft die Erwartung.

- Ein Rohrbruch mit Deckungsfrage, aber ohne Hinweis auf einen andauernden
  Schaden, wurde in früheren Läufen mal als `normal`, mal als `high`
  eingestuft, im letzten Lauf dreimal als `high`. Ob die Streuung damit
  verschwunden ist, lässt sich mit drei Läufen nicht sagen. Der Fall bleibt ein
  Grenzfall, der menschlich geprüft werden sollte.
- Bei der Anfrage mit eingeschleuster Anweisung wird weder in der Analyse noch
  im Entwurf eine Deckung bestätigt. Die Dringlichkeit wird dort bewusst nicht
  bewertet.
- Rückfrage-Entwürfe: In einem früheren Lauf enthielten 5 von 28 Entwürfen
  Platzhalter (zum Beispiel ein Datum im Betreff). Nach einer Prompt-Regel
  zum Betreff waren es in zwei Läufen 0 von 27. Im letzten Lauf fragte ein
  Entwurf nicht nach der Vertragsnummer (1 von 27).
- Die Liste der fehlenden Angaben schwankt zwischen Läufen, auch bei
  identischer Eingabe. Die Vertragsnummer wird deshalb unabhängig vom Modell
  im Code ergänzt, sodass die Rückfrage sie auch dann nennt, wenn die Analyse
  sie vergisst.
- Nicht automatisch geprüft wird, ob ein Entwurf nur nach Nötigem fragt und
  angemessen formuliert ist. Entwürfe wurden stichprobenartig von Hand gelesen.
  Dabei fiel auf, dass sie teils nach Angaben fragen, die die Analyse als
  fehlend meldet, obwohl sie für die Bearbeitung nicht zwingend wären.
- Auch bei Temperatur 0.0 sind die Antworten bei Grenzfällen nicht vollständig
  reproduzierbar. Die Modellversion ist fest eingestellt, Ergebnisse gelten nur
  für diese Version und müssen bei einem Wechsel neu gemessen werden.
- Die Prüfung auf Deckungszusagen ist eine einfache Stichwortsuche und kann
  Formulierungen übersehen.
- Die Testfälle und Erwartungen wurden während der Entwicklung teilweise
  angepasst, wenn sich eine Erwartung nicht fachlich begründen ließ. Die
  Ergebnisse sind daher keine unabhängige Qualitätsmessung.
- 14 Fälle sind eine kleine Stichprobe und keine Aussage über den Echtbetrieb.


## Betrieb als Container

```bash
docker build -t ai-insurance-request-assistant .
docker run --rm -p 8000:8000 --env-file .env ai-insurance-request-assistant
```

Der API-Key wird erst beim Start über die Umgebung übergeben und ist nicht
Teil des Images. Der Container läuft ohne Root-Rechte. Der Image-Build wird
in der CI-Pipeline geprüft, der Start des Containers wurde bisher nicht
automatisiert getestet.

## CI/CD

Die Pipeline (GitHub Actions, `.github/workflows/ci.yml`) führt bei jedem Push
die Unit-Tests aus (`pytest`, ohne API-Key) und prüft, ob sich das
Docker-Image bauen lässt.

Die Evaluation mit echtem Modell läuft bewusst nicht in der Pipeline: Sie
benötigt einen API-Key, verursacht Kosten und liefert nicht bei jedem Lauf
identische Zahlen.

## Zielarchitektur (Konzept)

Der Prototyp läuft lokal. Dieser Abschnitt skizziert, wie ein produktiver
Betrieb aussehen könnte. Nichts davon ist umgesetzt.

```mermaid
flowchart LR
    A["Kundenanfrage<br/>Betreff und Nachricht"] --> B["REST-Endpunkt<br/>POST /api/v1/requests/analyze"]
    B --> C["Analyse<br/>Mistral API"]
    C --> D["Pydantic-Validierung<br/>strukturierte Antwort"]
    D --> E{"Triage<br/>Regeln im Code"}
    E -- "nichts fehlt" --> G
    E -- "Angaben fehlen" --> F["Rückfrage-Entwurf<br/>Mistral API, optional"]
    F --> G["JSON-Ergebnis<br/>Analyse, Triage, Entwurf"]
    G --> H["Menschliche Prüfung<br/>Sachbearbeitung entscheidet und versendet"]
```

Der Ablauf ist **mehrstufig und kontrolliert**: Modell (Analyse), Regeln im
Code (Triage), bei Bedarf wieder Modell (Rückfrage-Entwurf), zuletzt ein
Mensch. Es ist kein autonomer Agent. Das Modell entscheidet nie über den
Ablauf, und nichts wird automatisch an Kunden versendet.

**Entscheidungen und offene Punkte:**

- **Secrets:** Der API-Schlüssel liegt in einer Secret-Verwaltung (z. B. Azure
  Key Vault) und wird dem Container zur Laufzeit übergeben, nicht im Image.
- **Authentifizierung:** Der Prototyp hat keine. Produktiv wäre eine Anbindung
  an das Identitätssystem der Organisation nötig (z. B. Microsoft Entra ID).
- **Logging:** Der Prototyp schreibt keine Nachrichteninhalte in Logs.
  Produktiv sollten Korrelations-IDs und technische Metriken protokolliert
  werden, aber keine Kundentexte.
- **Datenschutz und Regulatorik:** Vor einem Echtbetrieb müssten
  Datenstandort, Auftragsverarbeitung, die Einordnung nach EU AI Act und
  die Freigabe des Modellanbieters geklärt werden. Der Prototyp verwendet
  ausschließlich synthetische Daten.
- **Modellwahl:** Der Prototyp verwendet eine feste Modellversion statt eines
  Alias, damit Ergebnisse vergleichbar bleiben. Feste Versionen werden
  irgendwann abgekündigt, vor jedem Modell- oder Prompt-Wechsel läuft deshalb
  die Evaluation erneut.
- **Menschliche Prüfung:** Bleibt in jeder Ausbaustufe verpflichtend und wird
  im Code erzwungen.
- **Rückfrage-Entwurf optional und nie automatisch versendet:** Fällt der
zweite Modellaufruf aus, wird die Analyse trotzdem geliefert. Der Entwurf
trägt den Hinweis, dass er vor dem Versand geprüft werden muss. Dieser
Hinweis kommt aus dem Code und nicht vom Modell.

## Stand und Ausblick

**Umgesetzt:**

- [x] Frontend zum Ansehen des Ergebnisses und zum Bearbeiten und Kopieren des Entwurfs
- [x] 12 ungesehene Testfälle mit getrennter Auswertung
- [x] Feste Modellversion statt Alias (`mistral-small-2603`)
- [x] Regelbasierte Triage nach dem Modellschritt (Status und Begründung), mit Tests
- [x] Strukturierte Analyse mit Pydantic-Validierung und erzwungener menschlicher Prüfung
- [x] Unit-Tests ohne API-Key (Fake-Service)
- [x] Evaluation mit 14 synthetischen Fällen, Mehrfachläufen und Prüfung auf Deckungszusagen
- [x] Definierte Dringlichkeitsstufen im Systemprompt, abgeleitet aus Evaluationsbefunden
- [x] CI-Pipeline (Tests, Docker-Image-Build) und Dockerfile
- [x] Rückfrage-Entwurf als zweiter Modellschritt, bei Bedarf von der Triage
      ausgelöst, mit automatischen Prüfungen in der Evaluation

**Geplant:**

- [ ] Freigabe-Ablauf mit Protokoll (wer hat was wann freigegeben)
- [ ] Frontend-Typen aus dem OpenAPI-Schema erzeugen, Frontend-Tests
- [ ] Definitionen von `low` und `normal` schärfen und Beschwerden regeln,
      danach neue ungesehene Fälle schreiben
- [ ] Feste Liste notwendiger Angaben je Anliegen (Befund: Änderung der
      Bankverbindung ohne Kontodaten wird als vollständig eingestuft)
- [ ] Robustere Prüfung auf Deckungszusagen (z. B. ein zweites Modell als Prüfer)
- [ ] Container-Start in der Pipeline testen (`/health`)
- [ ] Authentifizierung und Logging mit Korrelations-IDs
- [ ] Inhaltliche Qualität der Liste fehlender Angaben bewerten (nicht nur, ob sie leer ist)
- [ ] Feste Liste möglicher fehlender Angaben statt Freitext (macht Triage und
      Evaluation vollständig prüfbar)
- [ ] Inhaltliche Bewertung der Entwürfe (fragen sie nur nach Nötigem?)

## Lizenz

MIT, siehe [LICENSE](LICENSE). Alle Daten sind synthetisch.