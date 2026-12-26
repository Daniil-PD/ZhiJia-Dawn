# ZhiJia Dawn

[Русская инструкция](README.ru.md) · [Installation](docs/installation.md) · [Compatibility](docs/compatibility.md) · [Troubleshooting](docs/troubleshooting.md)

Wake up to a gradual sunrise from a Zhi Jia BLE ceiling light. An ESP32-C3 runs the schedule and serves the controls directly to your phone. No cloud account, app or home automation server is required.

**Beta.** The new installer and pairing flow have been tested in software. A complete installation on a blank board and pairing with physical lamps still need verification. Keep a backup alarm until you have tested your setup.

![English dashboard with simulated telemetry](docs/images/panel-en.png)

## What you need

- An ESP32-C3 with 4 MB flash, a USB data cable and reliable USB power.
- A compatible Zhi Jia BLE lamp with a wall switch. Start with protocol v2.
- Desktop Chrome or Edge for installation. Any recent phone browser can open the dashboard.

[**Open the web installer →**](https://daniil-pd.github.io/ZhiJia-Dawn/)

## First run

1. Open the [web installer](https://daniil-pd.github.io/ZhiJia-Dawn/). Back up the board first. Installation **erases all flash contents**. Choose a password, select the USB port and confirm Install.
2. Reset the board, join `ZhiJia-XXXX` and open [192.168.4.1](http://192.168.4.1/). Use the same password to sign in.
3. Open **Pair a lamp**. Save the protocol and group, isolate other lamps, switch the target on at the wall and press **Pair** immediately. Test On and Off. The lamp does not acknowledge commands.
4. Check the time zone, choose weekdays, start and wake-up times, enable sunrise and save. Leave the wall switch on. Test a short transition before relying on the alarm.

The board can run offline. After a power loss, open the dashboard to restore the clock or use 2.4 GHz Wi-Fi for automatic NTP sync. The UTC offset is fixed, so adjust it when daylight saving time changes.

## Everyday use

- Set independent sunrise and sunset schedules, brightness and warm-to-cool transitions. A sunset can end with a night light.
- Start a one-off fade for 1–180 minutes. Manual changes interrupt the current transition.
- Vacation mode replaces regular schedules with two daily lighting periods. Power saving turns Bluetooth off between commands.
- Switch between English and Russian from the header. Check temperature, Wi-Fi signal, memory and uptime under Diagnostics.

**Privacy.** Use a trusted network. The dashboard uses HTTP and remembers the code in browser storage. The board stores credentials in flash. Do not expose port 80 to the internet. Use a unique password.

## Development

The firmware lives in [alarm/](alarm/). The [installer](installer/) uses ESP Web Tools with a personalized LittleFS image. See [build, update and reset instructions](docs/installation.md) and the [changelog](CHANGELOG.md). The screenshots show simulated data.

The scheduling concept draws on [GyverLamp](https://github.com/AlexGyver/GyverLamp). Protocol reference: [BLE ADV Controller](https://github.com/aronsky/esphome-components/tree/main/components/ble_adv_controller). The installer bundles [MicroPython](installer/MicroPython-LICENSE.txt) and [ESP Web Tools](https://github.com/esphome/esp-web-tools) with their license notices.
