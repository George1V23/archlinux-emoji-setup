#!/usr/bin/python
# Upstream sets disableGKeysInterface = 0 for the G910 Orion Spark (c32b) and uses it as a bool,
# so the "turn off G-keys-as-F-keys" packet is never sent. Force it on, then run the normal daemon.
from g910_gkeys.data_mappers import supported_devices as sd
sd.LogitechG910OrionSpark.disableGKeysInterface = 1
from g910_gkeys.g910_gkeys import main
main()
