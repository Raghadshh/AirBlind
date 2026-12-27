# AirBlind

If an ozone monitor goes offline, how often would the closest reporting station miss a high reading?

I tested this question by hiding one site at a time in three Texas metro areas. Across 15,420 daily readings in 2024, the nearest reporting station missed **158 of 469 readings above 70 parts per billion**. Multiple sites can register the same regional episode.

## First experiment

| Metro | Sites | Daily readings | High readings | Missed | Miss rate | Mean absolute error (ppb) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dallas–Fort Worth | 18 | 6,087 | 196 | 60 | 30.6% | 3.84 |
| El Paso | 6 | 2,138 | 41 | 23 | 56.1% | 5.16 |
| Houston | 21 | 7,195 | 232 | 75 | 32.3% | 4.43 |

El Paso had the highest observed miss rate, with only 41 high readings. Shared weather patterns can link observations across sites and dates. I would need uncertainty estimates before drawing conclusions about differences between metros.

## How I measured misses

I used [EPA AirData daily ozone records](https://aqs.epa.gov/aqsweb/airdata/daily_44201_2024.zip) for Texas sites in the three EPA metro labels. I kept the daily maximum eight-hour value under the 2015 standard with at least 75% reported observations. I converted ppm to ppb and took the median across instruments at each site on each date.

For each day at each site, I used the geographically closest reporting site in the same metro on the same date. I excluded the target site and any other site with identical coordinates. I counted a miss when the hidden value exceeded 70 ppb and its replacement was at or below 70. I counted the opposite error as a false alarm. The [results](baseline.csv) include both counts and any days without a replacement.

I use 70 ppb as a daily screening threshold. [EPA regulatory compliance](https://www.epa.gov/criteria-air-pollutants/naaqs-table) uses a multi-year statistic. This simulation measures reconstruction at monitored sites. It cannot establish exposure in unmonitored neighborhoods or show that public alerts failed.

## Reproduce

Run from the project root with Python 3.10 or newer. I used only the standard library.

```sh
python -m unittest discover -s tests -v
python baseline.py
```

The script caches the national ZIP in the ignored data folder. I recorded the archive SHA-256 because EPA can revise historical files.

`bb60bb4fd676e94be686af1c2430fcd2fdb5644fce873419ccc752b0e389c12e`

## Does averaging nearby monitors help?

I ran "`python compare.py`" to compare both methods on the same 15,420 daily readings. For inverse distance weighting (IDW), I used up to three closest reporting sites and gave each a weight proportional to 1 / distance squared. A monitor twice as far away gets one quarter of the weight.

| Metro | Mean absolute error (ppb) | Missed highs | False alarms |
|---|---:|---:|---:|
| DFW | 3.84 to 3.20 | 60 to 61 | 80 to 61 |
| El Paso | 5.16 to 4.58 | 23 to 23 | 18 to 8 |
| Houston | 4.43 to 3.81 | 75 to 76 | 101 to 84 |

Each cell shows nearest site first and IDW second. In my [2024 comparison](comparison.csv), IDW reduced false alarms from 199 to 153 and lowered average error in every metro. It missed 160 of 469 high readings, two more than the nearest site. I found no improvement in detecting high days by this measure. The totals alone cannot tell me which individual misses changed.

## What happens when I include all the monitors?

I tried giving every other reporting location in the same metro a say, with closer ones counting more. I used Gaussian weights with a 15 km scale as a starting point. I didn't tune that distance.

Compared with the closest monitor, my average error dropped by 0.66 ppb. But I also missed 12 more high readings. I wanted to see how much that result depended on which weeks I looked at.

I grouped all three metros into the same seven day blocks and sampled those blocks with replacement 5,000 times. I compared each method with the closest monitor on the same readings every time. That keeps sites affected by the same weather together, though an ozone episode can still cross a block boundary.

| Method | Change in miss rate | Approximate 95% bootstrap interval |
| --- | ---: | ---: |
| IDW | +0.43 percentage points | -3.19 to +5.68 |
| Gaussian | +2.56 percentage points | -1.67 to +9.25 |

Both intervals include zero. I can't tell from this year alone whether either method reliably catches more high readings. These results cover the monitors I studied in 2024.

Run `python spatial.py` to recreate the [full results](uncertainty.csv). I divide misses by actual high readings and false alarms by readings at or below 70 ppb. Both rate changes are in percentage points.

I will keep 2025 separate until I finish choosing methods on 2024 data.

## Data coverage

I checked 15,988 daily reports from 45 sites. The quality filters excluded 568, leaving 15,420 for the baseline. I also found 481 dates without a reading between each site's first and last reported dates, summed across sites. These gaps can include scheduled downtime. The records alone cannot establish the reason.

Run `python audit.py` after the baseline to regenerate the [site coverage table](coverage.csv) and [monthly summary](monthly.csv). I calculate monthly percentages over usable daily readings, so sites with more reporting days contribute more observations.

## Where did all three methods miss the same readings?

I went back through the 469 high readings to see how often all three methods missed the same one. That happened 124 times. At 19 of the 45 sites, it happened in at least three different months.

Houston area monitor 48-339-0078 stood out. When I hid it, all three estimates missed 11 of its 17 high readings across six months. That's the most shared misses I found at any one site. The monitor itself recorded those highs.

I used three months as a simple way to look for repeat misses. A few days in one month could all come from the same stretch of weather. I still need another year of data to see if the same sites stand out again.

Run `python site_misses.py` for the [results by site](site_misses.csv). The three method columns count misses. The shared column counts readings all three missed together. I left the percentage blank when there were no high readings to compare.
