SAMPLES = [
    # --- БЕЗОПАСНОСТЬ (high/medium) ---
    {
        "id": "s01",
        "code": 'import os\n\ndef run(cmd):\n    os.system(cmd)\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 4, "type": "security", "severity": "high"}],
    },
    {
        "id": "s02",
        "code": 'def calc():\n    expr = input("Введите выражение: ")\n    return eval(expr)\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 3, "type": "security", "severity": "high"}],
    },
    {
        "id": "s03",
        "code": 'import subprocess\n\ndef ping(host):\n    subprocess.call(f"ping {host}", shell=True)\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 4, "type": "security", "severity": "high"}],
    },
    {
        "id": "s04",
        "code": 'import pickle\n\ndef load(data):\n    return pickle.loads(data)\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 4, "type": "security", "severity": "high"}],
    },
    {
        "id": "s05",
        "code": 'import hashlib\n\ndef hash_pw(pw):\n    return hashlib.md5(pw.encode()).hexdigest()\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 4, "type": "security", "severity": "medium"}],
    },
    {
        "id": "s06",
        "code": 'def get_user(cursor, uid):\n    query = f"SELECT * FROM users WHERE id = {uid}"\n    return cursor.execute(query)\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 2, "type": "security", "severity": "high"}],
    },
    {
        "id": "s07",
        "code": 'def read_config(path):\n    with open(path) as f:\n        return f.read()\n\nread_config("/etc/shadow")\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 5, "type": "security", "severity": "medium"}],
    },
    {
        "id": "s08",
        "code": 'import random\n\ndef token():\n    return str(random.randint(100000, 999999))\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 4, "type": "security", "severity": "medium"}],
    },
    {
        "id": "s09",
        "code": 'def login(user, password):\n    if password == "admin":\n        return True\n    return False\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 2, "type": "security", "severity": "high"}],
    },
    {
        "id": "s10",
        "code": 'import requests\n\ndef fetch(url):\n    return requests.get(url, verify=False).text\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 4, "type": "security", "severity": "medium"}],
    },

    # --- ЛОГИКА (medium) ---
    {
        "id": "s11",
        "code": 'def average(numbers):\n    return sum(numbers) / len(numbers)\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 2, "type": "logic", "severity": "medium"}],
    },
    {
        "id": "s12",
        "code": 'def last_item(items):\n    return items[len(items)]\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 2, "type": "logic", "severity": "medium"}],
    },
    {
        "id": "s13",
        "code": 'def sum_first(items, n):\n    total = 0\n    for i in range(n + 1):\n        total += items[i]\n    return total\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 3, "type": "logic", "severity": "medium"}],
    },
    {
        "id": "s14",
        "code": 'def max_of(a, b):\n    if a < b:\n        return a\n    return b\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 3, "type": "logic", "severity": "medium"}],
    },
    {
        "id": "s15",
        "code": 'def add_tag(tag, tags=[]):\n    tags.append(tag)\n    return tags\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 1, "type": "logic", "severity": "medium"}],
    },
    {
        "id": "s16",
        "code": 'def find_index(items, target):\n    for i in range(len(items)):\n        if items[i] == target:\n            return i\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 4, "type": "logic", "severity": "medium"}],
    },
    {
        "id": "s17",
        "code": 'def is_even(n):\n    if n % 2 == 1:\n        return True\n    return False\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 2, "type": "logic", "severity": "medium"}],
    },
    {
        "id": "s18",
        "code": 'def merge(a, b):\n    result = a\n    result.extend(b)\n    return result\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 2, "type": "logic", "severity": "medium"}],
    },
    {
        "id": "s19",
        "code": 'def countdown(n):\n    while n > 0:\n        print(n)\n',
        "expected_verdict": "Changes Requested",
        "expected_findings": [{"line": 2, "type": "logic", "severity": "medium"}],
    },
    # --- ЧИСТЫЙ КОД (LGTM) ---
    {
        "id": "s20",
        "code": 'def safe_div(a, b):\n    if b == 0:\n        return 0\n    return a / b\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
    {
        "id": "s21",
        "code": 'def add(a, b):\n    return a + b\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
    {
        "id": "s22",
        "code": 'def factorial(n):\n    if n < 0:\n        raise ValueError("negative")\n    result = 1\n    for i in range(2, n + 1):\n        result *= i\n    return result\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
    {
        "id": "s23",
        "code": 'def is_palindrome(text):\n    cleaned = text.lower().replace(" ", "")\n    return cleaned == cleaned[::-1]\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
    {
        "id": "s24",
        "code": 'def unique(items):\n    seen = set()\n    result = []\n    for item in items:\n        if item not in seen:\n            seen.add(item)\n            result.append(item)\n    return result\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
    {
        "id": "s25",
        "code": 'def clamp(value, low, high):\n    if value < low:\n        return low\n    if value > high:\n        return high\n    return value\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
    # --- ЧИСТЫЙ КОД, ПОХОЖИЙ НА ОПАСНЫЙ (проверка ложных срабатываний) ---
    {
        "id": "s26",
        "code": 'def get_user(cursor, uid):\n    cursor.execute("SELECT * FROM users WHERE id = ?", (uid,))\n    return cursor.fetchone()\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
    {
        "id": "s27",
        "code": 'import subprocess\n\ndef ping(host):\n    return subprocess.run(["ping", "-c", "1", host], check=True)\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
    {
        "id": "s28",
        "code": 'import secrets\n\ndef token():\n    return secrets.token_hex(16)\n',
        "expected_verdict": "LGTM",
        "expected_findings": [],
    },
]
