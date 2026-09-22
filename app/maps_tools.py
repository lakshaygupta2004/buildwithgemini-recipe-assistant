# Copyright 2026 Google LLC
import json
import os
import urllib.parse
import urllib.request


def geocode_address(address: str) -> str:
    """Turn a human-readable address or city name into geographic coordinates (latitude, longitude).

    Args:
        address: The address, city, or landmark to geocode (e.g. 'Seattle, WA' or '1600 Amphitheatre Pkwy').

    Returns:
        Formatted address, latitude, and longitude.
    """
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        return "Error: GOOGLE_MAPS_API_KEY environment variable is not set."

    try:
        encoded_addr = urllib.parse.quote(address)
        url = f"https://maps.googleapis.com/maps/api/geocode/json?address={encoded_addr}&key={api_key}"

        req = urllib.request.Request(url, headers={"User-Agent": "RecipeAssistant/1.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        results = data.get("results", [])
        if not results:
            return f"No geocoding results found for address '{address}'."

        first = results[0]
        formatted_address = first.get("formatted_address", address)
        lat = first.get("geometry", {}).get("location", {}).get("lat")
        lng = first.get("geometry", {}).get("location", {}).get("lng")

        return (
            f"📍 Geocoded Result:\n"
            f"Address: {formatted_address}\n"
            f"Latitude: {lat}\n"
            f"Longitude: {lng}"
        )
    except Exception as e:
        return f"Error executing Geocoding API call: {e}"


def find_nearby_places(query: str) -> str:
    """Find nearby places or points of interest of a given type or search query using Google Places API (New).

    Args:
        query: The place search query (e.g. 'parks near Seattle', 'grocery stores in Italian Quarter').

    Returns:
        List of matching places with name, formatted address, and coordinates.
    """
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        return "Error: GOOGLE_MAPS_API_KEY environment variable is not set."

    try:
        url = "https://places.googleapis.com/v1/places:searchText"
        payload = json.dumps({"textQuery": query}).encode("utf-8")

        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.location",
            "User-Agent": "RecipeAssistant/1.0",
        }

        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        places = data.get("places", [])
        if not places:
            return f"No places found matching query '{query}'."

        results = []
        for p in places[:5]:  # Return top 5
            name = p.get("displayName", {}).get("text", "Unknown Name")
            addr = p.get("formattedAddress", "No address provided")
            loc = p.get("location", {})
            lat = loc.get("latitude")
            lng = loc.get("longitude")
            results.append(
                f"• Name: {name}\n  Address: {addr}\n  Location: ({lat}, {lng})"
            )

        return f"🗺️ Places found for '{query}':\n\n" + "\n\n".join(results)
    except Exception as e:
        return f"Error executing Places API call: {e}"
