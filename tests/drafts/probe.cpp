// Test-only object linked to the Desktop executable inside the isolated container.
#include <QtWidgets>
#include "kirjaus/kirjauswg.h"
#include "raportti/raportinlaatija.h"
#include "model/tositeviennit.h"
#include "db/kirjanpito.h"
#include "sqlite/sqlitemodel.h"
#include "sqlite/routes/saldotroute.h"
#include "sqlite/routes/viennitroute.h"
#include "sqlite/routes/eraroute.h"
#include "alv/alvlaskelma.h"
#include "arkisto/tilinpaattaja.h"
#include "db/tilikausimodel.h"

static void probe()
{
    qInstallMessageHandler(nullptr);
    QLoggingCategory::setFilterRules("*.debug=false");
    const auto action = qgetenv("ACTION");
    const auto sample = qgetenv("SAMPLE");
    KirjausWg *form = nullptr;
    for (auto *widget : QApplication::allWidgets())
        if (auto *candidate = qobject_cast<KirjausWg *>(widget))
            form = candidate;
    bool ready = false;
    for (auto *window : QApplication::topLevelWidgets())
        if (window->windowTitle().contains("Esimerkki Osuuskunta")) ready = true;
    if (!form || !ready) {
        static int attempts = 0;
        if (++attempts > 40) {
            for (auto *window : QApplication::topLevelWidgets()) qInfo() << window << window->windowTitle();
            qFatal("Missing editor");
        }
        QTimer::singleShot(100, probe);
        return;
    }
    auto *voucher = form->tosite();
    auto *dialogs = new QTimer(qApp);
    QObject::connect(dialogs, &QTimer::timeout, [action] {
        auto *box = qobject_cast<QMessageBox *>(QApplication::activeModalWidget());
        if (!box) {
            auto *dialog = QApplication::activeModalWidget();
            if (action == "measure" && dialog && dialog->objectName() == "LukitseTilikausi")
                dialog->findChild<QPushButton *>("pushButton")->click();
            return;
        }
        qInfo() << "dialog" << box->windowTitle() << box->text();
        if (action == "delete" && box->windowTitle() == "Tositteen poistaminen")
            box->button(QMessageBox::Yes)->click();
        else if (action == "measure" && box->windowTitle() == "Tilinpäätöksen laatiminen")
            box->button(QMessageBox::Yes)->click();
        else if (action == "measure" && box->windowTitle() == "Tilikauden lukitseminen")
            box->button(QMessageBox::No)->click();
        else qFatal("Unexpected dialog");
    });
    dialogs->start(50);
    if (action == "measure") {
        for (const QString type : {"paivakirja", "paakirja"}) {
            RaporttiValinnat opts(type);
            opts.aseta(RaporttiValinnat::AlkuPvm, QDate(2027,1,1));
            opts.aseta(RaporttiValinnat::LoppuPvm, QDate(2027,1,31));
            opts.aseta(RaporttiValinnat::Kohdennuksella, -1);
            auto *report = new RaportinLaatija(qApp);
            QObject::connect(report, &RaportinLaatija::raporttiValmis, [type](const RaportinKirjoittaja &result) {
                qInfo() << "REPORT" << type << result.csv().count("Probe");
            });
            QObject::connect(report, &RaportinLaatija::tyhjaRaportti, [type] {
                qInfo() << "REPORT" << type << 0;
            });
            report->laadi(opts);
        }
        auto *db = kp()->sqlite();
        auto balance = SaldotRoute(db).get("", QUrlQuery("tili=1910&pvm=2027-01-31"));
        auto entries = ViennitRoute(db).get("", QUrlQuery("alkupvm=2027-01-01&loppupvm=2027-01-31"));
        auto items = EraRoute(db).get("", QUrlQuery("tili=1701"));
        auto *vat = new AlvLaskelma(qApp);
        QObject::connect(vat, &Raportteri::valmis, [=] {
            qInfo() << "RESULT" << qRound64(balance.toMap().value("1910").toDouble()*100)
                    << entries.toList().size() << items.toList().size()
                    << qRound64(items.toList().value(0).toMap().value("avoin").toDouble()*100)
                    << vat->maksettava().cents();
            auto *closing = new TilinPaattaja(kp()->tilikaudet()->tilikausiPaivalle(QDate(2027,1,4)), nullptr);
            closing->show();
            QTimer::singleShot(300, [closing] {
                auto *button = closing->findChild<QPushButton *>("lukitseNappi");
                qInfo() << "LOCK" << button->isEnabled();
                button->click();
                QTimer::singleShot(500, qApp, &QApplication::closeAllWindows);
            });
        });
        vat->laske(QDate(2027,1,1), QDate(2027,1,31));
        return;
    }
    if (action == "create") {
        form->tyhjenna();
        const QDate date(2027,1,4);
        voucher->asetaTyyppi(700);
        voucher->asetaPvm(date);
        voucher->asetaOtsikko("Probe");
        QList<TositeVienti> lines;
        auto add = [&](int account, qlonglong cents, int code = 0) {
            TositeVienti line;
            line.setPvm(date);
            line.setTili(account);
            line.setSelite("Probe");
            if (cents > 0) line.setDebet(cents);
            else line.setKredit(-cents);
            if (account == 1701) line.setEra(-1);
            if (code) {
                line.setAlvKoodi(code);
                line.setAlvProsentti(25.5);
            }
            lines.append(line);
        };
        if (sample == "fee") { add(8560,1260); add(1910,-1260); }
        if (sample == "vat") { add(1910,12550); add(3000,-10000,11); add(2939,-2550,111); }
        if (sample == "open") { add(1701,10000); add(3000,-10000); }
        voucher->viennit()->asetaViennit(lines);
        QFile pdf("/tmp/receipt.pdf");
        if (!pdf.open(QIODevice::ReadOnly))
            qFatal("Missing PDF");
        form->lisaaLiiteDatasta(pdf.readAll(), "receipt.pdf");
    } else {
        form->lataaTosite(2);
    }
    QObject::connect(voucher, &Tosite::talletettu, [](int id) {
        qInfo() << "Saved" << id;
        QTimer::singleShot(750, qApp, &QApplication::closeAllWindows);
    });
    QTimer::singleShot(300, [=] {
        qInfo() << action << voucher->id() << voucher->tila();
        if (action != "create" && voucher->id() != 2) qFatal("Load failed");
        if (action == "edit") voucher->asetaOtsikko("Edited");
        if (action == "delete") {
            QMetaObject::invokeMethod(form, "poistaTosite");
            QTimer::singleShot(750, qApp, &QApplication::closeAllWindows);
        } else {
            auto *button = form->findChild<QAbstractButton *>(action == "post" ? "valmisNappi" : "tallennaButton");
            if (!button || !button->isEnabled()) qFatal("Button disabled");
            button->click();
        }
    });
}

static void scheduleProbe()
{
    QTimer::singleShot(350, probe);
}
Q_COREAPP_STARTUP_FUNCTION(scheduleProbe)
