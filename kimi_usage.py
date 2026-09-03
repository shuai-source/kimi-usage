# -*- coding: utf-8 -*-
"""查询 Kimi for Coding（Kimi Code）套餐用量。

Key 获取顺序：
  1. 环境变量 KIMI_API_KEY
  2. ZCode 配置文件 %USERPROFILE%\\.zcode\\v2\\config.json 中的 sk-kimi- key

用法:
  python kimi_usage.py          # 友好面板
  python kimi_usage.py --json   # 原始 JSON
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone, timedelta

URL = 'https://api.kimi.com/coding/v1/usages'
TZ = timezone(timedelta(hours=8))  # 按北京时间显示重置时间


def get_key():
    key = os.environ.get('KIMI_API_KEY')
    if key:
        return key
    cfg = os.path.join(os.environ.get('USERPROFILE', ''), '.zcode', 'v2', 'config.json')
    if os.path.exists(cfg):
        m = re.search(r'sk-kimi-[A-Za-z0-9]+', open(cfg, encoding='utf-8').read())
        if m:
            return m.group(0)
    sys.exit('找不到 Kimi API Key：请设置环境变量 KIMI_API_KEY（格式 sk-kimi-xxx）')


def fetch():
    req = urllib.request.Request(URL, headers={
        'Authorization': 'Bearer ' + get_key(),
        'User-Agent': 'KimiCLI/1.6',  # 不带此 UA 时接口会 404
    })
    return json.loads(urllib.request.urlopen(req, timeout=15).read().decode('utf-8'))


def fmt_reset(s):
    if not s:
        return '-'
    t = datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(TZ)
    left = t - datetime.now(timezone.utc)
    h, m = int(left.total_seconds() // 3600), int(left.total_seconds() % 3600 // 60)
    rel = ('%d小时%d分后' % (h, m)) if left.total_seconds() > 0 else '已到期/待刷新'
    return '%s（%s）' % (t.strftime('%m-%d %H:%M'), rel)


def bar(used, limit, width=20):
    pct = used / limit if limit else 0
    filled = round(pct * width)
    icon = '🟢' if pct < 0.6 else ('🟡' if pct < 0.9 else '🔴')
    return '%s %s %5.1f%%' % (icon, '█' * filled + '░' * (width - filled), pct * 100)


def show(data):
    u = data.get('usage', {})
    print('Kimi for Coding 用量  （会员等级: %s）' % data.get('user', {}).get('membership', {}).get('level', '?'))
    print('=' * 52)
    print('周配额   %s  已用 %s / %s，剩 %s' % (
        bar(float(u.get('used', 0)), float(u.get('limit', 0)) or 1),
        u.get('used', '?'), u.get('limit', '?'), u.get('remaining', '?')))
    print('         重置于 %s' % fmt_reset(u.get('resetTime')))
    for lim in data.get('limits', []):
        w = lim.get('window', {})
        dur = w.get('duration', 0)
        unit = {'TIME_UNIT_MINUTE': 60, 'TIME_UNIT_HOUR': 3600, 'TIME_UNIT_DAY': 86400}.get(w.get('timeUnit'), 60)
        hours = dur * unit / 3600
        d = lim.get('detail', {})
        print('%-4s窗口 %s  已用 %s / %s' % (
            ('%g分钟' % (dur if unit == 60 else dur * unit // 60)) if hours < 1 else '%g小时' % hours,
            bar(float(d.get('used', 0)), float(d.get('limit', 0)) or 1),
            d.get('used', '?'), d.get('limit', '?')))
        print('         重置于 %s' % fmt_reset(d.get('resetTime')))
    if data.get('limited'):
        print()
        print('⚠ 当前处于限流状态（窗口额度用尽），等待重置或购买加油包。')


if __name__ == '__main__':
    print('正在查询 Kimi 用量，请稍候（约需几秒）...')
    data = fetch()
    if '--json' in sys.argv:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        show(data)
