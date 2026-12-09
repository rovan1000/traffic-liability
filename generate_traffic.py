#!/usr/bin/env python3
"""
Generate realistic mixed Indian traffic for the Madiwala corridor SUMO simulation.
Creates traffic with proper vehicle type distribution reflecting Indian urban roads.
"""

import os
import sys
import subprocess
import random

# Vehicle type distribution for Indian urban traffic (Bengaluru)
VEHICLE_DISTRIBUTION = [
    # (type_id, weight, vClass)  - weight determines probability
    ("motorcycle", 25, "motorcycle"),
    ("scooter", 20, "motorcycle"),
    ("hatchback", 18, "passenger"),
    ("sedan", 10, "passenger"),
    ("suv", 5, "passenger"),
    ("auto_rickshaw", 10, "passenger"),
    ("taxi", 3, "passenger"),
    ("bmtc_bus", 3, "bus"),
    ("bmtc_volvo", 1, "bus"),
    ("mini_truck", 2, "truck"),
    ("truck", 1, "truck"),
    ("delivery_van", 1, "passenger"),
    ("bicycle", 1, "bicycle"),
]

def get_sumo_tools():
    """Find SUMO tools directory."""
    sumo_home = os.environ.get("SUMO_HOME", r"C:\Program Files (x86)\Eclipse\Sumo")
    tools_dir = os.path.join(sumo_home, "tools")
    if not os.path.exists(tools_dir):
        print(f"ERROR: SUMO tools not found at {tools_dir}")
        sys.exit(1)
    return tools_dir


def generate_random_trips(net_file, output_file, num_vehicles=900, begin=0, end=3600):
    """Generate random trips using SUMO's randomTrips.py."""
    tools_dir = get_sumo_tools()
    random_trips = os.path.join(tools_dir, "randomTrips.py")

    period = (end - begin) / num_vehicles

    cmd = [
        sys.executable, random_trips,
        "-n", net_file,
        "-o", output_file,
        "-b", str(begin),
        "-e", str(end),
        "-p", str(period),
        "--validate",
        "--random"
    ]

    print(f"Generating {num_vehicles} random trips (period={period:.2f}s)...")
    subprocess.run(cmd, check=True)
    print(f"  -> Created: {output_file}")


def assign_vehicle_types(input_trip_file, output_trip_file):
    """Read trips and assign realistic vehicle types based on distribution."""

    # Build weighted list
    types: list[str] = []
    weights: list[float] = []
    for t, w, _ in VEHICLE_DISTRIBUTION:
        types.append(t)
        weights.append(w)

    total: float = sum(weights)
    weights = [w / total for w in weights]

    print(f"Assigning vehicle types to trips...")
    print(f"  Distribution: ", end="")
    for t, w in zip(types, weights):
        print(f"{t}={w*100:.1f}% ", end="")
    print()

    with open(input_trip_file, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split("\n")
    new_lines = []

    trip_count: int = 0
    type_counts: dict[str, int] = {t: 0 for t in types}

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("<trip "):
            # Pick a random vehicle type
            chosen_type = random.choices(types, weights=weights, k=1)[0]
            type_counts[chosen_type] = int(type_counts[chosen_type]) + 1
            trip_count += 1

            # Insert type attribute
            if 'type="' not in stripped:
                line = line.replace("<trip ", f'<trip type="{chosen_type}" ')

        new_lines.append(line)

    with open(output_trip_file, "w", encoding="utf-8") as f:
        f.write("\n".join(new_lines))

    print(f"  -> Assigned types to {trip_count} trips")
    print(f"  -> Type breakdown:")
    for t in types:
        if type_counts[t] > 0:
            pct = int(type_counts[t]) / trip_count * 100
            print(f"     {t:20s}: {type_counts[t]:4d} ({pct:5.1f}%)")
    print(f"  -> Created: {output_trip_file}")


def route_trips(net_file, trip_file, output_route_file):
    """Route trips using duarouter."""
    cmd = [
        "duarouter",
        "-n", net_file,
        "-r", trip_file,
        "-o", output_route_file,
        "--ignore-errors",
        "--no-warnings"
    ]

    print(f"Routing trips with duarouter...")
    subprocess.run(cmd, check=True)
    print(f"  -> Created: {output_route_file}")


def main():
    random.seed(42)  # Reproducible results

    net_file = "madiwala.net.xml"
    raw_trips = "traffic_raw.rou.xml"
    typed_trips = "traffic.rou.xml"
    routed_file = "traffic_routed.rou.xml"

    if not os.path.exists(net_file):
        print(f"ERROR: Network file '{net_file}' not found!")
        sys.exit(1)

    # Step 1: Generate random trips
    generate_random_trips(net_file, raw_trips, num_vehicles=150, begin=0, end=3600)

    # Step 2: Assign vehicle types
    assign_vehicle_types(raw_trips, typed_trips)

    # Step 3: Route the typed trips
    route_trips(net_file, typed_trips, routed_file)

    print()
    print("=" * 60)
    print("Traffic generation complete!")
    print(f"  Network:  {net_file}")
    print(f"  Raw:      {raw_trips}")
    print(f"  Typed:    {typed_trips}")
    print(f"  Routed:   {routed_file}")
    print("=" * 60)


if __name__ == "__main__":
    main()
