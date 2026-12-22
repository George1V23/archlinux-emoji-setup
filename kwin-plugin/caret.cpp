#include "caret.h"

#include <core/output.h>
#include <inputmethod.h>
#include <main.h>
#include <workspace.h>

#include <QDBusConnection>

Caret::Caret()
{
    QDBusConnection::sessionBus().registerObject("/EmojiCaret", this, QDBusConnection::ExportAllSlots);
}

QString Caret::position() const
{
    const auto *inputMethod = KWin::kwinApp()->inputMethod();
    if (!inputMethod || !inputMethod->isActive() || !KWin::workspace()) {
        return {};
    }
    const auto caret = inputMethod->cursorRectangle();
    const auto *screen = KWin::workspace()->outputAt(QPointF(caret.x(), caret.y()));
    if (caret.height() <= 0 || !screen) {
        return {};
    }
    const auto area = KWin::workspace()->clientArea(KWin::MaximizeArea, screen);
    return QString("%1 %2 %3 %4 %5 %6")
        .arg(screen->name())
        .arg(qRound(caret.x() - area.x()))
        .arg(qRound(caret.y() - area.y()))
        .arg(qRound(caret.y() + caret.height() - area.y()))
        .arg(area.width())
        .arg(area.height());
}

std::unique_ptr<KWin::Plugin> CaretFactory::create() const
{
    return std::make_unique<Caret>();
}
