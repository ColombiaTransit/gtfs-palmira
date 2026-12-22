import csv
import math
import sys
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_gtfs as b


def dist(a, c):
    return math.hypot((a[0] - c[0]) * 110580, (a[1] - c[1]) * 111117)

LINES, PATTERNS = 2, 4


class FeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = b.build(date(2026, 12, 22))
        cls.stops = {s["stop_id"]: (float(s["stop_lat"]), float(s["stop_lon"])) for s in cls.t["stops"]}
        cls.lines, cls.patterns = defaultdict(list), defaultdict(list)
        for p in cls.t["shapes"]:
            cls.lines[p["shape_id"]].append((float(p["shape_dist_traveled"]), float(p["shape_pt_lat"]), float(p["shape_pt_lon"])))
        for r in b.read("patterns"):
            cls.patterns[r["pattern_id"]].append((r["stop_id"], float(r["shape_dist_traveled"])))

    def test_counts(self):
        self.assertEqual((len(self.t["routes"]), len(self.patterns), len(self.lines)), (LINES, PATTERNS, PATTERNS))
        self.assertEqual({s["stop_id"] for s in self.t["stop_times"]}, set(self.stops))
        for pid, stops in self.patterns.items():
            self.assertGreaterEqual(len(stops), 25, pid)

    def test_stops_lie_on_their_line(self):
        for pid, stops in self.patterns.items():
            line = self.lines[pid]
            for sid, s in stops:
                i = max(1, next((i for i, p in enumerate(line) if p[0] >= s), len(line) - 1))
                p, q = line[i - 1], line[i]
                f = (s - p[0]) / ((q[0] - p[0]) or 1)
                self.assertLess(dist((p[1] + f * (q[1] - p[1]), p[2] + f * (q[2] - p[2])), self.stops[sid]), 61, (pid, sid))

    def test_distances_match_the_line(self):
        for pid, line in self.lines.items():
            for p, q in zip(line, line[1:]):
                self.assertLess(abs(dist(p[1:], q[1:]) - (q[0] - p[0])), 3, pid)
            for (_, x), (_, y) in zip(self.patterns[pid], self.patterns[pid][1:]):
                self.assertGreater(y, x, pid)

    def test_every_route_has_two_directions(self):
        directions = defaultdict(set)
        for r in b.read("patterns"):
            directions[r["route_id"]].add((r["pattern_id"], r["direction_id"]))
        for rid, found in directions.items():
            self.assertEqual({d for _, d in found}, {"0", "1"}, rid)
            ends = [self.patterns[p] for p, _ in sorted(found)]
            for x, y in (ends, ends[::-1]):
                self.assertLess(dist(self.stops[x[-1][0]], self.stops[y[0][0]]), 900, rid)
        for pid, stops in self.patterns.items():
            self.assertTrue(all(x[0] != y[0] for x, y in zip(stops, stops[1:])), pid)

    def test_buses_follow_the_one_way_streets_in_the_centre(self):
        # Calle 29 runs east, Carreras 23 and 31 north, Carrera 28 south.
        streets = [((3.52688, -76.30447), (3.52470, -76.28893)), ((3.52255, -76.29515), (3.53652, -76.29312)),
                   ((3.51712, -76.30353), (3.52837, -76.30147)), ((3.53250, -76.29812), (3.51710, -76.30046))]
        seen = 0
        for pid, line in self.lines.items():
            for p, q in zip(line, line[1:]):
                m = ((p[1] + q[1]) / 2, (p[2] + q[2]) / 2)
                for a, c in streets:
                    d = ((c[0] - a[0]) / dist(a, c), (c[1] - a[1]) / dist(a, c))
                    along = (m[0] - a[0]) * 110580 * d[0] * 110580 + (m[1] - a[1]) * 111117 * d[1] * 111117
                    across = abs((m[0] - a[0]) * 110580 * d[1] * 111117 - (m[1] - a[1]) * 111117 * d[0] * 110580)
                    move = (q[1] - p[1]) * 110580 * d[0] * 110580 + (q[2] - p[2]) * 111117 * d[1] * 111117
                    if 30 < along < dist(a, c) - 30 and across < 15 and abs(move) > max(25, 0.9 * dist(p[1:], q[1:])):
                        seen += 1
                        self.assertGreater(move, 0, (pid, m))
        self.assertGreater(seen, 15)

    def test_stops_are_on_the_right_hand_side(self):
        right = total = 0
        for pid, stops in self.patterns.items():
            line = self.lines[pid]
            for sid, s in stops[1:-1]:
                i = max(1, next((i for i, p in enumerate(line) if p[0] >= s), len(line) - 1))
                p, q, x = line[i - 1], line[i], self.stops[sid]
                cross = ((q[2] - p[2]) * (x[0] - p[1]) - (q[1] - p[1]) * (x[1] - p[2]))
                right += cross < 0
                total += 1
        self.assertGreater(right / total, 0.9)

    def test_lengths_match_the_resolution(self):
        # Resolution 2024-230.13.3.44: 30.01 and 28.98 km for both directions together.
        for rid, km in (("1", 30.01), ("11", 28.98)):
            total = sum(self.lines[f"{rid}-{d}"][-1][0] for d in (0, 1)) / 1000
            self.assertAlmostEqual(total, km, delta=0.6, msg=rid)

    def test_run_times_match_the_resolution(self):
        last = defaultdict(dict)
        for r in b.read("patterns"):
            last[r["route_id"]][r["pattern_id"]] = int(r["run_seconds"])
        self.assertAlmostEqual(sum(last["1"].values()) / 60, 115, delta=3)
        self.assertAlmostEqual(sum(last["11"].values()) / 60, 134, delta=3)

    def near(self, pid, lat, lon):
        return min(dist(p[1:], (lat, lon)) for p in self.lines[pid])

    def test_route_1_avoids_the_works_at_versalles(self):
        # Calle 42 with Carrera 28 is closed. North goes by Carrera 27, south by Carrera 32.
        for pid in ("1-0", "1-1"):
            self.assertGreater(self.near(pid, 3.53816, -76.29737), 100, pid)
        self.assertLess(self.near("1-0", 3.53793, -76.29621), 40)
        self.assertLess(self.near("1-1", 3.53981, -76.30074), 40)

    def test_centre_uses_calle_27_again(self):
        # The detour by Calle 23 ended when the works on Carrera 35 were ready in February 2025.
        for pid in ("1-0", "1-1", "11-0", "11-1"):
            self.assertLess(self.near(pid, 3.52554, -76.30620), 40, pid)

    def test_public_names(self):
        for s in self.t["stops"]:
            self.assertNotRegex(s["stop_name"].lower(), r"^$|paradero|estimada|rural$|t[eé]cnico")

    def test_no_gaps_or_detours_between_stops(self):
        for pid, stops in self.patterns.items():
            for (a, x), (c, y) in zip(stops, stops[1:]):
                self.assertLess(y - x, 500, (pid, a, c))

    def test_speeds_are_plausible(self):
        last = {}
        for r in b.read("patterns"):
            last[r["pattern_id"]] = float(r["shape_dist_traveled"]) / max(1, int(r["run_seconds"])) * 3.6
        for pid, speed in last.items():
            self.assertTrue(11 < speed < 25, (pid, speed))

    def test_frequencies_and_calendar(self):
        last = {}
        for f in self.t["frequencies"]:
            self.assertLess(f["start_time"], f["end_time"])
            self.assertGreaterEqual(f["start_time"], last.get(f["trip_id"], ""))
            last[f["trip_id"]] = f["end_time"]
        self.assertEqual({f["headway_secs"] for f in self.t["frequencies"]}, {"720", "900"})

    def test_no_service_on_sundays_and_holidays(self):
        self.assertTrue(all(c["sunday"] == 0 for c in self.t["calendar"]))
        changes = {(r["date"], r["service_id"], r["exception_type"]) for r in self.t["calendar_dates"]}
        self.assertEqual(changes, {("20261225", "weekday", 2), ("20270101", "weekday", 2), ("20270111", "weekday", 2)})

    def test_hours_of_the_operator(self):
        ends = defaultdict(list)
        for r in b.read("service"):
            ends[r["service_id"]] += [r["start_time"], r["end_time"]]
        self.assertEqual({k: (min(v), max(v)) for k, v in ends.items()},
                         {"weekday": ("05:00:00", "20:00:00"), "saturday": ("05:00:00", "19:30:00")})


if __name__ == "__main__":
    unittest.main()
