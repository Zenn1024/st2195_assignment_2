
# cars_scrape.py — grab the cars CSV example shown under the
# sentence "represented in CSV format as follows" and save cars.csv

import os, re, requests
from bs4 import BeautifulSoup
import pandas as pd
from io import StringIO

URL = "https://en.wikipedia.org/wiki/Comma-separated_values"
UA  = {"User-Agent": "Mozilla/5.0"}

resp = requests.get(URL, headers=UA, timeout=20)
resp.raise_for_status()
soup = BeautifulSoup(resp.text, "lxml")

# 1) Find the specific hint sentence on the page
caption = soup.find(string=re.compile(r"represented in CSV format as follows", re.I))
if not caption:
    # fallback: search a shorter fragment
    caption = soup.find(string=re.compile(r"CSV format", re.I))

# 2) From that text node, jump to the next <pre> block (the example)
csv_text = None
if caption:
    pre = caption.find_next("pre")
    if pre:
        # Join stripped strings to ignore nested spans
        csv_text = "\n".join(pre.stripped_strings)

# 3) Final fallback: scan all pre/code blocks if needed
if not csv_text:
    for node in soup.select("div.mw-highlight pre, pre, code"):
        t = "\n".join(node.stripped_strings)
        if "Year,Make,Model" in t:
            csv_text = t
            break

if not csv_text:
    raise Exception("❌ Could not find the CSV example block on the page.")

# 4) Parse and save
df = pd.read_csv(StringIO(csv_text.replace("\u00A0", " ")))
out_path = os.path.join(os.getcwd(), "cars.csv")
df.to_csv(out_path, index=False)

# 5) Verify by reading it back (as the hint suggests)
check = pd.read_csv(out_path)
print("✅ cars.csv saved:", out_path)
print("✅ First rows:")
print(check.head())
