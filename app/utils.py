import requests

ART_API_URL = "https://api.artic.edu/api/v1/artworks"

def check_place_exists(external_id: int) -> bool:
    response = requests.get(f"{ART_API_URL}/{external_id}")
    return response.status_code == 200
