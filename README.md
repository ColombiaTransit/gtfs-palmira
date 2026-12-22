# GTFS Palmira

GTFS feed for Palmibús, the city buses of Palmira, Valle del Cauca, Colombia.

**Download:** https://github.com/ColombiaTransit/gtfs-palmira/releases/latest/download/gtfs-palmira.zip

This feed is unofficial. All stops and passing times are estimates. The [release notes](https://github.com/ColombiaTransit/gtfs-palmira/releases/latest) list all assumptions.

| Route | From | To |
|---|---|---|
| 1 | Chapinero Sur | Zamorano |
| 11 | Sesquicentenario | Buenos Aires |

Montebello, Cootransgaviota and Palmirana de Transportes run Palmibús together. There is no service on Sundays and public holidays.

## Building and releasing

```sh
pip install 'holidays>=0.60,<1'
python scripts/build_gtfs.py
```

This writes `build/gtfs-palmira.zip` from the tables in `data/`. The calendar covers three months from the build date; use `--start` for another date. [PROVENANCE.md](data/PROVENANCE.md) describes every table and how it was made.

*Build and validate GTFS* does the same with tests and the MobilityData validator. *Release GTFS* publishes the feed when the data or scripts change on `main`, and every month to extend the calendar. The download address stays the same.

## Research

- [Street lists of both routes](research/itineraries.md), before and after each change

## Next steps

- Find the detour of route 1 since September 2026, and remove it when the works at Versalles end (planned for November 2027).
- Get the municipal list of 22 stops.
- Ask the city for the current headways and for the streets that the buses use in the centre.
- Find out if route 10 still runs, and with which hours.
