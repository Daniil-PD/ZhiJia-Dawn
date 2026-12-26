"""Build a static ESP32-C3 installer. Only publish outputs/site."""
import hashlib
import io
import json
import shutil
import tarfile
import urllib.request
import zipfile
from pathlib import Path

from littlefs import LittleFS, UserContext
from deploy_reliable import ROOT, build

SITE = ROOT / 'outputs/site'
VFS = 0x200000
MARK = b'!' * 32
CONFIG = dict(block_size=4096, block_count=512, disk_version=0x20000)


def verified(name, url, digest):
    cache = ROOT / 'work' / name
    if cache.exists():
        data = cache.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=90) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Unexpected SHA-256: ' + name)
    return data


def filesystem(folder, files):
    fs = LittleFS(**CONFIG)
    fs.mkdir(folder)
    contents = {('main.py' if k == 'main.py' else folder + '/' + k): v
                for k, v in files.items()}
    # A non-inline file has a standalone data block (outside metadata CRCs).
    contents['setup.dat'] = MARK.ljust(1024)
    for name, data in contents.items():
        with fs.open(name, 'wb') as f:
            f.write(data)
    fs.unmount()
    raw = bytes(fs.context.buffer)
    offset = raw.index(MARK.ljust(1024))
    if offset % 4096 or raw.count(MARK) != 1:
        raise ValueError('Unexpected LittleFS layout')
    # Simulate browser personalization, then remount without auto-format.
    check = bytearray(raw)
    check[offset:offset+32] = b'0123456789ab'.ljust(32)
    test = LittleFS(context=UserContext(buffer=check), mount=False, **CONFIG)
    test.mount()
    contents['setup.dat'] = b'0123456789ab'.ljust(1024)
    for name, data in contents.items():
        with test.open(name, 'rb') as f:
            if f.read() != data:
                raise ValueError(name)
    return raw, offset


def main():
    folder, files = build()
    runtime = verified('official.bin',
        'https://micropython.org/resources/firmware/ESP32_GENERIC_C3-20250415-v1.25.0.bin',
        '4dd82c4bc8b90d4a8f303eedc1bf2b87ace1827daad3a855c6ce3209482f46f3')
    tools = verified('web.tgz',
        'https://registry.npmjs.org/esp-web-tools/-/esp-web-tools-10.5.2.tgz',
        '35681b4f1910a95f51a592ad9701f059ff60d2902ad94df9e1ad7ee59ab6b7ca')
    raw, offset = filesystem(folder, files)
    image = runtime.ljust(VFS, b'\xff') + raw
    SITE.mkdir(parents=True, exist_ok=True)
    public = ['index.html', 'install.js', 'MicroPython-LICENSE.txt',
              'Start.cmd', 'Start.command', 'start.py']
    for name in public:
        shutil.copy2(ROOT / 'installer' / name, SITE / name)
    lib = SITE / 'vendor'
    lib.mkdir(exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(tools)) as archive:
        for member in archive:
            path = Path(member.name)
            if member.isfile() and (member.name == 'package/LICENSE' or
                    (str(path.parent) == 'package/dist/web' and path.suffix == '.js')):
                public.append('vendor/' + path.name)
                (lib / path.name).write_bytes(archive.extractfile(member).read())
    (SITE / 'factory.bin').write_bytes(image)
    (SITE / 'image.json').write_text(json.dumps(dict(
        version=folder[3:], offset=VFS+offset, sha256=hashlib.sha256(image).hexdigest())))
    public.extend(['factory.bin', 'image.json'])
    bundle = SITE.parent / 'ZhiJia-Dawn-installer.zip'
    with zipfile.ZipFile(bundle, 'w', compression=zipfile.ZIP_DEFLATED) as out:
        for name in sorted(public):
            out.write(SITE / name, name)
    print(bundle)


if __name__ == '__main__':
    main()
