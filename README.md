# AirBlind

If an ozone monitor goes offline, how often would the closest reporting station miss a high reading?

I tested this question by hiding one site at a time in three Texas metro areas. Across 15,420 site-days in 2024, the nearest reporting station missed **158 of 469 readings above 70 parts per billion**. A site-day is one location on one date. Multiple sites can register the same regional episode.

## First experiment

| Metro | Sites | Site-days | High readings | Missed | Miss rate | Mean absolute error (ppb) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dallas–Fort Worth | 18 | 6,087 | 196 | 60 | 30.6% | 3.84 |
| El Paso | 6 | 2,138 | 41 | 23 | 56.1% | 5.16 |
| Houston | 21 | 7,195 | 232 | 75 | 32.3% | 4.43 |

El Paso had the highest observed miss rate, with only 41 high readings. Shared weather patterns can link observations across sites and dates. I would need uncertainty estimates before drawing conclusions about differences between metros.

## How I measured misses

I used [EPA AirData daily ozone records](https://aqs.epa.gov/aqsweb/airdata/daily_44201_2024.zip) for Texas sites in the three EPA metro labels. I kept the daily maximum eight-hour value under the 2015 standard with at least 75% reported observations. I converted ppm to ppb and took the median across instruments at each site on each date.

For every site-day I used the geographically closest reporting site in the same metro on the same date. I excluded the target site and any other site with identical coordinates. I counted a miss when the hidden value exceeded 70 ppb and its replacement was at or below 70. I counted the opposite error as a false alarm. The [results](baseline.csv) include both counts and any days without a replacement.

I use 70 ppb as a daily screening threshold. [EPA regulatory compliance](https://www.epa.gov/criteria-air-pollutants/naaqs-table) uses a multi-year statistic. This simulation measures reconstruction at monitored sites. It cannot establish exposure in unmonitored neighborhoods or show that public alerts failed.

## Reproduce

Run from the project root with Python 3.10 or newer. I used only the standard library.

```sh
python -m unittest discover -s tests -v
python baseline.py
```

The script caches the national ZIP in the ignored data folder. I recorded the archive SHA-256 because EPA can revise historical files.

`bb60bb4fd676e94be686af1c2430fcd2fdb5644fce873419ccc752b0e389c12e`

## Next comparison

I will compare nearest-site estimates with distance-weighted averages and spatial interpolation on the same hidden sites. I will track missed high readings alongside false alarms and concentration error. I will reserve 2025 for evaluation after fixing the method on 2024 data.

## Data coverage

I checked 15,988 reported site-days across 45 sites. The quality filters excluded 568, leaving 15,420 for the baseline. I also found 481 dates without a reading between each site's first and last reported dates, summed across sites. These gaps can include scheduled downtime. The records alone cannot establish the reason.

Run `python audit.py` after the baseline to regenerate the [site coverage table](coverage.csv) and [monthly summary](monthly.csv). I calculate monthly percentages over usable site-days, so sites with more reporting days contribute more observations.
