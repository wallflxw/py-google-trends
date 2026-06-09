# Google Trends Scraper and Visualiser

Collect and visualise Google Trends data by country, query and year.

## Scripts

### `py fetch_trends.py`
Fetches related search queries from Google Trends for a given country (and year).

Configure at the top of the file:
```python
Q_COUNTRY = "UA"  # Country code (UA, PL, JP, ...)
Q_YEAR    = 2023  # if None — fetch all years 2005–2026, or set a single year
```

Saves results to `output/{Q_COUNTRY}_2005-2026.csv`:
```
year,query,score
2005,query1,100
2005,query2,96
...
```
And each individual year to `output/{Q_COUNTRY}_{Q_YEAR}.csv`

### `py analyse.py`
Reads `output/{Q_COUNTRY}_2005-2026.csv` and generates a heatmap of top queries per year.


## Setup

```bash
py -m pip install requests pandas matplotlib
```
or
```bash
py -m pip install -r requirements.txt
```

## Output

![Heatmap of top queries by year](https://i.ibb.co/20bJN8Q3/chart.png)

Heatmap showing top N search queries across years.