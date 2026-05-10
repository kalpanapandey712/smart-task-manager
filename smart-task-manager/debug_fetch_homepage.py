import urllib.request

with urllib.request.urlopen('http://127.0.0.1:5000') as r:
    data = r.read()
    print('URL', r.geturl())
    print('STATUS', r.status)
    print('HEADERS', r.headers)
    print('LEN', len(data))
    print(repr(data[:400]))
