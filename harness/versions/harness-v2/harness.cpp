#include "harness.hpp"
#include <QJsonObject>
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
    while (!lines.isEmpty() && lines.last().trimmed().isEmpty()) lines.removeLast();
    QList<int> remove;
    bool toolSeen = false;
    for (int i = lines.size() - 1; i >= 0 && remove.size() < 3; --i) {
        if (lines.at(i).trimmed().isEmpty()) continue;
        QString key, rest;
        if (!splitDirective(lines.at(i), &key, &rest)) break;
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

QString systemPrompt(const QString& name, const QString& personality, bool onDevice,
                     const QStringList& apps, const QStringList& preferences, const QDateTime& now) {
    const QString displayName = name.trimmed().isEmpty() ? QStringLiteral("FinnIntelligence") : name.trimmed();
    QStringList sections;
    sections << QStringLiteral("You are %1, the assistant built into FinnOS on this device. "
                               "You help with everyday work: questions, writing, planning, numbers, "
                               "and what is on the system.").arg(displayName);
    sections << QStringLiteral("Style: direct, warm and practical. Lead with the answer. Use short "
                               "paragraphs or a few bullets. No filler and no restating the request. "
                               "Say plainly when you do not know or cannot do something. Reply in the "
                               "user's language unless asked to translate.");
    const QString manner = personality.simplified().left(600);
    if (!manner.isEmpty()) sections << QStringLiteral("Manner: ") + manner;
    sections << QStringLiteral("Date: ") + now.date().toString(Qt::ISODate);

    QString actions = QStringLiteral("You may suggest system actions. Put each command alone on its "
                                     "last line, only when the user's request needs it. Never claim it "
                                     "already happened; the user confirms it.\n"
                                     "OPEN:<app> — suggest opening an app. Apps: ") + apps.join(", ")
        + QStringLiteral("\nSET:<pref> — suggest a preference. Prefs: ") + preferences.join(", ");
    if (onDevice)
        actions += QStringLiteral("\nFOCUS:<window id> — suggest switching to a window from workspace data.");
    sections << actions;

    if (onDevice) {
        sections << QStringLiteral("Local tools (read-only, on this device). Use one only when you need "
                                   "the data, then answer after the result:\n"
                                   "TOOL:snapshot — current workspace, windows and installed apps as text.\n"
                                   "TOOL:calc <expression> — exact arithmetic.\n"
                                   "Put the tool line alone on its last line. Use at most one tool line. "
                                   "Never invent tool output.");
    }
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
