#!/usr/bin/python3
"""Usage: tests/test-guard.py            simulated failures, runs on any computer
       sudo tests/test-guard.py live  on the tablet: unloads and loads the Wi-Fi driver once, offline for about a minute

Runs the loop of miix-wifi-guard with a simulated Wi-Fi that stays broken until one certain step repairs it.
"""
import os
import sys
import time

here = os.path.dirname(os.path.abspath(__file__))
source = open(os.path.join(here, '..', 'miix-wifi-guard')).read().split("\nif sys.argv[1:] == ['watch']")[0]


class Done(Exception):
    pass


def simulate(repair, chip=True, load_fails=0, wifi=True):
    """Returns the steps the guard took until the Wi-Fi was repaired, or during 80 rounds."""
    g = {'__name__': 'guard'}
    exec(source, g)
    w = {'ok': False, 'loaded': chip, 'rounds': 0, 'fails': load_fails}
    steps = []

    def run(*cmd):
        line = ' '.join(cmd)
        step = None
        if line == 'nmcli -g WIFI radio':
            w['rounds'] += 1
            if w['ok'] or w['rounds'] > 80:
                raise Done
            return 'enabled' if wifi else 'disabled'
        if 'GENERAL.STATE' in line:
            return '30 (disconnected)'
        if line.startswith('systemctl restart'):
            step = 'services'
        elif line.startswith('rmmod'):
            step, w['loaded'] = 'unload', False
        elif line.startswith('modprobe'):
            step = 'load'
            if w['fails']:
                w['fails'] -= 1
            else:
                w['loaded'] = True
        elif 'connect' in line or 'up' in cmd:
            step = 'connect'
        if step:
            steps.append(step)
            if step == repair and (w['loaded'] or not chip):
                w['ok'] = True
        return ''

    class Path:
        isdir = staticmethod(lambda p: w['loaded'])

    class Os:
        path = Path

    class Clock:
        sleep = staticmethod(lambda s: None)

    g.update(run=run, os=Os, time=Clock, print=lambda *a, **k: None, router=lambda d: None,
             device=lambda: 'wlan0' if w['loaded'] or not chip else None)
    try:
        g['watch']()
    except Done:
        pass
    return steps, w


def check(name, good):
    print(('ok      ' if good else 'WRONG   ') + name)
    return good


def simulated():
    results = []
    steps, w = simulate('connect')
    results.append(check('one reconnect is enough: nothing else happens', steps == ['connect']))
    steps, w = simulate('services')
    results.append(check('services are restarted, driver stays', w['ok'] and 'unload' not in steps))
    steps, w = simulate('load')
    results.append(check('stuck driver: loaded anew after the services', w['ok'] and steps.count('load') == 1 and steps.index('services') < steps.index('unload')))
    steps, w = simulate('load', load_fails=1)
    results.append(check('loading fails once: tried again later', w['ok'] and steps.count('load') == 2))
    steps, w = simulate(None)
    results.append(check('router switched off: driver loaded anew at most every 30 attempts', 1 < steps.count('load') <= 3))
    steps, w = simulate(None, chip=False)
    results.append(check('other Wi-Fi chip: driver never touched', 'load' not in steps and 'unload' not in steps))
    steps, w = simulate(None, wifi=False)
    results.append(check('Wi-Fi switched off: nothing happens', steps == []))
    sys.exit(not all(results))


def live():
    """The first five failures are simulated. The reload and everything after it are not."""
    g = {'__name__': 'guard'}
    exec(source, g)
    run, router, sleep = g['run'], g['router'], time.sleep
    state = {'reloaded': 0, 'failures': 0}
    start = time.monotonic()

    def test_router(dev):
        if not state['reloaded']:
            state['failures'] += 1
            return None
        address = router(dev)
        if address:
            print(f'router answers {time.monotonic() - state["reloaded"]:.0f} s after the reload', flush=True)
            raise Done
        return address

    def test_run(*cmd):
        if not state['reloaded'] and (cmd[0] == 'systemctl' or 'up' in cmd or 'connect' in cmd):
            return ''
        if cmd[0] in ('rmmod', 'modprobe'):
            print(f'{time.monotonic() - start:.0f} s: {" ".join(cmd)}', flush=True)
        answer = run(*cmd)
        if cmd == ('modprobe', g['DRIVER']):
            state['reloaded'] = time.monotonic()
        return answer

    class Clock:
        monotonic = staticmethod(time.monotonic)
        sleep = staticmethod(lambda s: sleep(s if state['failures'] == 6 else 0.1))

    g.update(run=test_run, router=test_router, time=Clock)
    try:
        g['watch']()
    except Done:
        print('ok: connected after the driver was loaded anew')


live() if sys.argv[1:] == ['live'] else simulated()
