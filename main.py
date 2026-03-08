import requests
import os
import time
from flask import Flask
import threading

app = Flask('')

@app.route('/')
def home():
    return "I am alive!"

def run_flask():
    app.run(host='0.0.0.0', port=10000)

# הפעלת שרת הדמה בשרשור נפרד כדי שלא יעצור את הבוט
threading.Thread(target=run_flask).start()

# API Configuration
API_KEY = "YOUR_RAPIDAPI_KEY_HERE"
API_HOST = "instagram-scraper-stable-api.p.rapidapi.com"
API_URL = "https://instagram-scraper-stable-api.p.rapidapi.com/get_ig_user_stories.php"

DB_FILE = "seen_ids.txt"

GREEN_ID = "YOUR_GREEN_ID_HERE"
GREEN_TOKEN = "YOUR_GREEN_TOKEN_HERE"


def upload_to_whatsapp_status(file_path):
    url = f"https://7103.api.greenapi.com/waInstance{GREEN_ID}/sendFileByUpload/{GREEN_TOKEN}"

    payload = {
        'chatId': 'status@broadcast',
        'caption': 'Auto-Synced from Instagram 🔄'
    }

    try:
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, data=payload, files=files)
            response.raise_for_status()
            print(f"✅ SUCCESS: {file_path} uploaded to WhatsApp Status!")
    except Exception as e:
        print(f"❌ WhatsApp Upload Error: {e}")

def fetch_latest_stories(username):
    """
    Fetches the latest Instagram stories for a given user using RapidAPI.
    Handles network errors gracefully.
    """
    # Set up the headers for RapidAPI authentication
    headers = {
        "x-rapidapi-key": API_KEY,
        "x-rapidapi-host": API_HOST
    }

    # Set up the payload. Note: The API specifically requires 'username_or_url'
    payload = {
        "username_or_url": username
    }

    print(f"Checking stories for: {username}...")

    try:
        # Send the POST request to the API
        response = requests.post(API_URL, data=payload, headers=headers)

        # Automatically trigger an exception if the HTTP request failed (e.g., 404, 500)
        response.raise_for_status()

        # Parse the JSON response
        data = response.json()

        # The server returns a list directly when stories are found
        if isinstance(data, list) and len(data) > 0:
            print(f"Success! Found {len(data)} stories.")
            seen_ids = []

            if os.path.exists(DB_FILE):
                with open(DB_FILE, "r") as file:
                    seen_ids = file.read().splitlines()

            for story in data:
                story_id = str(story.get('id'))

                if story_id not in seen_ids:
                    print(f"NEW STORY DETECTED! ID: {story_id}")

                    with open(DB_FILE, "a") as file:
                        file.write(story_id + "\n")

                    media_url = None
                    file_ext = ".jpg"  # Default to image extension

                    # 1. Check if the story is a video
                    if 'video_versions' in story and story['video_versions']:
                        media_url = story['video_versions'][0].get('url')
                        file_ext = ".mp4"

                    # 2. Check if the story is an image
                    elif 'image_versions2' in story and 'candidates' in story['image_versions2']:
                        candidates = story['image_versions2'].get('candidates', [])
                        if candidates:
                            # Take the first URL (usually the highest quality)
                            media_url = candidates[0].get('url')

                    # 3. Download the file if a URL was found
                    if media_url:
                        file_name = f"story_{story_id}{file_ext}"
                        print(f"--> Downloading media file: {file_name}...")

                        try:
                            # Make a GET request to fetch the actual image/video data
                            media_response = requests.get(media_url)
                            media_response.raise_for_status()

                            # Write the binary data to a file on your disk
                            with open(file_name, "wb") as media_file:
                                media_file.write(media_response.content)

                            upload_to_whatsapp_status(file_name)

                            print(f"✅ Successfully saved {file_name} to your PyCharm project folder!\n")

                        except Exception as e:
                            print(f"❌ Failed to download media: {e}\n")
                    else:
                        print("⚠️ Could not find a valid media URL in the API response.\n")

                    print("--> Preparing to send WhatsApp message...\n")

                else:
                    print(f"Story {story_id} is already known. Skipping...")


            return data

        else:
            print("No stories found or the response is empty.")
            return None

    # Catch network-related errors (e.g., no internet, connection timeout)
    except requests.exceptions.RequestException as network_error:
        print(f"Network error occurred: {network_error}")
        return None

    # Catch any other unexpected errors (e.g., bad JSON format from the server)
    except Exception as general_error:
        print(f"An unexpected error occurred: {general_error}")
        return None


if __name__ == "__main__":
    TARGET_USER = "instegram.whatsup.project"

    print("🚀 Starting Insta-to-WhatsApp Sync Service...")
    print("Press Ctrl+C to stop.\n")

    while True:
        fetch_latest_stories(TARGET_USER)

        print("\n💤 Sleeping for 10 minutes to respect API rate limits...")
        time.sleep(600)