"""Generate the second standalone page on the host to save board RAM."""
import json
import re
from pathlib import Path


def english(html):
    strings = json.loads(Path(__file__).with_name('alarm').joinpath('en.json').read_text())
    pattern = '|'.join(map(re.escape, sorted(strings, key=len, reverse=True)))
    page = re.sub(pattern, lambda m: strings[m[0]], html)
    if re.search('[А-Яа-яЁё]', page):
        raise ValueError('Missing panel translation')
    return (page.replace('lang="ru"', 'lang="en"')
            .replace('href="/en">English', 'href="/ru">Русский')
            .replace("setItem('lang','en')", "setItem('lang','ru')")
            .replace(".replace('.',',')", ""))
