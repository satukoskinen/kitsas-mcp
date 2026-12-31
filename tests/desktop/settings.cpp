#include <QSettings>
#include <QJsonDocument>
#include <QJsonArray>
#include <cstdio>

int main()
{
    QSettings settings("Kitsas oy", "Kitsas");
    QJsonArray paths;
    for (const auto &item: settings.value("ViimeTiedostot").toList())
        paths.append(item.toMap().value("polku").toString());
    puts(QJsonDocument(paths).toJson(QJsonDocument::Compact).constData());
    return settings.status() != QSettings::NoError;
}
