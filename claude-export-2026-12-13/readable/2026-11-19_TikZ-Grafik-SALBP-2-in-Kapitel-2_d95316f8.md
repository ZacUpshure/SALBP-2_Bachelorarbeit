# TikZ-Grafik SALBP-2 in Kapitel 2

Folder: -Users-aaronengelmann-Downloads-bhtThesis

## You (2026-11-19 22:18 UTC)

kannst du diese tikz grafik in mein projekt einfügen hier als letztes element in chapter 2 ? dabei sind ein paar zeile die zb die pakete lade die müssten an der entsprechenden stelle eingeseztt werden wo das template das vorsieht ansonsten zeilen die das dokument erstellen und warscheinlich irgendwo schon vorhanden sind müssen nicht übernommen werden:

"

<pasted_content id="533d">
% Beispiel: Moves und Metropolis-Akzeptanz bei SALBP-2 (fiktive Zeiten)
% Benoetigt: \usepackage{tikz, amsmath} und
% \usetikzlibrary{shapes.geometric, arrows.meta, calc}
\documentclass[tikz,border=8pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{amsmath}
\usetikzlibrary{shapes.geometric,arrows.meta,calc}

\definecolor{cTask}{HTML}{DCEBF7}
\definecolor{cMoved}{HTML}{FBD38D}

\tikzset{
  tk/.style={draw=black!70, fill=cTask},
  mv/.style={draw=black!80, fill=cMoved, very thick},
  arr/.style={-{Stealth[length=2.2mm]}, thick, black!70},
  cline/.style={red!70!black, dashed, thick},
  nd/.style={circle, draw=black!70, fill=cTask, minimum size=0.7cm, inner sep=0pt, font=\small}
}

% \task{x}{Basis (Zeiteinheiten)}{Dauer}{Name}{Stil}; 1 Zeiteinheit = 0.3 cm
\newcommand{\task}[5]{%
  \path[#5] (#1,{#2*0.3}) rectangle ++(1.2,{#3*0.3});
  \draw[#5] (#1,{#2*0.3}) rectangle ++(1.2,{#3*0.3});
  \node[font=\small] at ({#1+0.6},{#2*0.3+#3*0.15}) {#4\,(#3)};}

% \station{x}{Nr}{Last}
\newcommand{\station}[3]{%
  \node[font=\footnotesize] at ({#1+0.6},-0.3) {Station #2};
  \node[font=\footnotesize] at ({#1+0.6},{#3*0.3+0.25}) {#3};}

\begin{document}
\begin{tikzpicture}[>=Stealth]

% ---------- Vorranggraph ----------
\node[font=\small\bfseries, anchor=west] at (-0.2,6.6) {Vorranggraph und Zeiten (fiktives Beispiel)};
\node[nd] (A) at (0.4,5.5)  {A};
\node[nd] (B) at (0.4,4.3)  {B};
\node[nd] (C) at (2.0,4.9)  {C};
\node[nd] (D) at (2.0,3.7)  {D};
\node[nd] (E) at (3.6,4.3)  {E};
\node[nd] (F) at (5.2,4.3)  {F};
\draw[arr] (A)--(C); \draw[arr] (B)--(C); \draw[arr] (C)--(E);
\draw[arr] (D)--(E); \draw[arr] (E)--(F);
\node[font=\footnotesize, anchor=west, align=left] at (6.2,4.8)
  {$t_A=4,\ t_B=3,\ t_C=5,\ t_D=2,\ t_E=4,\ t_F=3$\\
   $m=3$ Stationen, Summe $=21$, also $C\ge 7$};

% ---------- Zustand (a) ----------
\begin{scope}[shift={(0,0)}]
  \task{0}{0}{4}{A}{tk}  \task{0}{4}{3}{B}{tk}  \task{0}{7}{2}{D}{mv}
  \task{1.4}{0}{5}{C}{tk}
  \task{2.8}{0}{4}{E}{tk} \task{2.8}{4}{3}{F}{tk}
  \station{0}{1}{9} \station{1.4}{2}{5} \station{2.8}{3}{7}
  \draw[cline] (-0.15,2.7) -- (4.15,2.7);
  \node[font=\footnotesize, red!70!black, anchor=west] at (4.15,2.7) {$C=9$};
  \node[font=\small\bfseries, anchor=north] at (2.0,-0.9) {(a) Ausgangslösung};
\end{scope}

% ---------- Zustand (b) ----------
\begin{scope}[shift={(8.2,0)}]
  \task{0}{0}{4}{A}{tk}  \task{0}{4}{3}{B}{tk}
  \task{1.4}{0}{5}{C}{tk} \task{1.4}{5}{2}{D}{mv}
  \task{2.8}{0}{4}{E}{tk} \task{2.8}{4}{3}{F}{tk}
  \station{0}{1}{7} \station{1.4}{2}{7} \station{2.8}{3}{7}
  \draw[cline] (-0.15,2.1) -- (4.15,2.1);
  \node[font=\footnotesize, red!70!black, anchor=west] at (4.15,2.1) {$C=7$};
  \node[font=\small\bfseries, anchor=north] at (2.0,-0.9) {(b) Verbesserung};
\end{scope}

% ---------- Zustand (c) ----------
\begin{scope}[shift={(16.4,0)}]
  \task{0}{0}{4}{A}{tk}  \task{0}{4}{3}{B}{tk}
  \task{1.4}{0}{5}{C}{tk}
  \task{2.8}{0}{4}{E}{tk} \task{2.8}{4}{3}{F}{tk} \task{2.8}{7}{2}{D}{mv}
  \station{0}{1}{7} \station{1.4}{2}{5} \station{2.8}{3}{9}
  \draw[cline] (-0.15,2.7) -- (4.15,2.7);
  \node[font=\footnotesize, red!70!black, anchor=west] at (4.15,2.7) {$C=9$};
  \node[font=\small\bfseries, anchor=north] at (2.0,-0.9) {(c) Verschlechterung};
\end{scope}

% ---------- Uebergaenge ----------
\draw[arr] (5.3,1.3) -- (7.9,1.3);
\node[font=\footnotesize, align=center, anchor=south] at (6.6,1.45)
  {D: S1 $\to$ S2\\ $\Delta C=-2$\\ \textbf{immer akzeptiert}};

\draw[arr] (13.4,1.3) -- (16.1,1.3);
\node[font=\footnotesize, align=center, anchor=south] at (14.75,1.45)
  {D: S2 $\to$ S3\\ $\Delta C=+2$\\ \textbf{akzeptiert mit}\\ $p=e^{-2/T}$};

% ---------- Akzeptanzwahrscheinlichkeit ----------
\node[font=\footnotesize, align=left, draw=black!35, rounded corners=2pt, inner sep=5pt,
      anchor=north west] at (16.4,-1.5)
  {$T=5$ (heiß): $p\approx 0{,}67$\\
   $T=0{,}5$ (kalt): $p\approx 0{,}02$};

% ---------- Hinweis Vorrang ----------
\node[font=\footnotesize, align=left, draw=black!35, rounded corners=2pt, inner sep=5pt,
      anchor=north west, text width=14.6cm] at (0,-1.5)
  {Unzulässig wäre z.\,B. E auf Station 1: der Vorgänger C läge dann auf einer späteren Station.
   Solche Nachbarn werden vor der Bewertung verworfen.\\
   Orange = bewegte Aufgabe; Zahl in Klammern = Dauer $t_i$; Zahl über der Säule = Stationslast.};

\end{tikzpicture}
\end{document}
</pasted_content id="533d">

"

## Claude (2026-11-19 22:18 UTC)

_[used tool: Read]_

## Claude (2026-11-19 22:18 UTC)

_[used tool: Bash]_

## Claude (2026-11-19 22:18 UTC)

_[used tool: Bash]_

## Claude (2026-11-19 22:18 UTC)

_[used tool: Read]_

## Claude (2026-11-19 22:18 UTC)

_[used tool: Bash]_

## Claude (2026-11-19 22:18 UTC)

_[used tool: Read]_

## Claude (2026-11-19 22:18 UTC)

_[used tool: Edit]_

## Claude (2026-11-19 22:18 UTC)

_[used tool: Edit]_

## Claude (2026-11-19 22:18 UTC)

_[used tool: Bash]_

## Claude (2026-11-19 22:19 UTC)

Ich habe die Grafik ans Ende von Kapitel 2 gesetzt. `main.tex` kompiliert ohne Fehler (22 Seiten). Das Ergebnis im PDF habe ich noch nicht angesehen. Die BibTeX-Meldung zu fehlenden `\citation`-Befehlen stammt nicht von der Grafik.

- **Pakete in `main.tex`:** Nach `\usepackage{amsmath}` habe ich `\usepackage{tikz}` und `\usetikzlibrary{shapes.geometric,arrows.meta,calc}` eingefügt. `amsmath`, `fontenc` und `inputenc` gab es schon.
- **Farben, Styles und Makros in `personalMacros.tex`:** Dort stehen jetzt `cTask`, `cMoved`, `\tikzset{...}` und die zwei Hilfsmakros. Ich habe die Makros von `\task` und `\station` in `\salbpTask` und `\salbpStation` umbenannt, damit sie nicht mit anderen Paketen kollidieren.
- **Grafik am Ende von `kapitel2/ch2.tex`:** Sie steht in einer `figure`-Umgebung mit `\resizebox{\textwidth}{!}` und der Caption „Moves und Metropolis-Akzeptanz bei SALBP-2 (fiktive Zeiten)". Das Label ist `fig:salbp2_moves_metropolis`. Die Grafik ist rund 21 cm breit und wird deshalb auf Textbreite verkleinert, die Schrift wird entsprechend kleiner.
- **Nicht übernommen:** `\documentclass`, `\begin{document}` und `\end{document}`.

Wenn du die Beschriftung der Grafik besser lesbar willst, kann ich sie auf zwei Zeilen umbauen oder auf eine Querformat-Seite legen.

## You (2026-11-20 12:22 UTC)

ich habe das tikz bild mit dem kommentar tikz bild 1 versehen. ich habe das bild momentan auf scale=0.5 weil es sonst zu lang ist. kannst du die grafik so anpassen dass sit etwas mehr in die breite statt in die länge geht damit ich es größer machen kann ?

## Claude (2026-11-20 12:22 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:22 UTC)

_[used tool: Read]_

## Claude (2026-11-20 12:22 UTC)

_[used tool: Read]_

## Claude (2026-11-20 12:23 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:23 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:23 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:23 UTC)

Ich prüfe gerade das gerenderte Ergebnis: Das PDF ist erzeugt, jetzt suche ich die Seite mit dem Flussdiagramm und sehe sie mir an.

## Claude (2026-11-20 12:23 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:23 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:23 UTC)

_[used tool: Read]_

## Claude (2026-11-20 12:23 UTC)

Das ist das Inhaltsverzeichnis, nicht das Diagramm. Ich sehe mir Seite 18 an.

## Claude (2026-11-20 12:24 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:24 UTC)

_[used tool: Read]_

## Claude (2026-11-20 12:24 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:24 UTC)

_[used tool: Read]_

## Claude (2026-11-20 12:24 UTC)

BSD-sed hat den Befehl abgelehnt, deshalb ist nichts geändert. Ich mache es mit Edit.

## Claude (2026-11-20 12:24 UTC)

_[used tool: Edit]_

## Claude (2026-11-20 12:24 UTC)

_[used tool: Edit]_

## Claude (2026-11-20 12:24 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:24 UTC)

_[used tool: Read]_

## Claude (2026-11-20 12:24 UTC)

Ich habe das Flussdiagramm in `kapitel2/ch2.tex` breiter statt höher gemacht und neu kompiliert. Es kompiliert ohne Fehler, und ich habe die gerenderte Seite angesehen.

- **Anordnung:** Statt einer langen Spalte hat es jetzt drei Spalten.
  - Links stehen Start und Ausgabe.
  - In der Mitte laufen „Nachbarn erzeugen → übernehmen → Abkühlen → Zeitbudget?“.
  - Rechts stehen „Vorrang erfüllt?“, die Metropolis-Entscheidung und „verwerfen“.
- **Rücksprung:** Die „nein“-Schleife von „Zeitbudget erreicht?“ läuft jetzt rechts außen nach oben zurück zu „Nachbarn erzeugen“. Der Rücksprung bei „Vorrang erfüllt?“ läuft oben über dieselbe Linie.
- **Größe:** Das Bild ist etwa 12 cm hoch (vorher rund 20 cm bei Scale 1) und steht auf `scale=0.9`. Das passt gerade in die Textbreite. Mehr Scale geht nicht, weil das Diagramm sonst in den Rand ragt. Ich habe außerdem die Ausgabe-Box etwas breiter gemacht, damit „beste Zuordnung“ nicht mehr getrennt wird.
- **Warnung:** LaTeX meldet eine Overfull-hbox von 2,6 pt bei Zeile 390. Das ist unsichtbar. Mit `scale=0.88` verschwindet sie.

Mir ist aufgefallen, dass du in `personalMacros.tex` die Styles `tk`, `mv` und `nd` sowie die Farben `cTask` und `cMoved` ersetzt hast. Die Balkendiagramm-Grafik aus dem ersten Schritt würde so nicht mehr kompilieren. `\salbpTask` und `\salbpStation` sind noch da. Falls du sie noch brauchst, sag Bescheid.

## You (2026-11-20 12:26 UTC)

ich glaube ich habe das auversehen rückgängig gemacht kannst du mal schauen ob die änderungen nochda sind ?

## Claude (2026-11-20 12:26 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:26 UTC)

_[used tool: Bash]_

## Claude (2026-11-20 12:26 UTC)

Ja, die Änderungen am Flussdiagramm waren weg. In `kapitel2/ch2.tex` stand wieder das alte einspaltige Layout mit `scale=0.5`. Ich habe das breite Layout neu eingesetzt, und es kompiliert ohne Fehler.

Das Diagramm steht wieder auf `scale=0.9` mit drei Spalten, dem Rücksprung rechts außen und der breiteren Ausgabe-Box. Die anderen Dateien sind unverändert: `personalMacros.tex` hat noch die Styles `proc`, `io`, `dec`, `arr` und `lab`. `main.tex` lädt weiterhin TikZ mit den Bibliotheken `fit` und `backgrounds`.

Die Zeile `\usetikzlibrary{shapes.geometric,arrows.meta,calc}` steht in `main.tex` zweimal, in Zeile 19 und 20. Das ist harmlos, aber Zeile 19 kannst du löschen.
