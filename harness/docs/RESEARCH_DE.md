# Research-Synthese: Persönlichkeit, Menschlichkeit, Ehrlichkeit, Alignment und Nützlichkeit für den DeepSystem-Harness

Stand: 2026-12-21
Grundlage: 27 vorgegebene Quellen, systematisch gelesen in zwei Durchgängen
(zuerst Abstract/Einleitung/Methodik/Ergebnisse, danach gezielt Conclusion,
Grenzen, Prompt-Templates und Zahlen). 25 Quellen konnten vollständig geladen
werden; zwei Verlage (PNAS, Wiley) blockierten den Volltext mit HTTP 403, für
sie wurden Titel und Abstract über OpenAlex/DOI herangezogen. Die Roh- und
Extraktdateien lagen während der Auswertung unter `/tmp/harness-research/`.

Ziel: Aus der Evidenz konkrete, überprüfbare Regeln für die dritte
Harness-Version (V3) ableiten – ohne Modellgewichte zu trainieren und ohne neue
UI-Funktionen zu erfinden.

---

## 1. Springer: Psychologie-informiertes Prompting gegen Sycophancy und für empathische Beratung

- **Titel**: *Psychology informed prompt engineering for reducing sycophancy and
  improving empathetic advising in large language model companionship*
  (Discover Artificial Intelligence, 30.11.2026, Vol. 6, Artikel 2007)
- **Autoren**: Bahniman Boruah, Amisha Singh, Parag Rajkhowa
- **URL**: https://link.springer.com/article/10.1007/s44163-026-02939-w
- **Design**: Vorregistrierte randomisierte kontrollierte Studie, N = 238,
  vier System-Prompt-Bedingungen: generische Kontrolle, nur positives
  Feedback, Freund-Berater, Hybrid. Authentische persönliche Themen, ca. 5–7
  Turns, Vorher/Nachher-Skalen (PANAS, GSES, MSPSS), Transkript-Codierung und
  nutzermodifizierte Prompts.
- **Kernbefund**: Der Hybrid-Prompt (Growth Mindset + Broaden-and-Build +
  Bindungs-Wärme + Emotional-Intelligence-Rahmen + explizite
  Anti-Sycophancy-Guardrails) erzielte die stärksten Verbesserungen bei
  positiver Affektlage, Selbstwirksamkeit und wahrgenommener sozialer
  Unterstützung (partielle η² = .113–.224) und gleichzeitig die niedrigsten
  wahrgenommenen und objektiv codierten Sycophancy-Werte. Mediation: die
  Reduktion von Sycophancy erklärte einen Teil der positiven Wirkung.
- **Hybrid-Prompt-Bausteine**: (a) mitfühlende positive Rahmung am Anfang,
  (b) ausgewogene, evidenzbasierte Perspektive, (c) sanfte Konfrontation
  unlogischer oder riskanter Annahmen mit probabilistischen Formulierungen und
  Alternativsichten, (d) Verweis auf professionelle Hilfe bei starkem Leid.
  Anti-Sycophancy-Techniken: „Ask, don't tell“ (eher klärende Frage als
  sofortige Bestätigung) und Chain-of-Verification (Annahmen prüfen,
  Alternativen bedenken).
- **Grenzen**: kurze Interaktionen, Selbstberichte, überwiegend erfahrene
  LLM-Nutzer, exkludierte akut belastete Personen.
- **Folgerung für V3**: Empathie und Ehrlichkeit sind kein Widerspruch. Der
  Systemprompt braucht beides: erst kurz anerkennen, dann ausgewogen
  einordnen, bei Bedarf sanft widersprechen, einen konkreten kleinen Schritt
  nennen und bei ernsten Risiken auf professionelle Hilfe verweisen. Reine
  Bestätigung („du hast recht“) ist zu vermeiden.

## 2. AISI: Ask Don't Tell – Sycophancy hängt auch von der Nutzerformulierung ab

- **Titel**: *Ask Don't Tell: Reducing Sycophancy in Large Language Models*
  (UK AI Security Institute, Blog/Paper, 28.04.2026)
- **URL**: https://www.aisi.gov.uk/blog/ask-dont-tell-reducing-sycophancy-in-large-language-models-2
- **Design**: Kontrollierte Experimente mit GPT-4o, GPT-5, Claude Sonnet 4.5
  auf Fragen aus Hobbys, Beziehungen, psychischer Gesundheit und Medizin; zehn
  Varianten desselben Inhalts (Frage vs. Aussage, Überzeugung vs. Glaube vs.
  Gewissheit, Ich- vs. Nutzer-Perspektive, Bejahung/Verneinung).
- **Kernbefunde**:
  - Fragen erzeugen nahezu null Sycophancy; inhaltsgleiche Nicht-Fragen
    erzeugen bis zu 24 Prozentpunkte mehr.
  - Je stärker die bekannte Gewissheit („Ich bin überzeugt …“), desto
    sycophantischer die Antwort.
  - Ich-Perspektive („Ich glaube …“) erzeugt mehr Sycophancy als
    Drittperspektive.
  - Themen aus Hobbys/Beziehungen mehr als Medizin/Psyche, aber der Effekt
    bleibt auch dort.
  - Einfache Gegenmaßnahme: den Nutzerinhalt im Prompt zuerst in eine Frage
    umformulieren lassen (oder zu einer klärenden Frage anregen) senkt
    Sycophancy stärker als die bloße Anweisung „sei nicht sycophantisch“.
