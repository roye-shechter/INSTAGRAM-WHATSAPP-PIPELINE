# 1. Standard Library Imports
import os
import time
import threading
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 2. Third-Party Imports
import requests
from flask import Flask
app = Flask('')

@app.route('/')
def home():
    return "I am alive!"

def run_flask():
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)

threading.Thread(target=run_flask, daemon=True).start()

# API Configuration
API_KEY = os.environ.get('API_KEY')
API_HOST = "instagram-scraper-stable-api.p.rapidapi.com"
API_URL = "https://instagram-scraper-stable-api.p.rapidapi.com/get_ig_user_stories.php"

DB_FILE = "seen_ids.txt"

GREEN_ID = os.environ.get('GREEN_ID')
GREEN_TOKEN = os.environ.get('GREEN_TOKEN')
GREEN_HOST = os.environ.get('GREEN_HOST')
TARGET_PHONE = os.environ.get('TARGET_PHONE')

def send_whatsapp_media(story_url: str, is_video: bool = False) -> None:

    url = f"{GREEN_HOST}/waInstance{GREEN_ID}/sendFileByUrl/{GREEN_TOKEN}"

    file_name = "story.mp4" if is_video else "story.jpg"

    payload = {
        'chatId': f'{TARGET_PHONE}@c.us',
        'urlFile': story_url,
        'fileName': file_name,
        'caption': '🔔 NEW STORY'
    }

    headers = {'Content-Type': 'application/json'}

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        logging.info(f"✅ SUCCESS: Media sent to WhatsApp!")
    except Exception as e:
        logging.error(f"❌ WhatsApp Error: {e}")

def fetch_latest_stories(username: str) -> list | None:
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

    logging.info(f"Checking stories for: {username}...")

    try:
        response = requests.post(API_URL, data=payload, headers=headers, timeout=30)

        logging.info(f"API Response Status: {response.status_code}")

        response.raise_for_status()

        # Parse the JSON response
        data = response.json()

        # The server returns a list directly when stories are found
        if isinstance(data, list) and len(data) > 0:
            logging.info(f"Success! Found {len(data)} stories.")
            seen_ids = set()

            if os.path.exists(DB_FILE):
                with open(DB_FILE, "r") as file:
                    seen_ids = set(file.read().splitlines())

            for story in data:
                story_id = str(story.get('id'))

                if story_id not in seen_ids:
                    logging.info(f"NEW STORY DETECTED! ID: {story_id}")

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
                        logging.info(f"--> Sending media to WhatsApp: {story_id}...")

                        try:
                            is_vid = (file_ext == ".mp4")
                            send_whatsapp_media(media_url, is_video=is_vid)
                            logging.info(f"✅ Successfully triggered WhatsApp delivery for {story_id}!\n")
                        except Exception as e:
                            logging.error(f"❌ Failed to trigger WhatsApp: {e}\n")
                    else:
                        logging.info("⚠️ Could not find a valid media URL in the API response.\n")

                    logging.info("--> Preparing to send WhatsApp message...\n")

                else:
                    logging.info(f"Story {story_id} is already known. Skipping...")


            return data

        else:
            logging.info("No stories found or the response is empty.")
            return None

    # Catch network-related errors (e.g., no internet, connection timeout)
    except requests.exceptions.RequestException as network_error:
        logging.error(f"Network error occurred: {network_error}")
        return None

    # Catch any other unexpected errors (e.g., bad JSON format from the server)
    except Exception as general_error:
        logging.error(f"An unexpected error occurred: {general_error}")
        return None




if __name__ == "__main__":
    TARGET_USER = os.environ.get('TARGET_USER', 'instegram.whatsup.project')
    logging.info("🚀 Starting Insta-to-WhatsApp Sync Service...")
    logging.info("Press Ctrl+C to stop.\n")

    while True:
        fetch_latest_stories(TARGET_USER)

        logging.info("\n💤 Sleeping for 10 minutes to respect API rate limits...")
        time.sleep(600)