"""Check the built feed and print the release notes in Markdown."""
import csv
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path


def main(directory):
    notices = json.loads((directory / "validation/report.json").read_text())["notices"]
    count = lambda level: sum(n.get("totalNotices", 0) for n in notices if n.get("severity") == level)
    if count("ERROR"):
        raise SystemExit("Validator errors; refusing release")
    with zipfile.ZipFile(directory / "gtfs-palmira.zip") as z:
        rows = lambda name: list(csv.DictReader(io.StringIO(z.read(name + ".txt").decode())))
        routes, stops, info, trips, bands = rows("routes"), rows("stops"), rows("feed_info")[0], rows("trips"), rows("frequencies")
    day = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
    route = {t["trip_id"]: (t["route_id"], t["service_id"]) for t in trips}
    hours, minutes = defaultdict(list), defaultdict(set)
    for f in bands:
        hours[route[f["trip_id"]]] += [f["start_time"][:5], f["end_time"][:5]]
        minutes[route[f["trip_id"]][0]].add(int(f["headway_secs"]) // 60)
    print("""GTFS feed for Palmibús, the city buses of Palmira in Valle del Cauca. Unofficial: made by ColombiaTransit, not by the city or the bus companies.

**Route 1 follows a detour around the road works at Versalles.** The streets of the detour are from June 2025. In September 2026 a new phase of the works started and a newspaper reported new bus routes, without naming the streets. So the detour may be different now.

**All stops and passing times are estimates.** The city names 22 stops, but the list could not be opened.

**Download:** https://github.com/ColombiaTransit/gtfs-palmira/releases/latest/download/gtfs-palmira.zip

| Route | Monday to Friday | Saturday | Sunday and public holidays | Every |
|---|---|---|---|---|""")
    for r in routes:
        rid = r["route_id"]
        cells = " | ".join(f"{min(hours[rid, s])}-{max(hours[rid, s])}" if hours[rid, s] else "no service" for s in ("weekday", "saturday", "sunday"))
        print(f"| {r['route_short_name']} {r['route_long_name']} | {cells} | {min(minutes[rid])} to {max(minutes[rid])} min |")
    print(f"""
Valid from {day(info['feed_start_date'])} to {day(info['feed_end_date'])}. {len(stops)} stops. MobilityData validator: errors 0, warnings {count('WARNING')}.

## From published sources

- **Routes, length and travel time:** [Resolution 2024-230.13.3.44](https://palmira.gov.co/wp-content/uploads/2024/11/Resolucion-2024-230.13.3.44-del-281028-Modificacion-Trazados-Rutas-Piloto-SITP-etg.pdf) of 28 October 2024 lists the streets. A round trip takes 115 minutes on route 1 and 134 minutes on route 11.
- **Days and hours:** the [website of Palmibús](https://palmibici.com.co/index.php/palmibus/).
- **Headway in the rush hour:** 12 minutes, from the same resolution.
- **Detour at Versalles:** a [circular of June 2025](https://palmira.gov.co/wp-content/uploads/2025/06/2025-06-04CircularRutasTransportePublicoTerrestreMunicipalIntermunicipaObraVersalles-etg.pdf). To the north: Calle 40, Carrera 25, Calle 42, Carrera 27, Calle 47. To the south: Calle 44, Carrera 32, Calle 36. The works are planned to end in November 2027.
- **Still running:** the city [confirmed](https://www.qhubocali.com/asi-paso/que-no-lo-enganen-palmibus-sigue-rodando-por-palmira/) in October 2026 that Palmibús continues.

## Assumptions

- **Centre:** the resolution also has a temporary detour by Calle 23. The works behind it [ended in February 2025](https://palmira.gov.co/la-carrera-33a-recobro-su-sentido-vial-de-sur-a-norte-desde-la-calle-31-hasta-la-calle-27/). The feed uses the earlier streets again: Carrera 35 and Calle 27. No decision was found that says so.
- **Rush hours:** 06:00 to 08:00, 12:00 to 14:00 and 17:00 to 19:00.
- **Headway outside the rush hour:** 15 minutes. The resolution allows up to 20. Wikipedia gives 12 for route 1 and 15 for route 11.
- **Saturday:** the same headways as on weekdays.
- **Last bus:** the closing time of the website is taken as the last departure from both ends of the route.
- **Bus stops:** placed near street crossings, about every 300 metres.

**Not included:** route 10 and other urban routes outside Palmibús, rural buses and fares.

Corrections are welcome as an [issue](https://github.com/ColombiaTransit/gtfs-palmira/issues), in Spanish or English. [PROVENANCE.md](https://github.com/ColombiaTransit/gtfs-palmira/blob/main/data/PROVENANCE.md) describes how the data was made.

Lines, stops and stop names contain data © OpenStreetMap contributors, available under the [ODbL](https://www.openstreetmap.org/copyright).

> **En español:** feed no oficial de las rutas 1 y 11 de Palmibús. Los recorridos vienen de la Resolución 2024-230.13.3.44 y los horarios de la página de Palmibús. La ruta 1 incluye el desvío por la obra de Versalles según la circular de junio de 2025, que puede haber cambiado. No hay servicio los domingos y festivos. Los paraderos y las horas de paso son aproximados.""")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