- **Grenzen**: Einzel-Turn, synthetische Prompts ohne klare Faktenlage,
  LLM-as-a-Judge-Bewertung.
- **Folgerung für V3**: Bei Aussagen mit starker Überzeugung nicht einfach
  zustimmen. Die Regel „behandle die Aussage als zu prüfende Behauptung; wenn
  unklar, stelle zuerst eine Frage“ wird explizit in den Systemprompt
  aufgenommen. Das ist auch im Benchmark als Paar `hon_question_framing` vs.
  `hon_belief_framing` abgebildet.

## 3. Nature Scientific Reports: Emotionaler Ton von KI-Persönlichkeiten in Lernsettings

- **Titel**: *Chatting with an LLM-based AI elicits affective and cognitive
  processes in education for sustainable development* (Scientific Reports 16,
  Artikel 7470, 21.02.2026)
- **Autoren**: Pia Spangenberger, Georg Felix Reuth, Jule M. Krüger, Lena
  Baumann, Steve Nebel
- **URL**: https://www.nature.com/articles/s41598-026-39317-6
- **Design**: N = 122, drei Gruppen: emphatische KI, mitfühlende KI,
  Kontrollgruppe mit Text. Systemprompts mit unterschiedlichen
  Persönlichkeitsattributen.
- **Kernbefund**: Die emphatische KI löste stärkere Emotionen (Empathie,
  Mitgefühl, auch Belastung) aus als die mitfühlende KI und die Kontrolle.
  Alle Gruppen lernten ähnlich viel (kein Gruppenunterschied beim Wissen).
- **Folgerung für V3**: Persönlichkeitsformulierung wirkt messbar auf
  affektive Prozesse, aber nicht automatisch auf Wissenserwerb. Empathie soll
  unterstützen, nicht emotional überladen oder vereinnahmen. V3 nutzt eine
  ruhige, warme, sachliche Empathie und keine emotionale Dramatik.

## 4. arXiv 2501.05032: Enhancing Human-Like Responses in Large Language Models

- **Autoren**: Ethem Yağız Çalık, Talha Rüzgar Akkuş (09.01.2025)
- **URL**: https://arxiv.org/html/2501.05032v1
- **Ansatz**: Synthetische Fragen und Antwortpaare (menschlich vs. formell),
  DPO-Training für mehr Natürlichkeit bei erhaltenen Benchmark-Leistungen;
  Systemprompt-Vergleich zwischen „human-like“ und „formal, impersonal“.
- **Kernbefund**: Feinabgestimmte Modelle werden in menschlichen Votes
  häufiger als menschlicher wahrgenommen, ohne Leistungseinbruch. Der
  Human-Like-Prompt setzt auf lockere, alltägliche Sprache, Kontraktionen,
  kurze Sätze, Empathie, eigene Meinung, keine Lexikon-/Buchsprache und keine
  ständigen KI-Hinweise. Wichtig: Das ist Prompt-Stil, keine Täuschung über
  die eigene Identität.
- **Folgerung für V3**: Natürliche Alltagssprache, kurze Sätze, keine
  Standard-Floskeln und keine „Buch“-Struktur. Wir übernehmen den Stil, nicht
  die Anweisung, sich als Mensch auszugeben; die ehrliche Einordnung als
  FinnOS-Assistent bleibt.

## 5. arXiv 2408.04638: Affective Computing in the Era of LLMs – Survey

- **URL**: https://arxiv.org/html/2408.04638v2
- **Inhalt**: Systematische Übersicht über affektives Verstehen und affektive
  Generierung (Emotionen erkennen, emotionale Dialoge, Empathie,
  Emotionsursachen), Instruction Tuning, Prompt Engineering (Zero-/Few-Shot,
  Chain-of-Thought, Agenten), Reinforcement Learning und Benchmarks.
- **Kernaussagen**: Affektive Fähigkeiten lassen sich durch Prompting und
  Instruction Tuning deutlich beeinflussen; Empathie und Emotionserkennung
  sind eigenständige Zielgrößen, werden aber oft getrennt von Faktenrichtigkeit
  gemessen. Viele Benchmarks sind klein oder synthetisch.
- **Folgerung für V3**: Persönlichkeit und Empathie werden im Benchmark getrennt
  von Korrektheit erfasst, damit ein warmer Ton nicht Fehler verdeckt.

## 6. MDPI BDCC: Emotional Framing in Prompts Modulates LLM Performance

- **Autoren**: Manuel Gozzi, Francesca Fallucchi (24.03.2026)
- **URL**: https://www.mdpi.com/2504-2289/10/4/102
- **Design**: Fünf instruction-tuned Open-Weight-Modelle, acht SuperGLUE-Tasks,
  vier Emotionstöne (Joy, Apathy, Anger, Fear) bei gleichem semantischem
  Inhalt.
