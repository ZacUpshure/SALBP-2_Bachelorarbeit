# Bachelor thesis review

Folder: -Users-aaronengelmann-Downloads-bhtThesis-tryout

## You (2026-11-17 20:53 UTC)

kannst du meine bachelor thesis lesen und eine erste bewertung abgeben ?

## Claude (2026-11-17 20:53 UTC)

_[used tool: Bash]_

## Claude (2026-11-17 20:53 UTC)

_[used tool: Bash]_

## Claude (2026-11-17 20:53 UTC)

_[used tool: Bash]_

## Claude (2026-11-17 20:54 UTC)

# Erste Bewertung deiner Bachelorarbeit

Ich habe `main.tex`, die Einleitung, Kapitel 2, die Abstracts und die Bib-Datei gelesen. Das PDF habe ich nicht angesehen. Die Arbeit ist ein Rohentwurf mit klarer Idee: Der Rahmen ist da, aber es fehlt noch der größte Teil. Dazu kommen ein paar inhaltliche Fehler, die du schnell beheben solltest.

## Das ist gut

- **Thema und Forschungsfrage** sind sauber eingegrenzt. Du fragst, wie stark eine RPW-Startlösung Simulated Annealing bei SALBP-2 verbessert und ab welcher Instanzgröße der Effekt abnimmt. Das ist bei gleichem Zeitbudget testbar und für eine Bachelorarbeit gut machbar.
- **Das Alleinstellungsmerkmal ist benannt.** Du grenzt dich von Scholl & Becker ab, weil du mehrere Verfahren unter gleichen Bedingungen vergleichst.
- **Die Struktur folgt dem Leitfaden** und ist in der Einleitung erklärt.
- **Die Notations- und Klassifikationstabellen** sind übersichtlich und zweisprachig. Das hilft beim Lesen der Literatur.
- Das MIP-Modell hat die richtige Grundidee mit den Variablen x_jk und c.

## Inhaltliche Fehler (bitte zuerst beheben)

1. **Vorrangbedingung (2):**
   - Im Text steht „Station_h ≥ Station_j". Für einen Vorrang (h,j) muss es ≤ heißen, denn h darf nicht später als j liegen.
   - In der Formel steht auf beiden Seiten `x_{ik}`. Rechts muss `x_{jk}` stehen.
   - Außerdem fehlen die Klammern: `\sum_k k\,x_{ik}`.
