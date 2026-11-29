"""Збирає ОВДП з index.minfin.com.ua і пише docs/bonds.json.
Тест одного випуску:  python scrape.py --isin UA4000239081
"""
import re, json, sys, datetime as dt, requests
from bs4 import BeautifulSoup

BASE = "https://index.minfin.com.ua"
HDR = {"User-Agent": "Mozilla/5.0 (personal bond tracker, once a day)"}
TODAY = dt.date.today()

def get(path):
    r = requests.get(BASE + path, headers=HDR, timeout=30)
    r.raise_for_status()
    return r.text

def d(s):
    return dt.datetime.strptime(s, "%d.%m.%Y").date()

def list_isins():
    found = set()
    for p in ["/ua/finance/bonds/calendar/", "/ua/finance/bonds/offering/"]:
        found |= {m.upper() for m in re.findall(r"(ua4000\d{6})", get(p), re.I)}
    return sorted(found)

def months_back(end, n):
    y, m = end.year, end.month - n
    while m <= 0:
        m += 12; y -= 1
    import calendar
    return dt.date(y, m, min(end.day, calendar.monthrange(y, m)[1]))

def parse(isin, debug=False):
    soup = BeautifulSoup(get(f"/ua/finance/bonds/{isin.lower()}/"), "html.parser")
    text = soup.get_text(" ", strip=True)
    title = soup.title.get_text() if soup.title else ""
    m = re.search(r"\(([A-Z]{3}).*?погашення (\d{2}\.\d{2}\.\d{4})\)", title)
    if not m:
        return None
    cur, mat = m.group(1), d(m.group(2))
    r = re.search(r"(?:відсоткова ставка|ставка|купон)[^0-9%]{0,60}(\d+[.,]\d+)\s*%", text, re.I)
    if not r:
        r = re.search(r"(\d+[.,]\d+)\s*%", text)
        print(f"  ! {isin}: ставку знайдено без підпису, перевірте", file=sys.stderr)
    if not r:
        return None
    rate = float(r.group(1).replace(",", "."))
    i = text.find("Сплата відсотків")
    seg = text[i:] if i >= 0 else ""
    dates = sorted({d(x) for x in re.findall(r"\d{2}\.\d{2}\.\d{4}", seg) if d(x) <= mat})
    est = False
    if not dates:
        est = True
        dates, k = [mat], 6
        while (x := months_back(mat, k)) > TODAY:
            dates.append(x); k += 6
        dates.sort()
    elif dates[-1] != mat:
        dates.append(mat)
    if debug:
        print(isin, cur, rate, mat, est, [x.isoformat() for x in dates])
    r_txt = f"{rate:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    name = f"ОВДП{'' if cur == 'UAH' else ' ' + cur} {r_txt}% до {mat:%d.%m.%Y}"
    return {"isin": isin, "name": name, "cur": cur, "rate": rate,
            "mat": mat.isoformat(), "cd": [x.isoformat() for x in dates], "est": 1 if est else 0}

if __name__ == "__main__":
    if "--isin" in sys.argv:
        print(parse(sys.argv[sys.argv.index("--isin") + 1], debug=True)); sys.exit()
    out = []
    for isin in list_isins():
        try:
            b = parse(isin)
        except Exception as e:
            print("  ! помилка", isin, e, file=sys.stderr); continue
        if b and b["mat"] > TODAY.isoformat():
            out.append(b)
    if not out:
        sys.exit("Нічого не знайдено — файл не змінено")
    out.sort(key=lambda b: b["mat"])
    with open("docs/bonds.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("Записано випусків:", len(out))