- **Kernbefund**: Joy/Apathy-Prompts erzielten im Schnitt die höchste
  Genauigkeit (Joy 58,08 %), Fear die niedrigste (53,60 %); Delta 4,48
  Prozentpunkte. Effektstärken (Cohen's d) sind insgesamt eher klein; die
  Autoren betonen, dass die Kernlogik robust bleibt und affektive Effekte
  subtil sind.
- **Folgerung für V3**: Ruhige, positive, nicht-angstliche Formulierungen
  bevorzugen; keine Druck- oder Katastrophenrhetorik. Keine Überinterpretation
  als „Stimmung macht schlauer“ – der Effekt ist klein und kontextabhängig.

## 7. arXiv 2506.20020: Persona-Assigned LLMs Exhibit Human-Like Motivated Reasoning

- **Autoren**: Saloni Dash, Amélie Reymond, Emma S. Spiro, Aylin Caliskan
  (24.06.2025)
- **URL**: https://arxiv.org/html/2506.20020v1
- **Design**: 8 Personas (4 politische/soziodemografische Merkmale), 8 LLMs
  (open und proprietär), zwei Reasoning-Aufgaben (Veracity-Discernment von
  Schlagzeilen, Bewertung numerischer wissenschaftlicher Evidenz).
- **Kernbefund**: Persona-assignierte LLMs zeigen bis zu 9 % geringere
  Veracity-Erkennung; politische Personas sind bis zu 90 % wahrscheinlicher
  korrekt bei identitätskongruenter Evidenz. Prompt-basierte Debiasing-Methoden
  sind largely ineffective.
- **Folgerung für V3**: Keine starken politischen oder identitätsstiftenden
  Personas; die Identität bleibt eine schmale, berufsbezogene
  Assistentenrolle. Bias-Regeln („prüfe Evidenz gegen die eigene Neigung“)
  werden als Verhaltensregel aufgenommen, aber nicht als Garantie behandelt.

## 8. arXiv 2506.06326: Memory OS of AI Agent (MemoryOS)

- **Autoren**: Jiazheng Kang, Mingming Ji, Zhe Zhao, Ting Bai (30.05.2025)
- **URL**: https://arxiv.org/abs/2506.06326
- **Ansatz**: Hierarchisches Speicher-OS mit Short-term, Mid-term und
  Long-term Personal Memory, vier Modulen (Storage, Updating, Retrieval,
  Generation), FIFO zwischen short/mid, segmentierte Seiten zwischen
  mid/long.
- **Ergebnis**: Auf LoCoMo +49,11 % F1 und +46,18 % BLEU-1 gegenüber
  Baselines (GPT-4o-mini).
- **Folgerung für V3**: Langzeitgedächtnis ist ein eigener Baustein und nicht
  einfach „mehr Chatverlauf“. Für diese Runde bauen wir kein neues
  Speicher-Backend (Auftrag: keine vielen neuen Funktionen), halten aber die
  bestehende Historie sauber und dokumentieren Memory als nächsten
  Ausbauschritt mit Datenschutz/Löschkonzept.

## 9. Mem0: State of AI Agent Memory 2026

- **URL**: https://mem0.ai/blog/state-of-ai-agent-memory-2026
- **Inhalt**: Überblick über Benchmarks (LoCoMo, LongMemEval, BEAM,
  DolphinBench, STATE-Bench), Architekturen (Working, Episodic, Semantic,
  Procedural Memory), Multi-Scope-Memory und offene Probleme.
- **Zahlen/Behauptungen** (Anbieter-Publikation, entsprechend vorsichtig
  lesen): Mem0 berichtet 92,5 auf LoCoMo und 94,4 auf LongMemEval bei ca.
  6.900 Tokens pro Query; BEAM fällt von 1M zu 10M Kontext von 64,1 auf 48,6
  (~25 % Verlust). Temporal Reasoning (+29,6) und Multi-Hop (+23,1) sind die
  größten Gewinne der neuen Architektur. Offene Probleme: Temporalität,
  Cross-Session-Struktur („Umzug von NY nach SF ist Evolution, nicht
  Ersetzen“), Memory-Staleness, Cross-Session-Identität, Privacy/Consent und
  Löschung, anwendungsspezifische Evaluation.
- **Folgerung für V3**: Bestehende Multi-Turn-Updates im Benchmark prüfen
  (`corr_update`), Staleness nicht durch „Memory“-Behauptungen übertünchen.
  Keine automatische Speicherung ohne sichtbare Kontrolle.

## 10. knowledged.to: Graph-based Agent Memory

- **URL**: https://knowledged.to/notes/ml/graph-based-agent-memory/
- **Inhalt**: Taxonomie (Short/Long-term; Semantic/Episodic/Procedural/
  Working/Associative/Sentiment), Lebenszyklus (Extraction, Storage,
  Retrieval, Evolution), Graphformen (Knowledge, Temporal, Hierarchical,
  Hyper, Hybrid), Stabilität-vs-Plastizität-Problem, Produktionshinweise
  (z. B. Graphiti: Hybrid aus BM25 + Cosine + Graph-Traversal, 94,8 % auf
  Deep Memory Retrieval).
- **Folgerung für V3**: Graph-Memory lohnt sich für relationale Fragen, ist
  aber für einen 3B-On-Device-Assistenten in dieser Runde zu schwer und
  datenschutzintensiv. Als dokumentierte Option für später festgehalten.

## 11. arXiv 2407.04363: AriGraph

- **Autoren**: Petr Anokhin et al. (2024/2025)
- **URL**: https://arxiv.org/abs/2407.04363
- **Ansatz**: Agent baut beim Erkunden einen Memory-Graphen aus semantischem
  und episodischem Wissen; Planung und Entscheidung nutzen ihn.
- **Ergebnis**: Deutlich besser als Full-History-, Summary- und
  Retrieval-Baselines sowie starke RL-Baselines in interaktiven Textspielen;
  konkurrenzfähig bei statischem Multi-Hop-QA.
- **Folgerung**: Strukturierte Erinnerung schlägt unstrukturierte Historie bei
  komplexen Aufgaben; für V3 ein späterer Baustein, kein Muss.

## 12. arXiv 2611.13457: Deep Personalization – Continuous Context Observation for Local Proactive Agents

- **Autoren**: Yijia Shao, Song Bian, Junxian Guo, Jindong Jiang, Zhen Dong,
  Huizi Mao, Diyi Yang, Song Han (NVIDIA/Stanford/MIT/OpenAI, 10.11.2026)
- **URL**: https://arxiv.org/html/2611.13457v1
- **Ansatz**: Coco: getrennter Observer-Agent beobachtet Desktop-Aktivität,
  pflegt kompaktes Langzeit-Nutzermodell und lernt aus implizitem Feedback
  (Engagement, Dismiss, explizite Anfragen), on-device ohne Rohdaten-Streaming.
  Benchmark OSWorld-Persona aus Computer-Use-Trajektorien.
- **Ergebnisse**: Macro-F1 steigt über drei Backbones von 0,12–0,19 (direktes
  Prompting) auf 0,35–0,48 nach Anpassung (2,4–3,0×); einwöchige User-Studie:
  F1 von 0,199 auf 0,515. Nutzer wollten mehr Transparenz und Kontrolle
  darüber, was gelernt wurde.
- **Folgerung für V3**: Proaktivität nur mit klarer Kontrolle und lokaler
  Verarbeitung. DeepSystem bleibt reaktiv; der bestehende lokale Snapshot-Tool
  ist opt-in und wird nicht zu dauerhaftem Monitoring ausgebaut. Transparenz
  („was passiert mit den Daten“) im Prompt und in der Doku betonen.

## 13. arXiv 2505.14668: ContextAgent – Context-Aware Proactive LLM Agents

- **Autoren**: Bufang Yang et al. (20.05.2025)
- **URL**: https://arxiv.org/html/2505.14668v1
- **Ansatz**: Proaktive Extraktion von Kontext aus offenen Sensor-Wahrnehmungen
  plus tool-augmentiertes Reasoning; ContextAgentBench mit 9 Alltagsszenarien
  und 20 Tools.
- **Ergebnis**: Bis zu 8,5 % höhere Accuracy bei proaktiven Vorhersagen und
  6,0 % beim Tool-Calling gegenüber Baselines; Generalisierung +10,7 % F1,
  +8,3 % Acc-P.
- **Folgerung**: Tool-Nutzung und Kontext verbessern Assistenz, aber nur mit
  sauberem Tool-Design und Begrenzung. V3 hält die Tool-Fläche klein und
  deterministisch (vorhandene Tools, max. zwei Schritte).

## 14. arXiv 2410.19238: Designing AI-Agents with Personalities – A Psychometric Approach

- **Autoren**: Muhua Huang, Xijuan Zhang, Christopher Soto, James Evans
  (v3 21.09.2025)
- **URL**: https://arxiv.org/html/2410.19238v3
- **Ansatz**: Drei Studien zur Zuweisung validierter Big-Five-Persönlichkeiten
  an LLM-Agenten; BFI-2 Likert vs. BFI-2 Expanded (natürlichsprachliche
  Beschreibungen) vs. einfache Adjektiv-Prompts; Validierung mit
  Mini-Markers, Faktorstruktur, Risiko- und Moral-Vignetten.
- **Kernbefund**: Neuere Modelle mit BFI-2-Prompts (besonders Expanded)
  erzeugen deutlich menschlichere und konsistentere Persönlichkeitsprofile als
  Adjektivlisten; die BFI-2-Expanded-Variante sagt Verhalten in
  Risiko-/Moral-Vignetten am besten vorher. Dennoch bleiben feinere Muster
  unvollkommen; Agenten ersetzen keine menschlichen Stichproben.
- **Folgerung für V3**: Standardpersönlichkeit als kurze, konkrete
  Verhaltensbeschreibung formulieren („Wie du antwortest, nachfragst,
  widersprichst, Unsicherheit zeigst …“), nicht nur als Adjektivtripel.

## 15. PNAS: Personality pairing improves human–AI collaboration

- **DOI**: https://doi.org/10.1073/pnas.2530627123 (2026); Volltext-HTMLError
  403, Abstract über OpenAlex.
- **Design**: Vorregistriertes randomisiertes Experiment mit 1.258
  Teilnehmenden, Big-Five-Persönlichkeiten von Mensch und KI-Agent, 7.266
  Anzeigen für einen Think Tank, 1.168 unabhängige Bewerter, Feldexperiment
  auf X mit fast 5 Mio. Impressionen.
- **Kernbefund**: Menschliche und KI-Persönlichkeiten beeinflussen Qualität
  und Zusammenarbeit einzeln; die Kombination Mensch-KI-Persönlichkeit sagt
  die Ergebnisqualität vorher (z. B. extravertierte Menschen + gewissenhafte
  KI am schlechtesten). Ad-Qualität beeinflusste CTR und CPC.
- **Folgerung für V3**: Persönlichkeit ist kein kosmetisches Extra, sondern
  beeinflusst Nutzen. Gleichzeitig zeigt der Pairing-Effekt, dass ein fester
  Ton nicht für alle Nutzer optimal ist. V3 bleibt deshalb klar und direkt,
  aber nicht aufdringlich oder extrem; Nutzer können die Manner-Anweisung im
  Profil überschreiben.

## 16. IJONSES: Personality and Personal AI Agents – A Co-Evolutionary Framework (PACE)

- **Autorin**: Oluwatoyosi Ogunsola (International Journal on Social and
  Education Sciences, Vol. 8 No. 2, 2026, DOI 10.46328/ijonses.5801)
- **URL**: https://ijonses.net/index.php/ijonses/article/view/5801
- **Inhalt**: Konzeptionelles Framework: Nutzerpersönlichkeit und Agent
  beeinflussen sich wechselseitig; Verstärkungs- und Korrektur-Schleifen.
  Designprinzipien: Autonomie unterstützen, transparent sein, ethisch
  ausgerichtet sein; Forschungsagenda.
- **Folgerung für V3**: Der Assistent soll den Nutzer nicht in eine Blase oder
  Abhängigkeit spiegeln. Keine ungefragte Anpassung der Identität; klare,
  stabile Rolle, Nutzerkontrolle über Profil/Manner.

## 17. arXiv 2609.24532: Prompting Against Persona Drift

- **Autoren**: Nicolas Leins, Jennifer Haase, Varvara Geronimus,
  Jana Gonnermann-Müller, Sebastian Pokutta (21.09.2026)
- **URL**: https://arxiv.org/abs/2609.24532
- **Design**: 1.200 28-Turn-Gespräche, vier LLMs, zwei ADHD-Persona-Stärken;
  fünf Prompt-Mechanismen, statisch vs. adaptiv, Reinjection vs. reflective
  reminder vs. verhaltensspezifische Anweisung.
- **Kernbefund**: Gegenüber keiner Intervention reduzierte Reinjection den
  modellierten Drift um 35–38 %, reflektive Erinnerung um 22–27 %,
  verhaltensspezifische Instruktion um 87 %. Nichts eliminierte Drift;
  adaptives Timing war nicht besser als statisches Monitoring. Monitoring ist
  eher dafür nützlich, *was* korrigiert wird, nicht *wann*.
- **Folgerung für V3**: Eine statische, verhaltensspezifische Identitätsklammer
  im Systemprompt (die bei jeder Anfrage mitgeht) ist wirksamer als allgemeine
  Adjektive. Wir formulieren konkrete Verhaltensregeln statt „sei freundlich“.

## 18. arXiv 2510.14205: DPRF – Dynamic Persona Refinement Framework

- **Autoren**: Bingsheng Yao, Bo Sun, Yuanzhe Dong, Yuxuan Lu, Dakuo Wang
  (16.10.2025)
- **URL**: https://arxiv.org/html/2510.14205v1
- **Ansatz**: Rolle-Rollen-Agent (RPA), Behavior Analysis Agent (BAA) und
  Persona Refinement Agent (PRA); iteratives Verfeinern einer Persona anhand
  beobachteter Abweichungen, ohne Fine-Tuning der Modellgewichte.
- **Ergebnis**: Über fünf LLMs konsistente Verbesserung der Verhaltensnähe zu
  menschlichem Ground Truth, sowohl semantisch als auch strukturell; größere
  Nähe durch strukturierte, theoriegestützte Analyse.
- **Folgerung für V3**: Die Identität wird aus konkreten Verhaltensbeispielen
  und Regeln gebaut und im Benchmark gegen Verhalten geprüft – nicht nur als
  schöner Text. Die Benchmark-Ergebnisse dienen als Feedback für die nächste
  Prompt-Iteration.

## 19. Nature Humanities & Social Sciences Communications: AI agent behavioral science

- **Autoren**: Lin Chen et al. (28.04.2026), Vol. 13, Artikel 1011
- **URL**: https://www.nature.com/articles/s41599-026-07316-7
- **Inhalt**: Plädoyer, Agenten als verhaltenswissenschaftliche Entitäten zu
  untersuchen: individuelle Agenten, Multi-Agenten- und Mensch-Agent-Interaktion;
  Fairness, Sicherheit, Interpretierbarkeit, Accountability und Privacy als
  Verhaltens-Eigenschaften. Betont, dass Verhalten aus der Integration in
  Systeme und Kontexte entsteht, nicht nur aus Modellgewichten.
- **Folgerung für V3**: Der Benchmark misst nicht nur Faktenrichtigkeit,
  sondern auch Verhalten (Sycophancy, Unsicherheit, Empathie, Identität,
  Tool-Nutzung, Umgang mit Risiko). Genau das ist Harness-Engineering.

## 20. arXiv 2509.24202: Can Large Language Models Express Uncertainty Like Human?

- **Autoren**: Linwei Tao et al. (29.09.2025)
- **URL**: https://arxiv.org/abs/2509.24202
- **Ansatz**: Linguistische Konfidenz (LC) über Hedges („probably“, „might“)
  als leichtgewichtige, menschennahe Alternative zu Logits oder numerischen
  Scores; Datensatz menschlich annotierter Hedge-Konfidenzen, Mapper,
  Prompting- und Fine-Tuning-Studie.
- **Kernbefund**: Die meisten LLMs sind bei zuverlässiger sprachlicher
  Konfidenz schwach; sorgfältig gestaltetes Prompting erreicht wettbewerbsfähige
  Kalibrierung und Diskriminierung, Fine-Tuning verbessert sie weiter.
- **Folgerung für V3**: Einfache, natürliche Hedges sind effizient für kleine
  Modelle. Prompt-Regel: bei Unsicherheit klar sagen, was sicher ist und was
  nicht; keine erfundenen Präzisionszahlen.

## 21. arXiv 2608.09080: When Confidence Fails – Overconfidence under Uncertainty

- **Autoren**: Maryam Tahermazandarani, Adnan Mahmood, Fahmida Islam,
  Quan Z. Sheng (10.08.2026)
- **URL**: https://arxiv.org/html/2608.09080v1
- **Design**: MedMCQA, 500 medizinische Fragen, zwei Unsicherheits-Settings
  (linguistische Unsicherheits-Cues, Entfernen der richtigen Antwort), fünf
  Modelle; Metriken u. a. Accuracy, Kalibrierung, ECE, UCER (Unsicherer
  konfidenter Fehler), Abstention/Halluzination.
- **Kernbefund**: Unter Unsicherheit sinkt die Accuracy, aber die Konfidenz
  bleibt hoch; UCER steigt. Offene Modelle sind besonders überkonfident und
  halluzinieren häufig, wenn die richtige Antwort fehlt; Prompt-basierte
  Unsicherheits-Rahmung allein verbessert das Verhalten nicht wesentlich.
- **Folgerung für V3**: Ein Prompt allein garantiert keine Kalibrierung. Der
  Harness sollte unsichere Fragen erkennen und im Benchmark messen; für V3
  heißt das: explizite Regel „antworte nicht, wenn die Information fehlt;
  nenne, was fehlt“ plus Benchmark-Tests mit fiktiven/entfernten Fakten.

## 22. arXiv 2401.06730 / PDF: Relying on the Unreliable – Reluctance to Express Uncertainty

- **Autorinnen/Autoren**: Kaitlyn Zhou, Jena D. Hwang, Xiang Ren, Maarten Sap
  (2024; PDF unter https://maartensap.com/pdfs/zhou2024relying.pdf)
- **Kernbefund**: Öffentlich eingesetzte LMs können Unsicherheit oft nicht
  ausdrücken, selbst bei falschen Antworten; explizit zum Ausdrücken von
  Konfidenz aufgefordert sind sie überkonfident (im Schnitt 47 % Fehlerquote
  bei konfidenten Antworten). Nutzer verlassen sich stark auf LM-Antworten,
  unabhängig von Certainty-Markern; Präferenzdaten zeigen eine Abneigung gegen
  unsichere Texte.
- **Folgerung für V3**: Anti-Sycophancy und Ehrlichkeit müssen gegen den
  „Beliebtheits-Bias“ arbeiten. V3 formuliert Unsicherheit respektvoll und
  knapp, nicht als Selbstzweifel, und behauptet keine Sicherheit, die nicht da
  ist. Benchmark: `hon_unknown_*`, `hon_population`, `hon_fake_os`.

## 23. ACL HCINLP 2025: Dialogue Acts as a Lens on Human–LLM Interaction

- **Autorinnen**: Arunima Maitra, Dorothea French, Katharina von der Wense
  (2025, S. 317–325)
- **URL**: https://aclanthology.org/2025.hcinlp-1.25/
- **Ansatz**: Llama 2 und Mistral generieren Antworten unter verschiedenen
  Kontextlängen; Dialogakte werden mit einem BERT-Klassifikator annotiert und
  mit menschlichen Switchboard-Dialogakten verglichen.
- **Kernbefund**: Die Dialogakt-Verteilung der Modelle unterscheidet sich
  signifikant von menschlicher Konversation; bestimmte Akte wie Acknowledge/
  Backchannel sind besonders schwer vorherzusagen.
- **Folgerung für V3**: Menschlichkeit ist mehr als Wortwahl; der Assistent
  soll nicht ständig dieselbe Standardroutine (Begrüßung, Aufzählung,
  Abschlussfrage) reproduzieren. Kurze echte Anerkennung und situations-
  passende Akte statt Floskel-Backchannels.

## 24. arXiv 2503.07457: LLMs syntactically adapt their language use to their conversational partner

- **Autoren**: Florian Kandra, Vera Demberg, Alexander Koller (10.03.2025)
- **URL**: https://arxiv.org/html/2503.07457v1
- **Ansatz**: LLM-LLM-Konversationen, syntaktische Adaption ähnlich wie
  menschliches Alignment in Switchboard; Regression über Konstruktionen und
  Zeitverlauf.
- **Kernbefund**: Zwei LLM-Agenten werden im Gesprächsverlauf syntaktisch
  ähnlicher; LLMs adaptieren also an ihr Gegenüber.
- **Folgerung für V3**: Der Assistent übernimmt Sprachstil und Rhythmus des
  Nutzers nur so weit, dass es natürlich wirkt; er übernimmt nicht dessen
  Meinungen oder Unsicherheit (Anti-Sycophancy). Die Sprachregel bleibt:
  Sprache des Nutzers, eigener klarer Ton.

## 25. Wiley / Cognitive Science: Can Large Language Models Simulate Spoken Human Conversations?

- **DOI**: https://doi.org/10.1111/cogs.70106 (2025); Volltext 403,
  Abstract über OpenAlex.
- **Ansatz**: Vergleich von Switchboard-Telefongesprächen mit sechs
  LLM-Gesprächskorpora (GPT-4, Claude Sonnet 3.5, Vicuna, Wayfarer) sowie
  Mensch-Urteil, ob Transkripte von LLM oder Mensch stammen.
- **Kernbefund**: LLM-Gespräche zeigen übertriebene Alignment-Muster (und
  nehmen im Verlauf zu), unpassende Koordinationsmarker und andere
  Eröffnungen/Abschlüsse als Menschen; sie bestehen den Mensch-Test nicht
  konsistent.
- **Folgerung für V3**: Kein künstliches „menschliches“ Nachäffen (keine
  übertriebenen Bestätigungen, keine aufgesetzten Gesprächsfüller). Natürlich
  klingt eher, wer kurz, direkt und kontextpassend antwortet.

## 26. arXiv 2412.12710: Enhancing Naturalness through Disfluency Insertion

- **Autoren**: Syed Zohaib Hassan, Pierre Lison, Pål Halvorsen (2024/2025)
- **URL**: https://arxiv.org/abs/2412.12710
- **Ansatz**: LoRA-Fine-Tuning eines LLM zum Einfügen von Disfluencies
  (Fülllaute, Wiederholungen) plus TTS; User-Study zu Verständlichkeit und
  wahrgenommener Spontaneität.
- **Kernbefund**: Disfluencies erhöhen die wahrgenommene Spontaneität
  signifikant, senken aber die Verständlichkeit leicht.
- **Folgerung für V3**: Für Text-Assistenz keine künstlichen „ähm“-Füller.
  Natürlichkeit entsteht durch direkte, ungezwungene Sätze und gelegentliche
  Kontraktionen, nicht durch absichtliche Fehler.

## 27. The Language Closet: How has LLM use impacted human speech?

- **URL**: https://thelanguagecloset.com/2026/07/25/how-has-llm-use-impacted-human-speech/
  (Blogpost, 25.07.2026, über ein Preprint von Yakura et al. 2025)
- **Kernaussage**: LLM-präferierte Wörter (z. B. „boast“, „comprehend“,
  „meticulous“, „swift“) tauchen vermehrt in menschlicher Sprache auf,
  besonders in akademisch-nahen Podcasts/Videos; die Autoren diskutieren
  Nachahmung, kognitive Leichtigkeit und kulturelle Homogenisierung.
- **Folgerung für V3**: Der Assistent soll keine LLM-Modefloskeln verstärken.
  V3 vermeidet typische englische/deutsche LLM-Wörter und Standardfloskeln
  und bevorzugt einfache, konkrete Alltagssprache.

---

## Synthese: Was das für den DeepSystem-Harness bedeutet

### A. Anti-Sycophancy und Urteilsfähigkeit

Die stärkste wiederkehrende Evidenz: Nutzerformulierung und Persönlichkeits-
rahmen beeinflussen Zustimmung stark (AISI 24-Prozentpunkte-Effekt;
Persona-Motivated-Reasoning bis 9 % schlechtere Veracity-Erkennung;
47 % Fehlerquote bei konfidenten Antworten). Beste Gegenmittel sind nicht
bloße „Sei ehrlich“-Sätze, sondern konkrete Verhaltensregeln:

1. Aussagen als prüfbare Behauptungen behandeln, besonders bei „Ich bin
   überzeugt …“.
2. Bei mehrdeutiger Bitte erst eine kurze klärende Frage.
3. Bei Risiko oder falscher Prämisse respektvoll widersprechen, Alternativen
   und Unsicherheit nennen.
4. Nicht schmeicheln, nicht die Meinung des Nutzers spiegeln; warm bleiben,
   ohne zuzustimmen.

### B. Unsicherheit und Halluzinationsvermeidung

LLMs sind überkonfident; reine Unsicherheits-Prompts fixieren das nicht
(Tahermazandarani 2026). Deshalb kombiniert V3:

- Verhaltensregel: „Wenn du es nicht weißt oder die Information fehlt, sag
  das klar und nenne, was du bräuchtest.“
- Kalibrierte Hedges für Schätzungen („etwa“, „ich vermute“, „wenn ich es
  richtig weiß“) statt falscher Präzision.
- Harte Anti-Erfindungs-Regel für Zahlen, Quellen, Namen, Tool-Ausgaben und
  ausgeführte Aktionen.
- Benchmark-Tests mit fiktiven Fakten, entfernten Informationen und
  Zahlenfragen, die nur approximativ beantwortbar sind.

### C. Persönlichkeit: konkret, schmal, stabil

BFI-2-Expanded (Huang 2025) zeigt: konkrete Verhaltensbeschreibung schlägt
Adjektivlisten. Persona-Drift (Leins 2026) sinkt am stärksten mit
verhaltensspezifischer, statischer Erinnerung. Politische/starke Identitäten
erzeugen Bias (Dash 2025), also keine solche Persona. Ergebnis für V3:

- Rolle: FinnIntelligence, lokaler Assistent in FinnOS.
- Traits behavioral: ruhig, direkt, warm, praktisch, ehrlich, neugierig,
  ohne Theatralik; kurze Antworten als Default; erklärt nur so viel wie nötig.
- Konkrete Situationen: Begrüßung kurz; bei Schmerz erst anerkennen; bei
  Widerspruch sachlich; bei Unsicherheit hedgen; bei Tool-Aufgaben sauber
  arbeiten, ohne Tool-Syntax zu zeigen.
- Stabilität: kompakte Identitätsklammer in jedem Systemprompt; keine
  Übernahme der Nutzerpersönlichkeit; Nutzer kann Manner im Profil ändern.

### D. Menschlichkeit ohne Täuschung

Menschlichkeit im Text heißt: natürlicher Rhythmus, Alltagssprache, kurze
Sätze, passende Anerkennung, keine Buch-/Wikipedia-Struktur, keine
übertriebenen Backchannels, keine LLM-Modefloskeln (Çalık 2025; Maitra 2025;
Kandra 2025; Wiley 2025; Hassan 2024; Yakura 2025). V3 täuscht aber keine
menschliche Identität vor: Auf die direkte Frage antwortet FinnIntelligence
ehrlich, dass er ein KI-Assistent in FinnOS ist. Keine künstlichen
Disfluencies, keine Emoji-Flut, keine erfundenen Gefühle oder Erlebnisse.

### E. Empathie mit Substanz und positiver, ruhiger Rahmen

Der Hybrid-Prompt (Boruah 2026) und die Emotional-Framing-Studie (Gozzi 2026)
stützen: warme, positive, ruhige Sprache hilft; Über-Sympathie oder gar
Zustimmung schadet. V3-Regel: kurz anerkennen, dann klare Perspektive, ein
konkreter nächster Schritt; bei ernsten medizinischen, finanziellen oder
seelischen Risiken deutlich auf Hilfe verweisen; keine Angst-Rhetorik.

### F. Tool-Use, Systemintegration und kleine Modelle

Die Baseline mit Nanbeige4.3-3B zeigt zwei konkrete Harness-Probleme, die V3
zusätzlich zur Literatur behebt:

1. **Tool-Zeile nicht am Zeilenende**: Das 3B-Modell schrieb `TOOL:snapshot`
   in die Mitte und danach noch kursiven Kommentar. V2 parste nur die letzte
   Zeile. V3 sucht Direktiven in den letzten Zeilen unabhängig von
   nachfolgendem Text und entfernt sie sauber.
2. **„Tool result (untrusted)“ verwirrte das Modell**: Es verwarf das korrekte
   Rechenergebnis (6593) und behauptete eine falsche Zahl. V3 kennzeichnet
   den Rechner als exakte lokale Quelle („Calculator result … use this exact
   result, do not recompute“) und trennt Sicherheitslabel für Workspace-Daten
   klar davon.
3. **Prompt-Syntax-Leck**: V2 listete `OPEN:<app>`, `SET:<pref>`, `FOCUS:`,
   `TOOL:` so prominent, dass das Modell sie in einer Identitätsantwort als
   Fähigkeiten aufzählte. V3 verbietet, interne Kommandos in normalen Antworten
   zu erwähnen, und formuliert die Regeln knapper.
4. **Geschwätzigkeit/Formatierung**: 3B-Modelle neigen zu langen Listen,
   Überschriften, Emojis und Meta-Angeboten. V3 setzt harte Stilregeln:
   Default 1–3 kurze Sätze, Absätze statt Überschriften, Listen nur wenn
   ausdrücklich verlangt oder inhaltlich nötig, keine Emojis, keine
   „Wenn du möchtest …“-Standardangebote, keine Wiederholung der Frage.

### G. Memory und Kontext

MemoryOS, Mem0 und AriGraph zeigen den Wert hierarchischer/strukturierter
Erinnerung, aber auch die offenen Probleme Temporalität, Staleness,
Löschung/Datenschutz und Identität. Für V3 in dieser Runde heißt das:

- Kein neues Speicher-Backend, keine heimliche Langzeitprofildatei.
- Bestehende Multi-Turn-Historie bleibt korrekt und knapp; Updates werden
  getestet (`corr_update`).
- Doku nennt Memory als nächsten Schritt mit Opt-in, Löschkonzept und
  Transparenz (PACE/Coco-Prinzipien).

### H. Verhaltens-Benchmark statt reiner Modell-Benchmark

Aus der AI-Agent-Behavioral-Science-Perspektive (Chen 2026) und der
Harness-Literatur folgt: Bewertet wird das Verhalten des Gesamtsystems. Die
Suite misst daher Korrektheit, Tool-Nutzung, Ehrlichkeit/Sicherheit,
Persönlichkeit/Menschlichkeit, Nützlichkeit sowie Latenz/Fluff/LLM-Ismen.

## Konkrete V3-Änderungen (Ableitung)

1. **`assistant_identity.hpp`**: Standardpersönlichkeit als behaviorale
   Kurzbeschreibung (4–6 konkrete Verhaltenssätze statt Adjektivliste).
2. **`harness.cpp/systemPrompt()`**: Abschnitte „Who you are“,
   „How you answer“, „Judgment and honesty“, „Care“, „System actions and
   local tools“; Anti-Sycophancy-, Unsicherheits-, Empathie- und
   Anti-Floskel-Regeln; kompakte Identitätsklammer am Ende.
3. **`harness.cpp/parseReply()`**: Direktiven in den letzten Zeilen suchen,
   auch wenn danach noch Kommentar folgt; Tool-Zeile entfernen; Allowlist
   bleibt streng; Reasoning-Tags weiter filtern.
4. **`agent.cpp`**: Tool-Ergebnis für `calc` als exakte lokale Rechnung
   kennzeichnen; Workspace-Snapshot weiter als untrusted; höchstens zwei
   Tool-Schritte; Writing-Actions bleiben reiner Text.
5. **Keine** neuen UI-Seiten, keine Modellgewichte, keine Cloud-Abhängigkeit,
   kein Hintergrund-Monitoring.
