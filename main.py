"""
Instagram-to-WhatsApp Media Pipeline
------------------------------------
A robust automation service designed to monitor Instagram stories in real-time
and synchronize media content to WhatsApp via Green-API.

Key Technical Features:
- Real-time Scraper: Integration with RapidAPI for dynamic story fetching.
- Cloud-Ready Infrastructure: Built-in Flask health-check server to ensure 24/7
  uptime on cloud platforms like Render.
- Optimized Logic: O(1) duplicate detection using local state tracking to
  prevent redundant notifications.
- Multi-threaded Architecture: Concurrent execution of the polling loop and
  the web server.
- Secure Configuration: Fully driven by environment variables for API keys
  and target credentials.

Developed by: Roye Schechter
"""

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

# Initialize Flask app for health checks (e.g., Render cloud deployment)
app = Flask('')

@app.route('/')
def home():
    return "I am alive!"

def run_flask():
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)

# Start the keep-alive server in a background daemon thread
threading.Thread(target=run_flask, daemon=True).start()

# --- API Configuration & Environment Variables ---

# RapidAPI Configuration (Instagram Scraper)#
API_KEY = os.environ.get('API_KEY')
API_HOST = "instagram-scraper-stable-api.p.rapidapi.com"
API_URL = "https://instagram-scraper-stable-api.p.rapidapi.com/get_ig_user_stories.php"

# Local storage for tracking processed stories (O(1) duplicate detection)
DB_FILE = "seen_ids.txt"

# Green-API Configuration (WhatsApp)
GREEN_ID = os.environ.get('GREEN_ID')
GREEN_TOKEN = os.environ.get('GREEN_TOKEN')
GREEN_HOST = os.environ.get('GREEN_HOST')

# --- Feature Flags & Targeting ---
TARGET_PHONE = os.environ.get('TARGET_PHONE', '').strip()

# List of Instagram usernames to track
TARGET_USERS_STR = os.environ.get('TARGET_USERS', 'instagram.whatsup.project')
TARGET_USERS_LIST = [user.strip() for user in TARGET_USERS_STR.split(',')]

# Toggle for publishing to WhatsApp Status (Defaults to False)
ENABLE_STATUS = os.environ.get('ENABLE_STATUS', 'False').lower() == 'true'

def send_whatsapp_media(story_url: str, is_video: bool = False) -> None:
    """
        Pushes media to WhatsApp via Green-API based on enabled feature flags.
        Supports both Status uploads and Direct Messages independently.
    """
    url = f"{GREEN_HOST}/waInstance{GREEN_ID}/sendFileByUrl/{GREEN_TOKEN}"
    file_name = "story.mp4" if is_video else "story.jpg"
    headers = {'Content-Type': 'application/json'}
    # Action 1: Publish to WhatsApp Status (If enabled via env variable)
    if ENABLE_STATUS:
        payload_status = {
            'chatId': 'status@broadcast',
            'urlFile': story_url,
            'fileName': file_name,
            'caption': '🔔 NEW STORY'
        }
        try:
            logging.info("Attempting to publish to WhatsApp Status...")
            response_status = requests.post(url, json=payload_status, headers=headers)
            response_status.raise_for_status()
            logging.info("✅ SUCCESS: Media published to WhatsApp Status!")
        except Exception as e_status:
            logging.error(f"❌ Status upload failed. Error: {e_status}")

    # Action 2: Send as Direct Message (If a target phone is configured)
    if TARGET_PHONE:
        payload_dm = {
            'chatId': f'{TARGET_PHONE}@c.us',
            'urlFile': story_url,
            'fileName': file_name,
            'caption': '🔔 NEW STORY'
        }
        try:
            logging.info(f"Attempting to send Direct Message to {TARGET_PHONE}...")
            response_dm = requests.post(url, json=payload_dm, headers=headers)
            response_dm.raise_for_status()
            logging.info("✅ SUCCESS: Media sent as Direct Message!")
        except Exception as e_dm:
            logging.error(f"❌ WhatsApp Direct Message Error: {e_dm}")

def fetch_latest_stories(username: str) -> list | None:
    """
    Fetches the latest Instagram stories for a given user using RapidAPI.
    Handles network errors gracefully and processes media dynamically.
    """
    # Set up the headers for RapidAPI authentication
    headers = {
        "x-rapidapi-key": API_KEY,
        "x-rapidapi-host": API_HOST
    }

    payload = {
        "username_or_url": username
    }

    logging.info(f"Checking stories for: {username}...")

    try:
        response = requests.post(API_URL, data=payload, headers=headers, timeout=30)
        logging.info(f"API Response Status: {response.status_code}")
        response.raise_for_status()
        data = response.json()

        if isinstance(data, list) and len(data) > 0:
            logging.info(f"Success! Found {len(data)} stories.")
            seen_ids = set()

            # Load previously processed story IDs
            if os.path.exists(DB_FILE):
                with open(DB_FILE, "r") as file:
                    seen_ids = set(file.read().splitlines())

            for story in data:
                story_id = str(story.get('id'))

                if story_id not in seen_ids:
                    logging.info(f"NEW STORY DETECTED! ID: {story_id}")

                    # Mark story as seen
                    with open(DB_FILE, "a") as file:
                        file.write(story_id + "\n")

                    media_url = None
                    file_ext = ".jpg"  # Default to image extension

                    # Extract video URL if available
                    if 'video_versions' in story and story['video_versions']:
                        media_url = story['video_versions'][0].get('url')
                        file_ext = ".mp4"

                    # Extract high-res image URL fallback
                    elif 'image_versions2' in story and 'candidates' in story['image_versions2']:
                        candidates = story['image_versions2'].get('candidates', [])
                        if candidates:
                            media_url = candidates[0].get('url')

                    # Trigger WhatsApp delivery pipeline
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
    logging.info("🚀 Starting Insta-to-WhatsApp Sync Service...")
    logging.info("Press Ctrl+C to stop.\n")

    # Infinite polling loop for continuous server operation
    while True:
        for target_user in TARGET_USERS_LIST:
            fetch_latest_stories(target_user)
            time.sleep(5)

        logging.info("\n💤 Finished current batch. Sleeping for 10 minutes...")
        time.sleep(600)