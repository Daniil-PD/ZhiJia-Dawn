# Troubleshooting / Решение проблем

| Symptom | What to try | Что проверить |
|---|---|---|
| No USB port | Use a data cable, close serial monitors, try desktop Chrome or Edge on HTTPS or localhost. | Смените кабель, закройте монитор порта, откройте HTTPS или localhost в Chrome или Edge. |
| Cannot flash | Hold BOOT, tap RESET and release BOOT. Retry and press RESET after completion. | Удерживая BOOT, нажмите RESET. Отпустите BOOT и повторите запись. После установки нажмите RESET. |
| No hotspot | Wait 15 seconds. A saved home connection disables the hotspot after two minutes. Check the router client list. | Подождите 15 секунд. После двух минут в домашней сети найдите плату в списке клиентов роутера. |
| Dashboard unavailable | Stay connected despite the no-internet warning. Use http://192.168.4.1/ on the board network. | Останьтесь в сети платы без интернета. Откройте http://192.168.4.1/ без HTTPS. |
| No light response | Save a profile, switch the lamp off and on, then immediately press Pair. Try v2, v1, v0 in order. | Сохраните профиль, выключите и включите лампу, сразу нажмите «Привязать». Проверьте v2, v1, v0. |
| Wrong time | Sync the clock, check UTC offset and save. Offline clocks need syncing after power loss. | Сверьте часы, проверьте смещение UTC и сохраните расписание. После потери питания без интернета повторите синхронизацию. |
| Forgotten password | Reinstall to erase settings. | Повторите установку со стиранием данных. |

GPIO8 flashes indicate router disconnection (2), weak Wi-Fi (3), web server failure (4), clock or NTP error (5), storage, scheduler, memory or watchdog problems (6), and Bluetooth or power errors (7). [Подробнее о светодиоде](../README.ru.md#диагностика-по-синему-светодиоду-gpio8).
