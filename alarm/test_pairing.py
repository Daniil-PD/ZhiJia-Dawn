"""Decode pair/unpair frames and exercise the scheduler without real BLE."""
import asyncio
import os
import sys
import time
from contextlib import chdir
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

import storage
from radio import packet, whiten, checksum

for version in range(3):
    for command, op in [('pair', 0xA2), ('unpair', 0xA3)]:
        frame = packet(version, command, 0, 27, None, 0x123456, 9)
        assert len(frame) == frame[3] + 4 <= 31
        if version == 0:
            raw = whiten(whiten(frame[8:], 55), 127)
            assert checksum(raw[:-2]) == raw
            assert raw[7] ^ 27 == (0xB4 if command == 'pair' else 0xB0)
            assert raw[5] ^ 27 == 9 and raw[3] ^ 27 == 0x12
        else:
            if version == 1:
                raw = whiten(frame[8:], 55)
                assert checksum(raw[:-2]) == raw
                tx = raw[4:]
            else:
                tx = whiten(whiten(frame[7:], 111)[:22], 211)
            z = [v ^ tx[16] for v in tx[:16]]
            assert (z[9], z[6], z[2], z[2]^z[12], z[9]^z[15]) == (op,9,18,52,86)

assert storage.profile([0,255]) == [0,255]
for value in [[True,1],[3,1],[2,0],[1,128],[0,False],{}]:
    try: storage.profile(value)
    except ValueError: pass
    else: raise AssertionError(value)


async def check():
    import service as s
    s.status = lambda: {}
    s.uptime = lambda: 10
    calls = []
    async def tx(*args):
        calls.append(args)
    s.transmit = tx
    params = dict(version=0,group=7)
    s.action('/profile',params)
    assert storage.load('profile',None) == [0,7]
    s.action('/pair',params)
    try: s.action('/unpair',params)
    except ValueError: pass
    else: raise AssertionError('concurrent pairing')
    await s.step()
    assert s.pair_state == 'sent' and calls == [('pair',0,1200)]
    s.action('/unpair',params)
    await s.step()
    await s.apply(30,40)
    assert [v[0] for v in calls] == ['pair','unpair','dim','temp']
    assert s.remote == 0x123456 and s.suffix == '3456'


if __name__ == '__main__':
    machine = MagicMock()
    machine.unique_id.return_value = bytes.fromhex('abcdef123456')
    with TemporaryDirectory() as tmp, chdir(tmp), patch.dict(sys.modules, machine=machine, esp32=MagicMock(), key=None), patch.object(time,'ticks_ms',lambda:0,create=True), patch.object(os,'sync',lambda:None,create=True):
        with open('setup.dat','wb') as f:
            f.write(b'ExampleOnly1'.ljust(1024))
        asyncio.run(check())
    print('Pairing OK')
