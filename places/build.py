# Town and county centre coordinates per state, from the MIT-licensed `zipcodes` and `geonamescache` packages.
import sys, json, re, os, collections
sys.path[:0] = ["/tmp/geo/z", "/tmp/geo/g"]
import zipcodes, geonamescache

def key(s):
    s = s.lower().replace("&", "and")
    s = re.sub(r"\bmt\b\.?", "mount", s); s = re.sub(r"\bft\b\.?", "fort", s); s = re.sub(r"\bst\b\.?", "saint", s)
    return re.sub(r"[^a-z0-9]", "", s)

def build(out):
    main, alt, county = (collections.defaultdict(list) for _ in range(3))
    for z in zipcodes.list_all():
        try: p = (float(z["lat"]), float(z["long"]))
        except (TypeError, ValueError): continue
        if p == (0.0, 0.0): continue
        st = z["state"]
        main[st, key(z["city"])].append(p)
        for a in z.get("acceptable_cities") or []: alt[st, key(a)].append(p)
        if z.get("county"): county[st, key(re.sub(r"\s+(County|Parish|Borough)$", "", z["county"]))].append(p)
    mean = lambda v: [round(sum(x[0] for x in v)/len(v), 4), round(sum(x[1] for x in v)/len(v), 4)]
    states = collections.defaultdict(lambda: {"t": {}, "c": {}})
    for (st, k), v in alt.items():    states[st]["t"][k] = mean(v)
    for (st, k), v in main.items():   states[st]["t"][k] = mean(v)
    for c in geonamescache.GeonamesCache(min_city_population=500).get_cities().values():   # town point beats ZIP average
        if c["countrycode"] == "US":
            states[c["admin1code"]]["t"][key(c["name"])] = [round(c["latitude"], 4), round(c["longitude"], 4)]
    for (st, k), v in county.items(): states[st]["c"][k] = mean(v)
    os.makedirs(out, exist_ok=True)
    for st, d in states.items():
        if re.fullmatch("[A-Z]{2}", st):
            json.dump(d, open(f"{out}/{st}.json", "w"), separators=(",", ":"), sort_keys=True)

build(sys.argv[1])
