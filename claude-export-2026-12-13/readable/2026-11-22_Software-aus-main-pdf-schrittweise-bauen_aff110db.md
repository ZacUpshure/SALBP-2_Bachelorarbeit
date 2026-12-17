# Software aus main.pdf schrittweise bauen

Folder: -Users-aaronengelmann-Desktop-bachelorarbeit-code

## You (2026-11-22 15:35 UTC)

ich möchte die software bauen die in der main.pdf beschrieben steht, kannst du mir helfen ohne mir den code vorzusagen schritt für schritt die software zu bauen. warscheinlich am besten suchst du dir eine componente aus die für den anfang wichtig ist wie zb der parser sollte warscheinlich am anfang sitzen, und dann fragst du mich wie ich dass umsetzen würde, ich gebe dir eine antwort und du sagst mir schritt für schritt was an meiner  antwort falsch ist ohme direkt die antwort offen zu legen sondern mich darauf eine weiter frage zu stellen so dass du mich schrittweise in die richtige richtung leitest?

## Claude (2026-11-22 15:35 UTC)

Ich schaue mir zuerst die main.pdf an, damit ich weiß, was du bauen willst.

## Claude (2026-11-22 15:35 UTC)

_[used tool: Bash]_

## Claude (2026-11-22 15:35 UTC)

_[used tool: Read]_

## Claude (2026-11-22 15:35 UTC)

_[used tool: Bash]_

## Claude (2026-11-22 15:35 UTC)

_[used tool: Bash]_

## Claude (2026-11-22 15:35 UTC)

Ich brauche noch Text aus der PDF.

## Claude (2026-11-22 15:35 UTC)

_[used tool: Bash]_

## Claude (2026-11-22 15:35 UTC)

_[used tool: Bash]_

## Claude (2026-11-22 15:36 UTC)

Ich habe die main.pdf gelesen. Die Software ist eine Experiment-Pipeline für SALBP-2 (Otto-Benchmark, n=50). Sie hat diese Bausteine:

- Parser und Instanz
- Löser: RPW, SA und MIP
- Runner und Konfiguration (Budget, Seed)
- Evaluation
- Export und Log
- Pipeline

Ich sehe auch, dass du in `demo.py` schon eine erste `Instance`-Klasse hast.

Wir fangen mit dem **Parser** an, weil alles andere auf der Instanz aufbaut. So läuft es ab: Du antwortest, ich sage dir, was nicht trägt, und stelle dir dazu eine Frage. Die Lösung sage ich dir nicht direkt.

**Öffne eine Datei aus `data/` (z. B. `instance_n=50_1.alb`) und lies sie ganz durch.**

**Frage 1:** Wie würdest du vorgehen, um aus dieser Textdatei ein Python-Objekt zu machen? Beschreib mir:

1. Wie ist die Datei aufgebaut, und woran erkennst du, wo welche Information anfängt und aufhört?
2. Wie würdest du sie einlesen, in Worten oder Pseudocode? Code brauchst du noch nicht.
3. Was soll am Ende im Objekt stehen, und was aus der Datei brauchst du dafür gar nicht?

Schreib einfach, wie du es machen würdest, auch wenn du unsicher bist.

## You (2026-11-22 20:23 UTC)

wir haben die anzahl der aufgaben n, wir haben t_j, also wie viele sekunden eine aufgabe benötigt und wir haben die Vorränge welche aufgaben zwingend vor anderen aufgaben passieren müssen. man kann auch sehen das in den vorrängen die, mehrere vorränge für eine aufgabe beschreiben werden, was anders ist als bei der tasktime wo jede aufgabe genau eine tasktime hat. was das einlesen angeht, ich würde die datein in einer schleife einlesen und dann objekte aus den instanzen erstellen wobei das objekt aus aus der variable m, c(cycletime, ist bei salbp-2 erst noch ermittelt wird, daher ist es noch leer), und dann noch die zwei listen für task times und precedence relations wobei ich mir noch nicht ganz sicher bin welche datenstruktur für die beiden listen geeigent sind. die liste für precedence relations ist eine adjacency list, um einen graphen zu speichern und abzubilden in python könnte man ein dictionary mit dem key als knoten und verschachtelten listen als edges verwenden. order strenght kann verworfen werden und cycletime sollte als variable im objekt vorhanden sein aber nicht den wert annehmen der in der instanz datei gegeben ist weil das erst noch ermittelt wird.

## Claude (2026-11-22 20:24 UTC)

Das meiste davon passt. Die Bausteine sind richtig: `n`, `t_j` und Vorränge werden gebraucht, die Order Strength fällt weg. Du hast auch gemerkt, dass ein Wert pro Task etwas anderes ist als mehrere Vorgänger pro Task. Ein paar Punkte tragen aber noch nicht.

**1. Das `m`**
Du schreibst, das Objekt enthält `m`. Schau noch mal in die Datei: Steht `m` dort irgendwo? Wenn nicht, woher kommt der Wert dann, und gehört er überhaupt in den *Parser*? Das gleiche gilt für `c`, wenn du den Gedanken weiterführst: Ist `c` eine Eigenschaft der *Instanz* oder eher etwas, das ein *Löser* produziert?

**2. Wie die Schleife weiß, wo sie ist**
Du sagst "in einer Schleife einlesen", sagst aber nicht, woran die Schleife erkennt, in welchem Abschnitt sie gerade ist. Die Zeile `1 73` und die Zeile `1,2` bedeuten etwas völlig anderes. Was in der Datei sagt dir, wann ein Abschnitt anfängt und wann er aufhört? Und was machst du mit den Leerzeilen dazwischen?

**3. Die Datenstruktur für die Vorränge**
Du sagst "Adjacency List, also Dictionary mit Listen". Das ist ein guter Ansatz, aber noch unvollständig. Eine Adjacency List ist **gerichtet**, du musst dich also für eine Richtung entscheiden. Überleg dir, was die späteren Löser abfragen werden:

- Der RPW braucht pro Task das Gewicht aller Tasks, die *nach* ihm kommen.
- Beim Zuweisen musst du prüfen, ob alle Tasks, die *vor* einem Task kommen, schon zugewiesen sind.

Reicht dir eine Richtung dafür? Und welche Tasks haben in deinem Dictionary gar keinen Eintrag, wenn du nur die Zeilen der Datei als Quelle nimmst?

**4. Task-Zeiten**
Du bist unsicher zwischen Liste und Dictionary. Schau auf die Task-Nummern in der Datei: Bei welcher Zahl fangen sie an? Was bedeutet das für einen Zugriff wie `task_time[j]` bei einer Liste? Dein `demo.py` hat hier schon eine Entscheidung getroffen. Findest du, dass sie gut ist?

Beantworte bitte zuerst Punkt 1 und 2 und überleg dir bei 3 und 4, was dir auffällt. Das müssen keine fertigen Antworten sein.
