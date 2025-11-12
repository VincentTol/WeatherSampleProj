import urllib.request
import urllib.parse
import json
from urllib.error import HTTPError, URLError
import os
from dotenv import load_dotenv

# Used Python package dot env to manage environment variables
load_dotenv()

API_KEY = os.getenv("API_KEY")
GET_CITY_BASE_URL = "http://api.openweathermap.org/geo/1.0/direct"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
# Dictionary to store favourite cities with normalized city name (lowercase) as key
favourites = {}  # map normalized city -> weather_details
MAX_FAVOURITES = 3

def fetch_json(url, params):
    # Helper to perform GET request and return parsed JSON using urllib.
    query = urllib.parse.urlencode(params)
    full_url = f"{url}?{query}"
    try:
        with urllib.request.urlopen(full_url) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw)
    except HTTPError as e:
        print(f"HTTP error: {e.code} - {e.reason}")
    except URLError as e:
        print(f"Network error: {e.reason}")
    except json.JSONDecodeError:
        print("Failed to decode JSON from response.")
    return None

def get_city(city):
    # Validate city name and retrieve geographic coordinates via OpenWeather geocoding API.
    if not city:
        print("No city entered.")
        return None

    params = {"q": city, "limit": 1, "appid": API_KEY}
    data = fetch_json(GET_CITY_BASE_URL, params)
    if not data:
        print("City not found. Please try enter a city again.")
        return None

    # Return first result containing latitude, longitude, and city name
    return data[0]

def get_weather(city):
    # Fetch current weather details for a city from OpenWeather API using urllib.
    # First validates the city exists, then retrieves weather data.
    response = get_city(city)  # Ensure city is valid and return longitude and latitude
    
    if not response:
        return None

    # Unit is metric for Celsius
    params = {"lat": response.get("lat"), "lon": response.get("lon"), "appid": API_KEY, "units": "metric"}
    data = fetch_json(BASE_URL, params)
    if not data:
        return None
    try:
        # Extract relevant weather information from API response
        weather_details = {
            "City": data.get("name", response.get("name")),
            "Temperature": f"{data['main']['temp']} °C" if "main" in data and "temp" in data["main"] else "N/A",
            "Weather": data.get("weather", [{}])[0].get("description", "N/A"),
            "Humidity": f"{data['main']['humidity']}%" if "main" in data and "humidity" in data["main"] else "N/A",
            "Wind Speed": f"{data['wind']['speed']} m/s" if "wind" in data and "speed" in data["wind"] else "N/A"
        }
        return weather_details
    except Exception:
        print("Unexpected response from API.")
        return None

def print_weather(weather):
    # Nicely print weather details in a formatted box.
    if weather:
        print("x" * 40)
        for key, value in weather.items():
            print(f"{key}: {value}")
        print("x" * 40)

def add_to_favourites(city, weather_details):
    # Add a city to the favourites dict with its weather details.
    # Prevents duplicates and enforces MAX_FAVOURITES limit.
    if not weather_details:
        print("No weather details to add.")
        return

    # Extract city name from weather details (canonical name from API)
    city_name = weather_details.get("City", city).strip()
    # Create normalized key (lowercase) for case-insensitive duplicate checking
    key = city_name.lower()

    # Check if city already exists in favourites (case-insensitive)
    if key in favourites:
        print(f"{city_name} is already in your favourites.")
        return

    # Enforce maximum favourite cities limit
    if len(favourites) >= MAX_FAVOURITES:
        print(f"You can only have {MAX_FAVOURITES} favourite cities. Replace one first.")
        update_favourites()
        return

    # Ensure stored weather has canonical city name from API
    weather_details["City"] = city_name
    # Store city with full weather details using normalized key
    favourites[key] = weather_details
    print(f"{city_name} added to favourites!")
    return

def list_favourites():
    # List all favourite cities with their current weather.
    if not favourites:
        print("No favourite cities yet.")
        return
    # Iterate through stored weather details and display each city
    for weather in favourites.values():
        print_weather(weather)

def update_favourites():
    # Remove a city from favourites and add a new one.
    if not favourites:
        print("No favourite cities to remove.")
        return
    # Convert dict to list of tuples to allow indexed selection
    items = list(favourites.items())  # [(key, weather_details), ...]
    print("Current favourites:")
    # Display numbered list of favourite cities
    for i, (_, weather) in enumerate(items, start=1):
        print(f"{i}. {weather.get('City', 'Unknown')}")
    try:
        choice = int(input("Enter the number of the city to remove: "))
        if 1 <= choice <= len(items):
            # Get the key and weather details of the selected city
            removed_key, removed_weather = items[choice - 1]
            # Remove from favourites dict using the normalized key
            favourites.pop(removed_key, None)
            print(f"Removed {removed_weather.get('City', removed_key)} from favourites.")
            # Prompt user to add a new city to replace the removed one
            new_city = input("Enter a new city to add to favourites: ").strip()
            # Fetch weather for new city and add it
            weather = get_weather(new_city)
            add_to_favourites(new_city, weather)
        else:
            print("Invalid choice.")
    except ValueError:
        print("Please enter a valid number.")

def main():
    # Main command-line interface loop.
    # Displays menu and handles user input for all app features.
    while True:
        print("\nWeather App Menu:")
        print("1. Search for Weather Details of a City")
        print("2. Add a City to Favourites")
        print("3. List Favourite Cities")
        print("4. Update Favourite Cities")
        print("5. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            # Search option: get city name, fetch weather, and display it
            city = input("Enter city name to Search: ").strip()
            weather = get_weather(city)
            print_weather(weather)
        elif choice == "2":
            # Add to favourites option: get city name, fetch weather details, then add
            city = input("Enter city name to Add: ").strip()
            weather = get_weather(city)
            add_to_favourites(city, weather)
        elif choice == "3":
            # List all favourite cities and their weather
            list_favourites()
        elif choice == "4":
            # Update favourites: remove one and add a new one
            update_favourites()
        elif choice == "5":
            # Exit the application
            print("Exiting Weather App. Goodbye!")
            break
        else:
            # Handle invalid menu choice
            print("Invalid choice. Please enter a number from 1 to 5.")

if __name__ == "__main__":
    main()
