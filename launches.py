import requests
import csv
import json
from datetime import datetime

API_URL = "https://api.spacexdata.com/v4/launches"

def fetch_launches():
    response = requests.get(API_URL)
    response.raise_for_status()
    return response.json()

def clean_data(raw):
    # Clean and flatten needed fields
    return {
        "id": raw.get("id"),
        "name": raw.get("name"),
        "date_utc": raw.get("date_utc"),
        "date_unix": raw.get("date_unix"),
        "date_local": raw.get("date_local"),
        "flight_number": raw.get("flight_number"),
        "success": 1 if raw.get("success") else 0,
        "upcoming": 1 if raw.get("upcoming") else 0,
        "cores": json.dumps(raw.get("cores"), ensure_ascii=False),
        "payloads": json.dumps(raw.get("payloads"), ensure_ascii=False),
        "rocket": raw.get("rocket"),
        "details": raw.get("details") or "",
        "fairings": json.dumps(raw.get("fairings"), ensure_ascii=False),
        "links": json.dumps(raw.get("links"), ensure_ascii=False)
    }

def export_csv(data, filename):
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

def main():
    launches = fetch_launches()
    cleaned = [clean_data(l) for l in launches]

    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    filename = f"spacex_launches_{timestamp}.csv"
    export_csv(cleaned, filename)
    print(f"CSV export successful: {filename}")

if __name__ == "__main__":
    main()
