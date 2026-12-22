# Where the data comes from

Made on 22 December 2026 from:

- **Resolution 2024-230.13.3.44** of the municipality, 28 October 2024: streets, length, round trip time and headway of routes 1 and 11.
- **Circular of 4 June 2025** of the transit department: detour of Palmibús at Versalles.
- **Website of Palmibús:** days and hours. The site did not answer on 22 December 2026, so its text was read through a search engine.
- **OpenStreetMap:** streets, crossings, landmarks and bus stops.

The street lists are in [itineraries.md](../research/itineraries.md).

| File | Contents |
|---|---|
| `routes.csv` | Routes |
| `stops.csv` | Stops. `osm-…` is a stop in OpenStreetMap, `e-…` is an estimate |
| `patterns.csv` | Stop order per direction, with the distance along the line in metres, the run time in seconds and the headsign |
| `shapes.csv` | Route lines |
| `service.csv` | Service hours and headway per direction and day type |

## How it was made

- **Lines:** the best path over the streets through the crossings in the street lists. No part goes against a one-way street.
- **Length:** route 1 is 30.3 km for both directions together and route 11 is 28.9 km. The resolution gives 30.01 and 28.98 km.
- **Missing street names:** some short streets in Chapinero Sur, near Calle 10A and in Zamorano have no name or another name in OpenStreetMap. There the line follows the streets between the nearest known crossings.
- **Terminus of route 11:** Carrera 32 with Calle 16, next to the depot of the companies.
- **Travel times:** the round trip time of the resolution, divided evenly over the distance.
- **Stops:** existing stops within 18 metres on the right-hand side of the road come first. The rest were placed just before a crossing, 200 to 460 metres apart. Routes on the same street share their stops.
- **Names:** the crossing. A landmark is in brackets when it is close.
