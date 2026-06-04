import requests
from bs4 import BeautifulSoup

def extract_real_name_from_instagram(username):
    # Get basic profile info
    url = f"https://www.instagram.com/{username}/?__a=1"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        full_name = data["graphql"]["user"]["full_name"]
        
        # Additional checks
        bio = data["graphql"]["user"]["biography"]
        posts = data["graphql"]["user"]["edge_owner_to_timeline_media"]["edges"]
        
        # Look for location tags
        locations = []
        for post in posts[:10]:  # Check recent posts
            shortcode = post["node"]["shortcode"]
            shortcode_url = f"https://www.instagram.com/p/{shortcode}/"
            shortcode_resp = requests.get(shortcode_url)
            soup = BeautifulSoup(shortcode_resp.text, "html.parser")
            loc_elem = soup.find("a", class_="_a9zc")
            if loc_elem:
                locations.append(loc_elem.text)
        
        return {
            "name": full_name,
            "bio_keywords": [kw for kw in ["school", "university", "college"] if kw in bio.lower()],
            "likely_locations": locations[:3]
        }
    
    return None
