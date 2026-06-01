import json
c = json.load(open('cookies.json'))
for x in c:
    if 'expiry' in x:
        import datetime
        exp = datetime.datetime.fromtimestamp(x['expiry'])
        print(f'{x["name"]}: domain={x.get("domain")}, expires={exp}')
    else:
        print(f'{x["name"]}: domain={x.get("domain")}, no expiry')