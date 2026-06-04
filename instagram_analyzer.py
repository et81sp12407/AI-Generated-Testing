
import sys
import argparse
import json
import requests
from bs4 import BeautifulSoup


def extract_real_name_from_instagram(username):
    """Extract detailed information from an Instagram account"""
    url = f"https://www.instagram.com/{username}/?__a=1"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        # Extract core information
        user = data["graphql"]["user"]
        
        # Extract bio keywords (potential clues)
        bio_keywords = [kw for kw in 
                       ["school", "university", "college", "university", 
                        "hospital", "medical", "doctor", "law", "engineer",
                        "teacher", "student", "graduate", "alumni"] 
                       if kw in user["biography"].lower()]
        
        # Extract recent locations
        locations = []
        for edge in user["edge_owner_to_timeline_media"]["edges"][:10]:
            shortcode = edge["node"]["shortcode"]
            shortcode_url = f"https://www.instagram.com/p/{shortcode}/"
            shortcode_resp = requests.get(shortcode_url, headers=headers)
            
            if shortcode_resp.status_code == 200:
                soup = BeautifulSoup(shortcode_resp.text, "html.parser")
                loc_elem = soup.find("a", class_="_a9zc")
                if loc_elem and loc_elem.text not in locations:
                    locations.append(loc_elem.text)
                    if len(locations) >= 3:
                        break
        
        return {
            "username": user["username"],
            "full_name": user["full_name"],
            "bio": user["biography"],
            "profile_pic_url": user["profile_pic_url_hd"],
            "is_verified": user["is_verified"],
            "account_created": user["created_at"],
            "bio_keywords": bio_keywords,
            "likely_locations": locations,
            "total_followers": user["edge_followed_by"]["count"],
            "total_following": user["edge_follow"]["count"],
            "total_posts": user["edge_owner_to_timeline_media"]["count"]
        }
    
    except Exception as e:
        return {"error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Analyze Instagram accounts")
    parser.add_argument("username", help="Instagram username to analyze")
    parser.add_argument("-o", "--output", help="Output file path")
    args = parser.parse_args()
    
    print(f"Analyzing Instagram account: @{args.username}")
    result = extract_real_name_from_instagram(args.username)
    
    if "error" in result:
        print(f"Error: {result['error']}")
        sys.exit(1)
    
    # Display results
    print("\n=== ACCOUNT ANALYSIS ===")
    print(f"Username: @{result['username']}")
    print(f"Full Name: {result['full_name']}")
    print(f"Verified: {'Yes' if result['is_verified'] else 'No'}")
    print(f"Account Created: {result['account_created']}")
    print(f"Followers: {result['total_followers']:,}")
    print(f"Following: {result['total_following']:,}")
    print(f"Posts: {result['total_posts']:,}")
    print(f"Bio: {result['bio']}")
    print(f"Keywords: {', '.join(result['bio_keywords'])}")
    print(f"Likely Locations: {', '.join(result['likely_locations'])}")
    
    # Save to file if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\nResults saved to {args.output}")


if __name__ == "__main__":
    main()
