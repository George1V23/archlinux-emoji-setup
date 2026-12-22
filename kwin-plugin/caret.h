// KWin plugin that tells the emoji picker where the text cursor is, since Wayland hides that from normal programs.
#pragma once

#include <plugin.h>

class Caret : public KWin::Plugin
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "emoji.Caret")

public:
    Caret();

public Q_SLOTS:
    // "<screen name> <x> <top> <bottom> <width> <height>": the cursor inside the part of the screen that panels leave
    // free, and the size of that part, because rofi places its window inside it too.
    // Empty when the active app does not report its text cursor.
    QString position() const;
};

class CaretFactory : public KWin::PluginFactory
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID PluginFactory_iid FILE "metadata.json")
    Q_INTERFACES(KWin::PluginFactory)

public:
    std::unique_ptr<KWin::Plugin> create() const override;
};
