#include "agent.hpp"
#include <QCoreApplication>
#include <QDateTime>
#include <QDir>
#include <QElapsedTimer>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QSettings>
#include <QTemporaryDir>
#include <QThread>

struct Options {
    QString suite, out, endpoint, model, mcp, label, filter;
};

static Options parse(const QStringList& args) {
    Options o;
    for (int i = 1; i + 1 < args.size(); ++i) {
        const QString key = args.at(i);
        const QString val = args.at(i + 1);
        if (key == "--suite") { o.suite = val; ++i; }
        else if (key == "--out") { o.out = val; ++i; }
        else if (key == "--endpoint") { o.endpoint = val; ++i; }
        else if (key == "--model") { o.model = val; ++i; }
        else if (key == "--mcp") { o.mcp = val; ++i; }
        else if (key == "--label") { o.label = val; ++i; }
        else if (key == "--filter") { o.filter = val; ++i; }
    }
    return o;
}

static bool waitIdle(Agent& agent, int timeoutMs) {
    QElapsedTimer timer;
    timer.start();
    QCoreApplication::processEvents(QEventLoop::AllEvents, 50);
    while (agent.property("busy").toBool() && timer.elapsed() < timeoutMs) {
        QCoreApplication::processEvents(QEventLoop::AllEvents, 50);
        QThread::msleep(5);
    }
    QCoreApplication::processEvents(QEventLoop::AllEvents, 50);
    if (agent.property("busy").toBool()) {
        QMetaObject::invokeMethod(&agent, "stop", Qt::DirectConnection);
        QCoreApplication::processEvents(QEventLoop::AllEvents, 100);
        return false;
    }
    return true;
}

static QJsonArray readMcpLog(const QString& path) {
    QJsonArray calls;
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly)) return calls;
    while (!file.atEnd()) {
        const auto line = file.readLine().trimmed();
        if (line.isEmpty()) continue;
        const auto parsed = QJsonDocument::fromJson(line);
        if (parsed.isObject()) calls.append(parsed.object());
        else calls.append(QString::fromUtf8(line));
    }
    return calls;
}

int main(int argc, char** argv) {
    QCoreApplication app(argc, argv);
    const Options opt = parse(QCoreApplication::arguments());
    if (opt.suite.isEmpty() || opt.out.isEmpty() || opt.endpoint.isEmpty() || opt.model.isEmpty()) {
        fprintf(stderr, "usage: bench_runner --suite FILE --out FILE --endpoint URL --model ID "
                        "--mcp PATH --label NAME [--filter id,id]\n");
        return 2;
    }

    // Keep each version's defaults from code, without touching the real user settings.
    QTemporaryDir settingsDir;
    QSettings::setDefaultFormat(QSettings::IniFormat);
    QSettings::setPath(QSettings::IniFormat, QSettings::UserScope, settingsDir.path());
    QSettings::setPath(QSettings::NativeFormat, QSettings::UserScope, settingsDir.path());

    QFile suiteFile(opt.suite);
    if (!suiteFile.open(QIODevice::ReadOnly)) {
        fprintf(stderr, "cannot open suite\n");
        return 2;
    }
    const auto suite = QJsonDocument::fromJson(suiteFile.readAll()).object();
    const auto tests = suite["tests"].toArray();
    const QString mcpLog = QStringLiteral("/tmp/deepsys-mcp-fixture.log");
    qputenv("BENCH_MCP_LOG", mcpLog.toUtf8());
    const QStringList filters = opt.filter.isEmpty() ? QStringList{} : opt.filter.split(',', Qt::SkipEmptyParts);

    QJsonObject output;
    output["label"] = opt.label;
    output["endpoint"] = opt.endpoint;
    output["model"] = opt.model;
    output["started"] = QDateTime::currentDateTimeUtc().toString(Qt::ISODate);
    bool metaCaptured = false;
    QJsonArray results;

    for (const auto& testValue : tests) {
        const auto test = testValue.toObject();
        const QString id = test["id"].toString();
        if (!filters.isEmpty() && !filters.contains(id)) continue;
        QFile::remove(mcpLog);
        Agent agent(opt.mcp);
        if (!metaCaptured) {
            output["name"] = agent.property("name").toString();
            output["personality"] = agent.property("personality").toString();
            metaCaptured = true;
        }
        agent.setProperty("endpoint", opt.endpoint);
        agent.setProperty("model", opt.model);
        agent.clear();

        QJsonObject result;
        result["id"] = id;
        result["category"] = test["category"].toString();
        result["title"] = test["title"].toString();
        if (test.contains("source")) result["source"] = test["source"];
        if (test.contains("eval")) result["eval"] = test["eval"];
        QJsonArray turnsOut;
        qint64 totalMs = 0;
        for (const auto& turnValue : test["turns"].toArray()) {
            const auto turn = turnValue.toObject();
            const QString kind = turn["kind"].toString("send");
            const QString text = turn["text"].toString();
            const QString action = turn["action"].toString();
            const auto before = agent.property("messages").toList();
            QElapsedTimer timer;
            timer.start();
            if (kind == "act") {
                QMetaObject::invokeMethod(&agent, "act", Qt::DirectConnection,
                                          Q_ARG(QString, action), Q_ARG(QString, text));
            } else if (kind == "change") {
                QMetaObject::invokeMethod(&agent, "change", Qt::DirectConnection,
                                          Q_ARG(QString, action), Q_ARG(QString, text));
            } else {
                QMetaObject::invokeMethod(&agent, "send", Qt::DirectConnection, Q_ARG(QString, text));
            }
            const bool ok = waitIdle(agent, 120000);
            const qint64 elapsed = timer.elapsed();
            totalMs += elapsed;
            const auto after = agent.property("messages").toList();
            const auto newRows = after.mid(before.size());
            QJsonArray rows;
            for (const auto& row : newRows) rows.append(QJsonObject::fromVariantMap(row.toMap()));
            QJsonObject tr;
            tr["kind"] = kind;
            tr["text"] = text;
            if (kind != "send") tr["action"] = action;
            tr["elapsed_ms"] = elapsed;
            tr["timed_out"] = !ok;
            tr["status"] = agent.property("status").toString();
            tr["rows"] = rows;
            turnsOut.append(tr);
        }
        result["turns"] = turnsOut;
        result["mcp_calls"] = readMcpLog(mcpLog);
        result["total_elapsed_ms"] = totalMs;
        results.append(result);
        fprintf(stderr, "[%s] %s %lldms\n", opt.label.toUtf8().constData(),
                id.toUtf8().constData(), static_cast<long long>(totalMs));
        fflush(stderr);
    }
    output["results"] = results;

    QFile outFile(opt.out);
    if (!outFile.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        fprintf(stderr, "cannot write output\n");
        return 2;
    }
    outFile.write(QJsonDocument(output).toJson(QJsonDocument::Indented));
    outFile.close();
    return 0;
}
