#pragma once
#include <QDateTime>
#include <QJsonArray>
#include <QSet>
#include <QString>
#include <QStringList>
#include <QVariant>

namespace finn::deepsystem {

// One parsed model reply. Directives live on their own trailing lines so a
// small local model needs no JSON or native tool-call support.
struct Reply {
    QString content;
    QString action;
    QString preference;
    int focusId = 0;
    QString tool;
    QString toolArg;
    bool hasCommand() const { return !action.isEmpty() || !preference.isEmpty() || focusId > 0; }
};

QString cleanThinking(const QString& raw);
QString streamPreview(const QString& raw);
Reply parseReply(const QString& raw, const QStringList& apps, const QStringList& preferences,
                 const QSet<int>& windows);
QString systemPrompt(const QString& name, const QString& personality, bool onDevice,
                     const QStringList& apps, const QStringList& preferences, const QDateTime& now,
                     const QString& userText = QString());
QJsonArray recentHistory(const QVariantList& messages, qsizetype remaining);

}  // namespace finn::deepsystem