2. **Letzter Absatz im MIP-Abschnitt:** „c muss mindestens so groß sein wie die Summe aller Stationszeiten" ist falsch. Richtig ist: c ≥ die größte Stationszeit, also c ≥ t(S_k) für alle k. Außerdem ist c nicht zwingend ganzzahlig, das hängt von den t_j ab. Dort verweist du auch auf „Zulässigkeitsbedingung (2)", gemeint ist (3).
3. **Erklärung von NP:**
   - Deine Beschreibung („Ressourcen nicht mehr tragbar") beschreibt Komplexität allgemein, nicht NP.
   - NP-hart heißt: Wenn P ≠ NP gilt, gibt es keinen Polynomialzeit-Algorithmus. „Exponentiell" gilt nur als Worst-Case-Vermutung.
   - Dass SALBP-F NP-vollständig ist und SALBP-2 deshalb NP-schwer, ist grundsätzlich richtig, sollte aber mit Quelle und sauber formuliert stehen.
4. **DAG-Begründung:** „es ist ein azyklischer Graph, das bedeutet dass jeder Vorgang vor dem nächsten fertig sein muss" ist falsch. Azyklisch bedeutet, dass es keine zirkulären Abhängigkeiten gibt. Deshalb existiert eine topologische Sortierung.
5. **Durchlaufzeit gegen Taktzeit:** Titel und Einleitung sprechen von „Durchlaufzeit", die Forschungsfrage und das Modell optimieren aber die Taktzeit. Das hängt über die Näherung zusammen, aber du solltest es einmal sauber definieren. Sonst fragt die Gutachterin nach.
6. **Zitat aus Scholl & Becker 2006 (Startlösung bringt bei SALBP-2 nichts):** Prüf bitte genau, ob die Aussage so im Paper steht und auf welcher Seite. Sie ist zentral für deine Motivation, und ich kann sie nicht verifizieren.
7. **Bild:** „CC BY 2.0 license public domain" ist ein Widerspruch. CC BY ist nicht gemeinfrei und verlangt Namensnennung. Außerdem steht dort noch `[quelle]` als Platzhalter.

## Formales und Lücken

- **Zitieren:** Alle Quellen stehen als Fließtext („Scholl & Becker 2006"), nicht per `\cite`. Die `bhtThesis.bib` enthält nur die Template-Beispiele (Albach, Werner, ...). Keine deiner echten Quellen ist drin.
- **Abstracts:** Der deutsche ist leer, der englische ist noch Lorem ipsum.
- **Anhang:** Das ist noch der Template-Text („Die Dateien des Pakets").
- **Kapitel 2** hat Stubs bei Simulated Annealing und RPW. Dort fehlen:
  - die Akzeptanzwahrscheinlichkeit exp(−Δ/T),
  - die Nachbarschaft,
  - der RPW-Ablauf (Sortieren, Zuweisen, Taktzeit-Bestimmung bei SALBP-2),
  - das Beispiel zur unteren Schranke, das du auskommentiert hast. Das solltest du wieder aufnehmen und mit einem Beispiel mit Zahlen belegen.
- **Kapitel 3 bis 5** fehlen komplett (Konzeption, Implementierung, Ergebnisse, Fazit). Die Einleitung kündigt sie aber schon an.
- **Fehlende Angaben zum Experiment:** Instanzen (z. B. die Benchmark-Sets von Scholl), Zeitbudget, Anzahl der Läufe, Statistik, Solver (Gurobi, CP-SAT oder HiGHS?).
- **Sprache:** Es gibt viele Tippfehler und Rechtschreibfehler: „spiziell", „Erkenntniss", „nährungsweise", „Vorränge", „nähmlich", „Anwenung", „stätig", „Abkühlplans". Groß- und Kleinschreibung ist uneinheitlich („Exakte verfahren"). Einige Sätze sind zu lang oder umgangssprachlich. Die Zitierweise („Scholl & Becker (2006), Abschn. 4.2.2") ist inkonsistent.
- **Einleitung:** Sie ist teilweise zu lang. Die Gliederungsbeschreibung stützt sich auf den Leitfaden, nicht auf deine Arbeit. Beschreib lieber direkt, was Kapitel 3 bis 5 liefern.
- **LaTeX:**
  - Die Anführungszeichen `"'...  "'` sind für `babel` mit `ngerman` ok, aber prüf das im PDF.
  - Die Bildunterschrift ist englisch.
  - `\\\\` als Absatztrenner solltest du durch eine Leerzeile ersetzen, sonst gibt es Underfull-hbox-Warnungen.

## Gesamteindruck

Die Idee und die Forschungsfrage sind solide, aber der Text ist noch Entwurfsstand. Hier würde ich die Reihenfolge so legen:

1. Die inhaltlichen Fehler in Punkt 1 bis 4 korrigieren.
2. Die Literatur in die `.bib` übernehmen und mit `\cite` einbinden.
3. Ein Experimentdesign festlegen (Instanzen, Zeitbudget, Metriken), bevor du mit dem Code anfängst.
4. Die Abstracts erst ganz am Ende schreiben.

Soll ich als Nächstes die Fehler in Kapitel 2 direkt korrigieren und eine saubere `.bib` mit `\cite`-Befehlen anlegen? Oder soll ich einen detaillierten Gliederungsvorschlag für Kapitel 3 bis 5 schreiben?
