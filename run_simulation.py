#!/usr/bin/env python3
"""
SUMO TraCI simulation runner for the Madiwala corridor.
- Highlights the ambulance route using GUI selection
- Auto-tracks the ambulance from start to end
"""

import os
import sys

# Locate SUMO and add tools to path
SUMO_HOME = os.environ.get("SUMO_HOME", r"C:\Program Files (x86)\Eclipse\Sumo")
sys.path.append(os.path.join(SUMO_HOME, "tools"))

import traci

# ─── Configuration ─────────────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SUMOCFG = os.path.join(SCRIPT_DIR, "madiwala.sumocfg")
AMBULANCE_ID = "ambulance1"

# The ambulance route edges (from emergency.rou.xml)
ROUTE_EDGES = [
    "328835371#0",
    "328835371#1",
    "328835371#2",
    "1031526547#0",
    "1031526547#1",
    "1110164312#0",
]


def main():
    print("=" * 60)
    print("  Madiwala Emergency Corridor Simulation")
    print("  Ambulance Route Tracking Enabled")
    print("=" * 60)

    # Start SUMO-GUI via TraCI
    sumo_binary = os.path.join(SUMO_HOME, "bin", "sumo-gui")
    if not os.path.exists(sumo_binary + ".exe") and not os.path.exists(sumo_binary):
        print(f"ERROR: sumo-gui not found at {sumo_binary}")
        sys.exit(1)

    traci.start([sumo_binary, "-c", SUMOCFG, "--start", "--quit-on-end", "false"])
    print("[OK] SUMO started with TraCI control")

    # ── Paint all route edges by toggling selection ─────────────────────────
    for edge_id in ROUTE_EDGES:
        try:
            traci.gui.toggleSelection(edge_id, "edge")
        except traci.exceptions.TraCIException as e:
            print(f"  [WARN] Could not select edge {edge_id}: {e}")

    print(f"[OK] Route highlighted ({len(ROUTE_EDGES)} edges)")

    # ── Main simulation loop ──────────────────────────────────────────────────
    tracked = False
    ambulance_departed = False
    ambulance_arrived = False
    traversed_edges = set()
    current_step = 0

    print("\n[SIM] Running simulation... Ambulance departs at t=200s")
    print("[SIM] Waiting for ambulance...\n")

    try:
        while traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()
            current_step += 1

            # Check if ambulance exists in simulation
            vehicle_ids = traci.vehicle.getIDList()

            if AMBULANCE_ID in vehicle_ids:
                if not ambulance_departed:
                    ambulance_departed = True
                    sim_time = traci.simulation.getTime()
                    print(f"[AMB] Ambulance DEPARTED at t={sim_time:.1f}s")

                # Track the ambulance camera
                if not tracked:
                    try:
                        traci.gui.trackVehicle("View #0", AMBULANCE_ID)
                        traci.gui.setZoom("View #0", 800)
                        tracked = True
                        print("[CAM] Camera tracking ambulance")
                    except traci.exceptions.TraCIException:
                        pass

                # Un-select edges as ambulance traverses them to show progress
                try:
                    current_edge = traci.vehicle.getRoadID(AMBULANCE_ID)
                    if current_edge in ROUTE_EDGES and current_edge not in traversed_edges:
                        traversed_edges.add(current_edge)
                        
                        # Toggle selection again to UN-highlight it
                        traci.gui.toggleSelection(current_edge, "edge")

                        edge_idx = ROUTE_EDGES.index(current_edge) + 1
                        print(f"[AMB] Edge {edge_idx}/{len(ROUTE_EDGES)}: {current_edge} (traversed)")
                except traci.exceptions.TraCIException:
                    pass

            elif ambulance_departed and not ambulance_arrived:
                ambulance_arrived = True
                sim_time = traci.simulation.getTime()
                print(f"\n[AMB] Ambulance ARRIVED at destination! t={sim_time:.1f}s")
                print(f"[AMB] Edges traversed: {len(traversed_edges)}/{len(ROUTE_EDGES)}")

                print("[SIM] Simulation continues... Close SUMO window to exit.\n")

    except traci.exceptions.FatalTraCIError:
        print("\n[DONE] Simulation closed.")

    try:
        traci.close()
    except:
        pass


if __name__ == "__main__":
    main()
