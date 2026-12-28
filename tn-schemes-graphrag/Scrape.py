# scrape.py
import requests, json
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="
headers = {"User-Agent": "Mozilla/5.0"}

soup = BeautifulSoup(requests.get(BASE, headers=headers).text, "html.parser")

# scheme detail page links mattum edu
links = {urljoin(BASE, a["href"]) for a in soup.find_all("a", href=True)
         if "scheme_details" in a["href"].lower()}
print("Found:", len(links))

schemes = []
for i, url in enumerate(sorted(links), 1):
    print(i, "/", len(links), url)
    page = BeautifulSoup(requests.get(url, headers=headers).text, "html.parser")
    text = page.get_text("\n", strip=True)
    schemes.append({"url": url, "text": text})

json.dump(schemes, open("schemes.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("Saved:", len(schemes), "schemes")