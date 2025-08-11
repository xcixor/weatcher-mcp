import json
import os
import random
import httpx
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize FastMCP server
server = FastMCP("test")

async def get_coordinates(location: str) -> tuple[float, float] | None:
    """Get latitude and longitude for a location using OpenWeatherMap Geocoding API."""
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        return None
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"http://api.openweathermap.org/geo/1.0/direct?q={location}&limit=1&appid={api_key}"
            )
            if response.status_code == 200:
                data = response.json()
                if data:
                    return data[0]["lat"], data[0]["lon"]
    except Exception:
        pass
    return None

@server.tool()
async def get_weather(location: str) -> str:
    """Get weather for a location using OpenWeatherMap API.

    Args:
        location: Location to get weather for, e.g., city name, state, or coordinates
    
    """
    if not location:
        return "Location is required."
    
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    
    # If no API key is configured, return mock data
    if not api_key or api_key == "your_api_key_here":
        conditions = ["Sunny", "Rainy", "Cloudy", "Snowy"]
        weather = {
            "location": location,
            "temperature": f"{random.randint(10, 90)}°F",
            "condition": random.choice(conditions),
            "note": "Using mock data - please configure OPENWEATHERMAP_API_KEY in .env file"
        }
        return json.dumps(weather, ensure_ascii=False, indent=2)
    
    # Get coordinates for the location
    coordinates = await get_coordinates(location)
    if not coordinates:
        return json.dumps({
            "error": f"Could not find coordinates for location: {location}",
            "note": "Please check the location name and API key"
        }, indent=2)
    
    lat, lon = coordinates
    
    try:
        async with httpx.AsyncClient() as client:
            # Using the free Current Weather API instead of One Call API 3.0
            # One Call API 3.0 requires a subscription
            response = await client.get(
                f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract relevant weather information
                weather_info = {
                    "location": f"{data['name']}, {data['sys']['country']}",
                    "coordinates": {"lat": lat, "lon": lon},
                    "temperature": f"{data['main']['temp']}°C ({data['main']['temp'] * 9/5 + 32:.1f}°F)",
                    "feels_like": f"{data['main']['feels_like']}°C",
                    "condition": data['weather'][0]['main'],
                    "description": data['weather'][0]['description'],
                    "humidity": f"{data['main']['humidity']}%",
                    "pressure": f"{data['main']['pressure']} hPa",
                    "wind_speed": f"{data['wind'].get('speed', 'N/A')} m/s",
                    "visibility": f"{data.get('visibility', 'N/A')} meters",
                    "timestamp": data['dt']
                }
                
                return json.dumps(weather_info, ensure_ascii=False, indent=2)
            else:
                return json.dumps({
                    "error": f"Weather API request failed with status {response.status_code}",
                    "message": response.text
                }, indent=2)
                
    except Exception as e:
        return json.dumps({
            "error": f"Failed to fetch weather data: {str(e)}",
            "location": location
        }, indent=2)

@server.prompt()
async def weather_summary(location: str) -> str:
    """Generate a weather summary for a location.
    
    Args:
        location: The location to get weather summary for
    """
    return f"Please provide a detailed weather summary for {location}, including current conditions, forecast, and any weather advisories."

@server.prompt()
async def travel_advice() -> str:
    """Get travel advice based on weather conditions."""
    return "Based on the current weather conditions, provide travel advice including what to pack, best times to travel, and any precautions to take."

@server.prompt()
async def code_review(code: str, language: str = "python") -> str:
    """Review code and provide feedback.
    
    Args:
        code: The code to review
        language: Programming language of the code
    """
    return f"Please review this {language} code and provide feedback on:\n1. Code quality and style\n2. Potential bugs or issues\n3. Performance improvements\n4. Best practices\n\nCode:\n```{language}\n{code}\n```"
