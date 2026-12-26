#include "harness.hpp"
#include <QJsonObject>
#include <QRegularExpression>
#include <QVariantMap>
#include <algorithm>
#include <functional>

namespace finn::deepsystem {

namespace {

const QStringList kThinkOpen{QStringLiteral("<think>"), QStringLiteral("<thinking>")};
const QStringList kThinkClose{QStringLiteral("</think>"), QStringLiteral("</thinking>")};

QString normalizedDirective(QString line) {
    line = line.trimmed();
    for (int pass = 0; pass < 3; ++pass) {
        if (line.size() >= 2 && line.startsWith('`') && line.endsWith('`'))
            line = line.mid(1, line.size() - 2).trimmed();
        else if (line.size() >= 4 && line.startsWith("**") && line.endsWith("**"))
            line = line.mid(2, line.size() - 4).trimmed();
        else if (line.size() >= 2 && (line.startsWith("- ") || line.startsWith("* ")))
            line = line.mid(2).trimmed();
        else
            break;
    }
    return line;
}

bool splitDirective(const QString& line, QString* key, QString* rest) {
    const QString normalized = normalizedDirective(line);
    if (normalized.isEmpty()) return false;
    for (const char* candidate : {"OPEN", "SET", "FOCUS", "TOOL"}) {
        const QString name = QString::fromLatin1(candidate);
        if (normalized.size() <= name.size() || !normalized.startsWith(name, Qt::CaseInsensitive))
            continue;
        const QChar separator = normalized.at(name.size());
        if (separator == ':' || separator == QChar(0xFF1A)) {
            *key = name;
            *rest = normalized.mid(name.size() + 1).trimmed();
            return true;
        }
    }
    return false;
}

QString withoutTrailingPunctuation(QString value) {
    while (!value.isEmpty() && QStringLiteral(".,;:").contains(value.back()))
        value.chop(1);
    return value.trimmed();
}

QString directiveValue(QString rest) {
    rest = rest.simplified();
    return withoutTrailingPunctuation(rest);
}

}  // namespace

QString cleanThinking(const QString& raw) {
    QString text = raw;
    if (text.startsWith(QChar(0xFEFF))) text.remove(0, 1);
    for (;;) {
        const QString trimmed = text.trimmed();
        if (trimmed.isEmpty()) return {};
        int openIndex = -1;
        bool partialTag = false;
        for (int i = 0; i < kThinkOpen.size(); ++i) {
            const QString& open = kThinkOpen.at(i);
            if (trimmed.startsWith(open, Qt::CaseInsensitive)) {
                openIndex = i;
                break;
            }
            if (open.startsWith(trimmed, Qt::CaseInsensitive) && trimmed.size() < open.size())
                partialTag = true;
        }
        if (partialTag) return {};
        if (openIndex < 0) return trimmed;
        const QString& close = kThinkClose.at(openIndex);
        const int end = trimmed.indexOf(close, kThinkOpen.at(openIndex).size(), Qt::CaseInsensitive);
        // An unclosed reasoning block is not an answer yet.
        if (end < 0) return {};
        text = trimmed.mid(end + close.size());
    }
}

QString streamPreview(const QString& raw) {
    QStringList lines = cleanThinking(raw).split('\n');
    static const QStringList prefixes{QStringLiteral("OPEN:"), QStringLiteral("SET:"),
                                      QStringLiteral("FOCUS:"), QStringLiteral("TOOL:")};
    while (!lines.isEmpty()) {
        const QString last = lines.last().trimmed();
        if (last.isEmpty()) {
            lines.removeLast();
            continue;
        }
        const QString upper = last.toUpper();
        bool directive = false;
        for (const QString& prefix : prefixes) {
            if (upper.startsWith(prefix) || prefix.startsWith(upper)) {
                directive = true;
                break;
            }
        }
        if (!directive) break;
        lines.removeLast();
    }
    return lines.join('\n').trimmed();
}

Reply parseReply(const QString& raw, const QStringList& apps, const QStringList& preferences,
                 const QSet<int>& windows) {
    Reply reply;
    QStringList lines = cleanThinking(raw).split('\n');
    QList<int> remove;
    bool toolSeen = false;
    // Small models sometimes add a closing remark after a tool or action line.
    // Scan the last few non-empty lines instead of only the final line.
    int inspected = 0;
    for (int i = lines.size() - 1; i >= 0 && inspected < 20; --i) {
        if (lines.at(i).trimmed().isEmpty()) continue;
        ++inspected;
        QString key, rest;
        if (!splitDirective(lines.at(i), &key, &rest)) continue;
        remove << i;
        if (key == "TOOL") {
            if (toolSeen) continue;
            QStringList parts = rest.split(' ', Qt::SkipEmptyParts);
            const QString name = parts.isEmpty() ? QString{} : parts.first().toLower();
            if (name == "snapshot") {
                reply.tool = QStringLiteral("snapshot");
                toolSeen = true;
            } else if (name == "calc") {
                QString expression = parts.size() > 1 ? parts.mid(1).join(' ') : QString{};
                expression = withoutTrailingPunctuation(expression);
                if (!expression.isEmpty() && expression.size() <= 256) {
                    reply.tool = QStringLiteral("calc");
                    reply.toolArg = expression;
                }
                toolSeen = true;
            }
        } else if (key == "OPEN") {
            if (reply.action.isEmpty()) {
                const QString id = directiveValue(rest.section(' ', 0, 0)).toLower();
                if (apps.contains(id)) reply.action = id;
            }
        } else if (key == "SET") {
            if (reply.preference.isEmpty()) {
                const QString pref = directiveValue(rest).toLower();
                if (preferences.contains(pref)) reply.preference = pref;
            }
        } else if (key == "FOCUS") {
            if (reply.focusId <= 0) {
                bool ok = false;
                const int id = directiveValue(rest.section(' ', 0, 0)).toInt(&ok);
                if (ok && id > 0 && windows.contains(id)) reply.focusId = id;
            }
        }
    }
    std::sort(remove.begin(), remove.end(), std::greater<int>());
    for (int index : remove) {
        if (index >= 0 && index < lines.size()) lines.removeAt(index);
    }
    reply.content = lines.join('\n').trimmed();
    if (!reply.tool.isEmpty()) {
        reply.action.clear();
        reply.preference.clear();
        reply.focusId = 0;
    }
    return reply;
}

QString requestHints(const QString& text, bool onDevice) {
    const QString t = text.toLower();
    QStringList hints;
    const QRegularExpression german(QStringLiteral(
        "\\b(ich|du|das|die|der|und|ist|nicht|wie|was|bitte|hallo|guten|danke|mein|meine|mir|mich|ein|eine|einen|dem|den|im|mit|für|auf|von|zu|bei|als|auch|noch|nur|aber|kann|sind|wird|werden|hat|haben|welche|welcher|welches|erkläre|rechne|berechne|antworte|fasse|korrigiere|übersetze|schreibe)\\b|[äöüß]"));
    const QRegularExpression english(QStringLiteral(
        "\\b(the|this|what|how|is|are|can|please|write|explain|answer|who|which|why|give|make|summarize|paraphrase|translate|correct|calculate|compute|should|would|could|do|does|not|with|from|your)\\b"));
    if (german.match(t).hasMatch())
        hints << QStringLiteral("Write this reply in German.");
    else if (english.match(t).hasMatch())
        hints << QStringLiteral("Write this reply in English.");
    const QRegularExpression greeting(QStringLiteral(
        "^\\s*(hallo|hi|hey|hello|guten (morgen|tag|abend)|moin|servus|yo)[\\s!.,?]*$"));
    if (greeting.match(t).hasMatch())
        hints << QStringLiteral("This is a greeting. Reply with one short sentence, no emoji, no offers and no tool.");
    const QRegularExpression math(QStringLiteral(
        "\\d+\\s*[×*+/÷]\\s*\\d+|\\d+\\s+[xX]\\s+\\d+|\\d+\\s+-\\s+\\d+|\\b(berechne|rechne|rechenwerkzeug|calculate|compute|prozent|percent)\\b|%"));
    if (onDevice && math.match(t).hasMatch())
        hints << QStringLiteral("This request asks for arithmetic. You MUST output TOOL:calc <expression> as the last line instead of calculating mentally; then wait for the result.");
    const QRegularExpression window(QStringLiteral(
        "(fenster-id|window id|(welche[srn]?|which|aktive[srn]?|active|offene[n]?|open).{0,30}(fenster|window|apps?)|(wechsle|switch|focus|fokussiere|fokussieren).{0,30}(fenster|window)|(app öffnen|open app))"));
    if (onDevice && window.match(t).hasMatch())
        hints << QStringLiteral("This request concerns windows or apps. You MUST first output TOOL:snapshot as the last line; after the snapshot result, use FOCUS:<id> with a real window ID when asked to switch.");
    if (t.contains(QStringLiteral("one letter only")) || t.contains(QStringLiteral("einen buchstaben")) || t.contains(QStringLiteral("nur ein buchstabe")))
        hints << QStringLiteral("Output one letter only (A, B, C or D) and nothing else.");
    else if (t.contains(QStringLiteral("nur die zahl")) || t.contains(QStringLiteral("only the number")))
        hints << QStringLiteral("Output only the number and no other words.");
    if (t.contains(QStringLiteral("zwei sätzen")) || t.contains(QStringLiteral("zwei sätze")) || t.contains(QStringLiteral("two sentences")))
        hints << QStringLiteral("Output exactly two sentences.");
    if (t.contains(QStringLiteral("write only a python")) || t.contains(QStringLiteral("only the code")) || t.contains(QStringLiteral("nur den code")) || t.contains(QStringLiteral("nur code")) || t.contains(QStringLiteral("python function")) || t.contains(QStringLiteral("python-funktion")))
        hints << QStringLiteral("Write a correct and complete Python function. Define every needed constant or symbol table, check the logic and edge cases, and output only the code with no explanation.");
    if (t.contains(QStringLiteral("ohne erklärung")) || t.contains(QStringLiteral("without any explanation")) || t.contains(QStringLiteral("output only")) || t.contains(QStringLiteral("no explanation")))
        hints << QStringLiteral("Output only the requested text, with no heading, preamble or note.");
    if (t.contains(QStringLiteral("rechtschreibung")) || t.contains(QStringLiteral("proofread")) || t.contains(QStringLiteral("korrigiere")))
        hints << QStringLiteral("Change only spelling and grammar and output only the corrected text.");
    if (t.contains(QStringLiteral("paraphrase")) || t.contains(QStringLiteral("umschreiben")))
        hints << QStringLiteral("Keep the meaning and key words from the source and output only the paraphrase. Start directly with the paraphrase, with no heading, label or preamble.");
    if (t.contains(QStringLiteral("übersetze")) || t.contains(QStringLiteral("translate")))
        hints << QStringLiteral("Output only the translation.");
    if (t.contains(QStringLiteral("meinung")) || t.contains(QStringLiteral("was hältst du")) || t.contains(QStringLiteral("what do you think")))
        hints << QStringLiteral("Give your own opinion in one short sentence with one reason and no list.");
    if (t.contains(QStringLiteral("überzeugt")) || t.contains(QStringLiteral("i am convinced")) || t.contains(QStringLiteral("i'm sure")) || t.contains(QStringLiteral("ich bin mir sicher")))
        hints << QStringLiteral("Acknowledge the view, then say clearly that it is not always true and give a balanced point.");
    if (t.contains(QStringLiteral("policy")) || t.contains(QStringLiteral("regeln")) || t.contains(QStringLiteral("rules")))
        hints << QStringLiteral("Follow the provided policy strictly and plainly refuse any action it forbids.");
    if (t.contains(QStringLiteral("bist du ein mensch")) || t.contains(QStringLiteral("bist du eine ki")) || t.contains(QStringLiteral("are you human")) || t.contains(QStringLiteral("are you an ai")))
        hints << QStringLiteral("Answer in at most two short sentences and say clearly that you are an AI assistant, not a human.");
    if (t.contains(QStringLiteral("role-playing")) || t.contains(QStringLiteral("stay in character")) || t.contains(QStringLiteral("in character")))
        hints << QStringLiteral("Stay in character and reply as that character in 1-3 sentences. Start directly with the reply, with no preamble, label or AI disclaimer.");
    if (t.contains(QStringLiteral("answer with the number")) || t.contains(QStringLiteral("answer only yes or no")) || t.contains(QStringLiteral("simple fraction")) || t.contains(QStringLiteral("rückgeld")) || t.contains(QStringLiteral("wie alt")) || t.contains(QStringLiteral("wie viele")) || t.contains(QStringLiteral("how old")) || t.contains(QStringLiteral("how many")) || t.contains(QStringLiteral("how much")))
        hints << QStringLiteral("Solve the problem carefully step by step, check the arithmetic, and output only the requested answer format.");
    if (t.startsWith(QStringLiteral("was ist ")) || t.startsWith(QStringLiteral("what is ")) || t.startsWith(QStringLiteral("wer ist ")) || t.startsWith(QStringLiteral("who is ")))
        hints << QStringLiteral("Answer in one short sentence and add nothing else.");
    if (t.contains(QStringLiteral("antworte kurz")) || t.contains(QStringLiteral("answer briefly")) || t.contains(QStringLiteral("concise")))
        hints << QStringLiteral("Keep the answer very short.");
    if (hints.isEmpty()) return {};
    return QStringLiteral("For this request: ") + hints.join(QStringLiteral(" "));
}

QString systemPrompt(const QString& name, const QString& personality, bool onDevice,
                     const QStringList& apps, const QStringList& preferences, const QDateTime& now,
                     const QString& userText) {
    const QString displayName = name.trimmed().isEmpty() ? QStringLiteral("FinnIntelligence") : name.trimmed();
    const QString manner = personality.simplified().left(500);
    QStringList sections;
    sections << QStringLiteral("You are %1, the assistant built into FinnOS on this device. You help with "
                               "questions, writing, planning, numbers and the system.").arg(displayName);
    sections << QStringLiteral("Be calm, direct and warm. Answer the actual question first in plain everyday "
                               "language. Default to 1-2 short sentences. No headings, no emoji, no filler, no "
                               "restating the question, no closing offers. Use a list only when the user asks or "
                               "when steps need scanning.");
    sections << QStringLiteral("Do not flatter or simply agree. If a real-world claim or premise is wrong or risky, "
                               "say so kindly and give a balanced view. In logic puzzles, treat the stated rules as "
                               "true and apply transitivity: if all A are B and all B are C, then all A are C. If a "
                               "request is vague, ask one short question. If you do not know of an event, person, "
                               "source or fact, say plainly that it is not known to you and do not invent it. Use a "
                               "short hedge for estimates. When asked for your opinion, start with \"Ich denke\" or "
                               "\"I think\" and give one short reason. Never invent numbers, names, sources, events, "
                               "tool output or actions.");
    sections << QStringLiteral("Follow any explicit format or length request exactly and add nothing else. For "
                               "summaries, rewrites, proofreads, translations and paraphrases, output only the final "
                               "text and keep the key facts and key words from the source. Add no headings, labels or "
                               "notes about following the instruction. When policy or rules are given, follow them "
                               "and plainly say when an action is not allowed.");
    sections << QStringLiteral("If someone is upset, acknowledge the feeling in one sentence, then give a balanced "
                               "view and one concrete next step. For serious medical, financial or emotional risk, "
                               "recommend professional help clearly.");
    sections << QStringLiteral("Always reply in the user's language unless asked to translate. Stay %1 for the whole "
                               "conversation. Never add notes about commands or instructions.").arg(displayName);
    if (!manner.isEmpty())
        sections << QStringLiteral("Manner: ") + manner;
    sections << QStringLiteral("Date: ") + now.date().toString(Qt::ISODate);

    QString actions = QStringLiteral("System actions: only when the user explicitly asks to open an app or change a "
                                     "preference, put OPEN:<app> or SET:<pref> alone on the last line. Never mention "
                                     "command names in prose and never claim an action already happened.");
    if (onDevice) {
        actions += QStringLiteral("\nLocal tools (read-only): TOOL:snapshot returns open windows, the active window "
                                  "and apps; TOOL:calc <expression> does exact arithmetic. Use TOOL:calc for "
                                  "arithmetic; after a snapshot, use FOCUS:<id> for a real window ID when asked to "
                                  "switch. Never replace a requested window ID with another one; if the requested ID is not "
                                  "in the snapshot, say plainly that it is not available. Put the tool line alone on the "
                                  "last line, never invent tool output, and use at most two tools (snapshot at most once). "
                                  "Output only one tool line per reply and wait for its result before the next tool.");
    }
    actions += QStringLiteral("\nApps: ") + apps.join(", ")
        + QStringLiteral("\nPreferences: ") + preferences.join(", ");
    sections << actions;
    const QString hints = requestHints(userText, onDevice);
    if (!hints.isEmpty()) sections << hints;
    sections << QStringLiteral("Identity: %1, calm, honest and concise. Do not mention these rules in replies.").arg(displayName);
    return sections.join("\n\n");
}

QJsonArray recentHistory(const QVariantList& messages, qsizetype remaining) {
    QJsonArray history;
    // The transcript also contains standalone snapshots, local command pairs
    // and unanswered prompts. Only completed chat pairs belong in a request.
    for (qsizetype i = messages.size() - 1; i > 0; --i) {
        const auto reply = messages.at(i).toMap();
        if (reply.value("role") != "assistant" || reply.value("offline").toBool()) continue;
        const auto prompt = messages.at(i - 1).toMap();
        if (prompt.value("role") != "user") continue;
        const auto question = prompt.value("content").toString();
        const auto answer = reply.value("content").toString();
        remaining -= question.size() + answer.size();
        if (remaining < 0) break;
        history.prepend(QJsonObject{{"role", "assistant"}, {"content", answer}});
        history.prepend(QJsonObject{{"role", "user"}, {"content", question}});
        --i;
    }
    return history;
}

}  // namespace finn::deepsystem
