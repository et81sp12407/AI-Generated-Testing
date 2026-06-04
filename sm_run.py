# Import the function
from instagram_user_info import extract_real_name_from_instagram

# Run the analysis
username = "target_username"
result = extract_real_name_from_instagram(username)

if result:
    print(f"Name: {result['name']}")
    print(f"Bio Keywords: {result['bio_keywords']}")
    print(f"Likely Locations: {result['likely_locations']}")
else:
    print("Could not extract information")
