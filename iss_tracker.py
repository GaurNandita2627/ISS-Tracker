"""
ISS LIVE TRACKER PROJECT
Author: Nandita Gaur
Course: BCA
Features:
- Live ISS Location
- Your Location
- Distance Calculation
- Speed & Altitude
- Interactive Map
- Auto Update
"""

import requests
import folium
import time
import os
import webbrowser
import math
import geocoder
from geopy.geocoders import Nominatim
from datetime import datetime


# ================= CONFIG =================

ISS_API = "https://api.wheretheiss.at/v1/satellites/25544"
UPDATE_TIME = 15
MAP_FILE = "iss_map.html"

# ==========================================


def get_my_location():
    """Get user location using IP"""

    g = geocoder.ip('me')

    if g.ok:
        return g.latlng

    return None, None


def get_distance(lat1, lon1, lat2, lon2):
    """Calculate distance using Haversine formula"""

    R = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat/2)**2 + \
        math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    return R * c


def get_iss_data():
    """Fetch ISS data from API"""

    r = requests.get(ISS_API)
    data = r.json()

    return (
        data["latitude"],
        data["longitude"],
        data["velocity"],
        data["altitude"],
        data["visibility"]
    )


def get_location_name(lat, lon):
    """Convert coordinates to place name"""

    geo = Nominatim(user_agent="iss_tracker")

    try:
        loc = geo.reverse((lat, lon))
        return loc.address if loc else "Ocean"

    except:
        return "Unknown"


def open_map():
    """Open map in browser"""

    path = os.path.abspath(MAP_FILE)
    webbrowser.open("file://" + path)


def create_map(iss_lat, iss_lon, my_lat, my_lon, info):
    """Generate interactive map"""

    m = folium.Map(location=[iss_lat, iss_lon], zoom_start=3)

    # ISS Marker
    folium.Marker(
        [iss_lat, iss_lon],
        popup=info,
        icon=folium.Icon(color="red")
    ).add_to(m)

    # User Marker
    if my_lat:

        folium.Marker(
            [my_lat, my_lon],
            popup="You",
            icon=folium.Icon(color="blue")
        ).add_to(m)

        # Distance Line
        folium.PolyLine(
            [(iss_lat, iss_lon), (my_lat, my_lon)],
            color="green"
        ).add_to(m)

    m.save(MAP_FILE)


def main():

    print("\n🚀 ISS TRACKER STARTED 🚀\n")

    my_lat, my_lon = get_my_location()

    if my_lat:
        print("Your Location:", my_lat, my_lon)
    else:
        print("Location Not Found")

    print("Map will auto open...\n")

    while True:

        try:

            lat, lon, speed, alt, vis = get_iss_data()

            place = get_location_name(lat, lon)

            distance = None

            if my_lat:
                distance = get_distance(my_lat, my_lon, lat, lon)

            now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

            info = f"""
ISS LIVE DATA

Time: {now} UTC
Latitude: {round(lat,4)}
Longitude: {round(lon,4)}

Speed: {round(speed,2)} km/h
Altitude: {round(alt,2)} km
Visibility: {vis}

Location: {place}

Distance from you: {round(distance,2) if distance else 'N/A'} km
"""

            create_map(lat, lon, my_lat, my_lon, info)

            open_map()

            # Console Output
            print("---------------------------------")
            print("TIME:", now)
            print("LAT:", lat)
            print("LON:", lon)
            print("SPEED:", round(speed,2), "km/h")
            print("ALT:", round(alt,2), "km")
            print("PLACE:", place)

            if distance:
                print("DISTANCE:", round(distance,2), "km")

            print("MAP UPDATED")
            print("---------------------------------\n")

            time.sleep(UPDATE_TIME)

        except KeyboardInterrupt:

            print("\nProgram Stopped")
            break

        except Exception as e:

            print("Error:", e)
            time.sleep(5)


if __name__ == "__main__":
    main()