
def fetch_raw_instagram_data(username: str) -> dict:
    """
    A mock function that simulates collecting data from an Instagram profile.
    Returns hardcoded data based on the passed name.
    """
    #We remove the @ sign from the name for easier comparison.
    clean_name = username.replace("@", "").lower().strip()

    #Scenario 1: A lover of detectives and mysteries
    if "marina" in clean_name or "detective" in clean_name:
        return {
            "username": username,
            "bio": "Psychology | Travel | Coffee Lover | Searching for mysteries",
            "recent_posts": [
                "Just arrived in Paris! The old gothic architecture here is mesmerizing, but the true spirit lies in the city's hidden noir stories.",
                "Reading 'The Girl with the Dragon Tattoo' tonight. I absolutely adore sharp plot twists where you can't guess the killer until the very end! 🕵️‍♀️",
                "Perfect Friday evening plan: order some fresh sushi and watch a show that gives you goosebumps."
            ]
        }

    #Scenario 2: The Sci-Fi and Technology Enthusiast
    elif "alice" in clean_name or "cyber" in clean_name:
        return {
            "username": username,
            "bio": "Tech Evangelist | Sci-Fi Geek  | Cyberpunk aesthetic",
            "recent_posts": [
                "Attended the new AI conference today. The future is closer than we think! Virtual reality is changing everything.",
                "Re-reading Isaac Asimov. Space, robots, and deep philosophical questions about human nature. Best combo.",
                "Looking for a mind-bending show to watch tonight. Something like a techno-thriller."
            ]
        }

    # Default script (If you entered any other name)
    else:
        return {
            "username": username,
            "bio": "Just a happy girl | Life is beautiful ",
            "recent_posts": [
                "Walking in the park, enjoying the sunny day and warm weather.",
                "Had a great dinner with my friends tonight. Laughing constantly!",
                "What is your favorite romantic TV show to watch on a weekend?"
            ]
        }