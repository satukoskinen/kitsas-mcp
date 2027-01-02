#include <QCommandLineParser>
#include <QCoreApplication>
#include <QTextStream>

int main(int argc, char **argv)
{
    QCoreApplication app(argc, argv);
    app.setApplicationName("kitsas-cli");
    app.setApplicationVersion("0.1.0-dev");

    QCommandLineParser parser;
    parser.addHelpOption();
    parser.addVersionOption();
    const auto args = app.arguments();
    if (!parser.parse(args)) {
        QTextStream(stderr) << parser.errorText() << Qt::endl;
        return 2;
    }
    if (args.size() != 2 || parser.optionNames().size() != 1) {
        QTextStream(stderr) << "Usage: kitsas-cli --help | --version" << Qt::endl;
        return 2;
    }

    if (parser.isSet("version"))
        parser.showVersion();
    parser.showHelp();
}
