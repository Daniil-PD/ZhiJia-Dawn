# Install ZhiJia Dawn

[Open the installer](https://daniil-pd.github.io/ZhiJia-Dawn/) in desktop Chrome or Edge. For a local copy, follow the steps below. On GitHub, open **Actions → Firmware and installer**, select a successful run and download **zhijia-dawn-installer**. Extract the archive. With Python 3 installed, double-click **Start.command** on macOS or **Start.cmd** on Windows. Keep the server window open until the install finishes. If the launcher is unavailable, run the following command inside the extracted folder.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

With this command, open [the local installer](http://127.0.0.1:8000/) in desktop Chrome or Edge. On a hosted HTTPS deployment, skip the local server. Opening the HTML file directly does not work.

![Installer before erasure consent](images/installer.png)

**Back up first.** This installer writes all 4 MB, including the filesystem. Use only a compatible, unprotected ESP32-C3. Enter a unique 12–32 character alphanumeric password and keep a copy. The browser checks the image digest and inserts the password locally. Never flash the unpersonalized factory.bin directly. The board rejects its placeholder.

Confirm erasure, select the serial port, choose Install and wait for completion. Press RESET and follow the [first run guide](../README.md#first-run). Reinstalling resets settings and passwords. It does not remove a remote from a lamp. Use Unpair before disposal.

<a id="ru"></a>
## Установка на русском

[Откройте установщик](https://daniil-pd.github.io/ZhiJia-Dawn/) в Chrome или Edge на компьютере. Для локального запуска скачайте архив **zhijia-dawn-installer** из успешной сборки в **Actions → Firmware and installer**, распакуйте его и запустите **Start.command** на macOS или **Start.cmd** на Windows. Требуется Python 3. Оставьте окно сервера открытым до завершения установки. Если запуск недоступен, выполните команду выше в распакованной папке. При ручном запуске откройте [локальную страницу](http://127.0.0.1:8000/). Если архив ещё не создан, соберите его из исходников по инструкции ниже.

Выберите «Русский». Используйте только ESP32-C3 с 4 МБ памяти без защиты записи. Прошивка стирает все данные. Пароль добавляется в образ локально. Файл factory.bin без пароля самостоятельно не запускается. После установки следуйте [инструкции](../README.ru.md). Повторная установка сбрасывает пароль и настройки, но сама лампа помнит пульт. При необходимости сначала отвяжите его через панель.

## Build from source / Сборка из исходников

From the repository root with Python 3.11+ on macOS or Linux, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build_installer.py
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory outputs/site
```

The build downloads the pinned MicroPython 1.25.0 runtime and ESP Web Tools 10.5.2, checks their SHA-256 digests, compiles the modules and verifies a personalized LittleFS image by remounting it. Only serve `outputs/site/`. Never serve the repository root.

For GitHub Pages, choose **Settings → Pages → GitHub Actions**, then run **Firmware and installer** manually on main with **Deploy installer to GitHub Pages** selected. The deployment job reports the URL. Pushes and pull requests only build and test.

## Update without erasing / Обновление с сохранением настроек

For the supported macOS USB workflow, use an existing installation with MicroPython 1.25.0. Back up your board and close serial monitors. Record the 12 hexadecimal characters from `import machine; print(machine.unique_id().hex())` in the board's REPL in local `board-id.txt`. Connect one board. The upload checks its ID, verifies file digests and replaces main.py last. Leave setup.dat or legacy key.py in place. USB interrupts the scheduler. Reboot after any attempt.

```sh
.venv/bin/python deploy_reliable.py --upload
.venv/bin/python reboot.py
```

[Подробная инструкция для macOS](../README.ru.md#загрузка-на-esp32-c3)

## Tests

```sh
for f in alarm/test*.py test_light.py; do .venv/bin/python -B "$f" || exit 1; done
.venv/bin/python -m pip install playwright
.venv/bin/python test_browser.py
```

The browser smoke test requires desktop Chrome and a built installer. It uses simulated telemetry and never requests a serial port.
