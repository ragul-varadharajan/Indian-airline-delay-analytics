# Indian Airline Delay Analytics

On-time performance, cancellations and delay causes for India's domestic airlines, January 2019 to October 2026, using SQL (SQLite), Python and Power BI.

![On-time trend](images/otp_trend.png)

## Findings (November 2025 to October 2026, simple average of months)
| Airline | On-time % | Cancellation % |
|---|---|---|
| IndiGo | 82.7 | 1.27 |
| Akasa Air | 78.4 | 0.22 |
| Air India Group | 77.8 | 0.95 |
| Alliance Air | 67.9 | 4.52 |
| SpiceJet | 35.5 | 7.31 |

- Reactionary delays (knock-on from an earlier flight) are the biggest cause, 67% of delays on average.
- Mumbai has the lowest on-time rate of the reported airports (57.7%), Chennai the highest (83.6%).
- December is the weakest calendar month on average since 2022 (62.9%), March the best (78.1%).

**Possible action:** since most delays are knock-on, test longer turnaround buffers on early rotations through Mumbai and Delhi. The data does not prove this would work.

## Run it
    python scripts/build.py          # load, clean with SQL, export data/clean
    python scripts/make_powerbi.py   # regenerate the Power BI project

Open `powerbi/IndiaAirDelays.pbip` in Power BI Desktop and click **Refresh**. If it does not open, enable the Power BI Project (.pbip) and enhanced report format (PBIR) preview features.

## Limitations
- Monthly DGCA aggregates, not individual flights, so no route or time-of-day analysis.
- On-time figures cover only the airports DGCA reports, and that list has changed over time.
- Averages are not weighted by flight numbers.

## Data
DGCA monthly traffic reports, compiled by [knowmoreindia/aviation-data](https://github.com/knowmoreindia/aviation-data), licensed CC BY 4.0. Filtered and reshaped here.

Built with AI assistance.
