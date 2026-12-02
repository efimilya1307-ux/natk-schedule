import requests
import json
from bs4 import BeautifulSoup
from datetime import datetime

URL = "https://www.natk.ru/stud-grad/schedule/187?gid=331"

response = requests.get(URL, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")
rows = soup.select("table.sura_shedule tr")

schedule = []
date = ""

for i, row in enumerate(rows):
    cells = row.find_all("td", recursive=False)

    if len(cells) == 1:
        date = cells[0].get_text(" ", strip=True)
        continue

    if len(cells) >= 4 and "1 подгруппа" in cells[2].get_text():
        details = rows[i + 1].find_all("td", recursive=False)

        schedule.append({
            "date": date,
            "number": cells[0].get_text(" ", strip=True),
            "time": cells[1].get_text(" ", strip=True),
            "subgroups": [
                [span.get_text(" ", strip=True) for span in cell.select("span")]
                for cell in details
            ]
        })
        continue

    if len(cells) >= 3:
        spans = cells[2].select("span")

        schedule.append({
            "date": date,
            "number": cells[0].get_text(" ", strip=True),
            "time": cells[1].get_text(" ", strip=True),
            "subject": spans[0].get_text(" ", strip=True) if len(spans) > 0 else "",
            "teacher": spans[1].get_text(" ", strip=True) if len(spans) > 1 else "",
            "room": spans[2].get_text(" ", strip=True) if len(spans) > 2 else ""
        })

with open("schedule.json", "w", encoding="utf-8") as file:
    json.dump(schedule, file, ensure_ascii=False, indent=2)

print(f"Расписание сохранено. Пар: {len(schedule)}")
