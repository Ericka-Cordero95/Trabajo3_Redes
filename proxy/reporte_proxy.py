#!/usr/bin/python3
"""Resume access.log de Squid por usuario/sitio/resultado, sin URLs ni credenciales."""
import argparse
import collections
import csv
import json
import sys
from urllib.parse import unquote, urlsplit

def records(lines):
    for line in lines:
        fields = line.split()
        if len(fields) < 10:
            continue
        try:
            epoch, elapsed, client, status, size, method, url, user, hierarchy, mime = fields[:10]
            float(epoch)
            site = urlsplit(url if '://' in url else '//' + url).hostname or '-'
            code = int(status.rsplit('/', 1)[1])
            if method == '-' or code == 0 or url.startswith('error:'):
                continue  # Corte antes de que hubiera una solicitud web completa.
            denied = 'DENIED' in status or code == 407
            yield {'usuario': unquote(user), 'sitio': site,
                   'resultado': 'DENEGADO' if denied else 'PERMITIDO' if code < 400 else 'ERROR_ORIGEN_O_RED',
                   'codigo': str(code), 'bytes': int(size)}
        except (ValueError, OverflowError):
            continue

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archivo', help='/var/log/squid/access.log o - para stdin')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    source = sys.stdin if args.archivo == '-' else open(args.archivo, encoding='utf-8', errors='replace')
    total = collections.defaultdict(lambda: {'solicitudes': 0, 'bytes': 0})
    try:
        for item in records(source):
            key = (item['usuario'], item['sitio'], item['resultado'], item['codigo'])
            total[key]['solicitudes'] += 1
            total[key]['bytes'] += item['bytes']
    finally:
        if source is not sys.stdin:
            source.close()
    rows = [dict(zip(('usuario', 'sitio', 'resultado', 'codigo'), key), **value)
            for key, value in sorted(total.items())]
    if args.json:
        json.dump(rows, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=['usuario', 'sitio', 'resultado', 'codigo', 'solicitudes', 'bytes'])
        writer.writeheader()
        writer.writerows(rows)

if __name__ == '__main__':
    main()
