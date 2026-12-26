# Compatibility / Совместимость

| Device or protocol | Support | Проверка |
|---|---|---|
| ESP32-C3, 4 MB, GPIO8 LED | Target for the web installer | Нужен тест чистой установки |
| ESP32, S2, S3, C6 | No installer image | Не поддерживаются |
| Zhi Jia v2 | Default, groups 1–127, combined white channels | Первый вариант для проверки, привязка требует теста на лампе |
| Zhi Jia v1 | Experimental, groups 1–127, combined white channels | Проверены пакеты, нужна реальная лампа |
| Zhi Jia v0 | Experimental, groups 1–255, separate brightness and tone commands | Возможны видимые ступени при переходах |
| Wi-Fi-only, Zigbee or other BLE protocols | Unsupported | Нужен именно протокол Zhi Jia |

The radio uses one saved profile at a time. Multiple lamps can share a group. A BLE logo alone does not establish compatibility. The installer uses a board-derived remote ID. USB upgrades with a legacy key.py keep the original remote ID. A new board typically needs pairing again.

Профиль один для всей платы. Несколько ламп одной группы могут реагировать одновременно. Обесточьте остальные лампы перед привязкой. Привязка или отвязка иногда сбрасывает другие пульты. Изменение профиля не удаляет привязку старой группы.

When reporting a test, include the lamp and driver model, board type, protocol, group, pairing result and which controls worked. Do not include passwords, network names or board IDs.
