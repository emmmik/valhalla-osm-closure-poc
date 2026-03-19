import requests
import json

# Valhalla API base URL
VALHALLA_BASE_URL = "https://valhalla1.openstreetmap.de"

# The coordinates of the closure
CLOSURE_COORDINATES = [
    {"lat": 51.51708723240944, "lon": 11.918456763151852},
    {"lat": 51.5161300944427, "lon": 11.919123373113877}
]

# The coordinates of the start and end of the route
ROUTE_START_COORDINATES = {"lat": 51.51680267742748, "lon": 11.917357849108356,}
ROUTE_END_COORDINATES = {"lat": 51.515926114450366, "lon": 11.919252699917763}

# Extract the way IDs and the edge IDs of the closure
def extract_way_ids(closure_coordinates):
    print("STEP 1: MAP MATCHING")
    print("Sending drawn coordinates to Valhalla trace_attritues endpoint")

    payload = {
        "shape": closure_coordinates,
        "costing": "auto",
        "shape_match": "map_snap",
        "filters": {
            "attributes": ["edge.way_id", "edge.id"],
            "action": "include"
        }
    }

    request = requests.post(f"{VALHALLA_BASE_URL}/trace_attributes", json=payload)

    if request.status_code != 200:
        print(f"Error: {request.status_code}")
        print(request.text)
        return None
    
    response = request.json()

    extracted_way_ids = []
    extracted_edge_ids = []
    
    for edge in response.get("edges", []):
        if "way_id" in edge:
            extracted_way_ids.append(edge["way_id"])

        if "id" in edge:
            extracted_edge_ids.append(edge["id"])
    
    print(f"Extracted {len(extracted_way_ids)} way IDs")
    print(f"Way IDs: {extracted_way_ids}")

    print(f"Extracted {len(extracted_edge_ids)} edge IDs")
    print(f"Edge IDs: {extracted_edge_ids}")

    return extracted_way_ids

# Send the baseline route coordinates to the Valhalla route endpoint and return the response
def baseline_route(route_start_coordinates, route_end_coordinates):
    print("STEP 2: BASELINE ROUTE (NO CLOSURES)")
    print("Sending baseline route coordinates to Valhalla route endpoint")

    payload = {
        "locations": [
            {
                "lat": route_start_coordinates["lat"],
                "lon": route_start_coordinates["lon"]
            },
            {
                "lat": route_end_coordinates["lat"],
                "lon": route_end_coordinates["lon"]
            }
        ],
        "costing": "auto",
        "directions_options": {
            "units": "kilometers"
        }
    }

    request = requests.post(f"{VALHALLA_BASE_URL}/route", json=payload)

    if request.status_code != 200:
        print(f"Error: {request.status_code}")
        print(request.text)
        return None
    
    response = request.json()

    print(f"Baseline route length: {response['trip']['legs'][0]['summary']['length']} km")
    print(f"Baseline route time: {response['trip']['legs'][0]['summary']['time']} seconds")

    return response

# Send the detour route coordinates to the Valhalla route endpoint and return the response
def detour_route(closure_coordinates):
    print("STEP 3: DYNAMIC AVOIDANCE ROUTE")
    print("Sending detour route coordinates to Valhalla route endpoint")
    
    payload = {
        "locations": [
            {
                "lat": ROUTE_START_COORDINATES["lat"],
                "lon": ROUTE_START_COORDINATES["lon"]
            },
            {
                "lat": ROUTE_END_COORDINATES["lat"],
                "lon": ROUTE_END_COORDINATES["lon"]
            }
        ],
        "costing": "auto",
        "directions_options": {
            "units": "kilometers"
        }, 
        "exclude_locations": closure_coordinates
    }
    
    request = requests.post(f"{VALHALLA_BASE_URL}/route", json=payload)

    if request.status_code != 200:
        print(f"Error: {request.status_code}")
        print(request.text)
        return None
    
    response = request.json()

    print(f"Detour route length: {response['trip']['legs'][0]['summary']['length']} km")
    print(f"Detour route time: {response['trip']['legs'][0]['summary']['time']} seconds")

    return response


if __name__ == "__main__":
    print("Starting Valhalla OSM Closure Proof of Concept...")
    
    # Execute the pipeline
    way_ids = extract_way_ids(CLOSURE_COORDINATES)
    baseline_response = baseline_route(ROUTE_START_COORDINATES, ROUTE_END_COORDINATES)
    detour_response = detour_route(CLOSURE_COORDINATES)
    
    print("Proof of Concept Complete.")