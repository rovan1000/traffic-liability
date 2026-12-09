# traffic-liability
# Emergency Vehicle Priority System (EVPS)

The **Emergency Vehicle Priority System (EVPS)** is an intelligent traffic management solution designed to reduce delays for emergency vehicles such as ambulances by dynamically prioritizing their movement through traffic signals. The primary objective is to improve emergency response time and facilitate faster access to hospitals, potentially saving lives.

The project uses **SUMO (Simulation of Urban Mobility)**, **Python**, and **TraCI (Traffic Control Interface)** to simulate real-world traffic conditions and implement an adaptive traffic signal control mechanism. OpenStreetMap (OSM) data is used to represent the road network, providing a realistic urban traffic environment.

The system identifies approaching emergency vehicles and dynamically modifies traffic signal timings to provide them with priority at intersections. By communicating with the SUMO simulation through TraCI, Python controls traffic signal phases based on the emergency vehicle's movement and location. This helps create a more efficient route through congested intersections while maintaining regular traffic flow as much as possible.

The project focuses on a simulated urban route in **Bengaluru, covering the Madiwala–St. John's Hospital region**, to demonstrate how intelligent traffic management can support emergency medical transportation.

**Key Technologies:**
- Python – Traffic management logic and automation.
- SUMO – Urban traffic simulation.
- TraCI – Real-time interaction with traffic signals and vehicles.
- OpenStreetMap – Real-world road network data.

**Project Outcome:** Demonstrates the potential of intelligent transportation systems and adaptive traffic signal control in reducing ambulance delays and improving emergency vehicle mobility in urban environments.
