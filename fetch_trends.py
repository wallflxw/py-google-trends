import requests as req
import pandas as pd
import json
import os
from random import randint
from time import sleep
from io import StringIO


Q_COUNTRY = "UA"           # Country code e.g 'UA', 'JP'
Q_YEAR : int | None = None # if None - fetch all years from 2005 to 2026, or single year to fetch one

SLEEP_MAX_SEC = 4

def sleep_random():
    rnd = randint(2, SLEEP_MAX_SEC)
    print(f"Sleep for {rnd} sec ...")
    sleep(rnd)

def fetch_csv(session: req.Session, request: str, token: str, q_year: int) -> str | None:
    url = "https://trends.google.com/trends/api/widgetdata/relatedsearches/csv"
    params = {
        "req": json.dumps(request),
        "token": token,
        "tz": "-120",
    }
    print("Making request to Google Trends")
    print(f"  Country: {Q_COUNTRY}\n  Year: {q_year}")
    response = session.get(url, params=params)
    sleep_random()
    if response.status_code != 200:
        print(f"[ERROR] Status code: {response.status_code}")
        return None
    return response.text

def fetch_widget_data(session: req.Session, q_year: int) -> dict[str, str] | None:
    url = "https://trends.google.com/trends/api/explore"
    params_req_time = f"{q_year}-01-01 {q_year}-12-31"
    params_req = {
        "comparisonItem": [
            {
                "geo": Q_COUNTRY,
                "time": params_req_time
            }
        ],
        "category": 0,
        "property": ""
    }
    params = {
        "hl": "en-US",
        "req": json.dumps(params_req),
        "tz": "-120"
    }
    print("Making request to Google Explore Api to get token")
    session.post(url) #init session
    response = session.post(url, params=params)
    sleep_random()
    if response.status_code != 200:
        print(f"[ERROR] Status code: {response.status_code}")
        return None
    if response.text.startswith('<html'):
        print("[ERROR]: response.text starts with <html")
        return None
    json_str = response.text[4:].strip()
    if not json_str.startswith('{'):
        print("[ERROR]: json parsing error")
        return None
    json_dict = json.loads(json_str)
    widget: dict[str, str] = json_dict['widgets'][1]
    print(f"  Got widget data")
    return widget

def save_file(text: str, q_year: int):
    save_path = f"output/{Q_COUNTRY}_{q_year}.csv" 
    print("Saving...")
    with open(save_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Saved to {save_path}")

def transform_csv(csv_raw: str, q_year: int) -> str: #convert to the correct 'csv' because google's 'csv' is broken
    print("Transforming csv...")
    res = "year,query,score\n"
    for line in csv_raw.splitlines():
        if (line == 'RISING'):
            return res
        cols = line.split(',')
        if len(cols) == 2:
            res += str(q_year) +',' + line + '\n'
    return res

def fetch_one_year(session: req.Session, q_year: int) -> pd.DataFrame | None:
    widget = fetch_widget_data(session, q_year)
    if widget is None:
        return None
    token = widget['token']
    request = widget['request']
    csv = fetch_csv(session, request, token, q_year)
    if csv is None:
        return None
    csv_mod = transform_csv(csv, q_year)
    save_file(csv_mod, q_year)
    df = pd.read_csv(StringIO(csv_mod)) #process a csv string as a file for pandas
    return df

def make_output_folder():
    path = "output"
    if not os.path.exists(path):
        print(f"Created folder: '{path}'")
        os.makedirs(path)
    else:
        print(f"Folder '{path}' already exist. Cool!")

if __name__ == "__main__":
    make_output_folder()
    session = req.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
    })
    if Q_YEAR is not None:
        fetch_one_year(session, Q_YEAR)
    else:
        all_years_data = []
        for year in range(2005, 2027):
            df = fetch_one_year(session, year)
            if df is None:
                print("[ERROR] Failed to fetch.")
                exit(0)
            all_years_data.append(df)
        all_years_df = pd.concat(all_years_data)
        all_years_df.to_csv(f"output/{Q_COUNTRY}_2005-2026.csv", index=False)
        print(f"Saved all years to output/{Q_COUNTRY}_2005-2026.csv")