import requests

API_KEY = "880c6ee31dmsh7ca4c80d8eeb994p1b7e10jsn55bf47830e07"
API_HOST = "instagram-scraper-stable-api.p.rapidapi.com"


def get_insta_post_data(post_url):
    # חילוץ ה-shortcode מהלינק
    shortcode = post_url.split("/")[-2]

    # עדכון הכתובת לפי התיעוד באתר
    url = "https://instagram-scraper-stable-api.p.rapidapi.com/post_info"
    querystring = {"shortcode": shortcode}

    headers = {
        "x-rapidapi-key": API_KEY,
        "x-rapidapi-host": API_HOST
    }

    print(f"🚀 Fetching data for: {shortcode}...")
    response = requests.get(url, headers=headers, params=querystring)

    if response.status_code == 200:
        data = response.json()
        # ניסיון חילוץ גמיש של הטקסט
        caption = data.get('data', {}).get('caption', {}).get('text', 'No text found')
        print("✅ Success!")
        print(f"Post Content: {caption}")
        return caption
    else:
        print(f"❌ Error {response.status_code}: Something went wrong with the URL.")
        # הדפסת התשובה מהשרת כדי להבין מה הכתובת הנכונה אם זה שוב נכשל
        print(f"Server response: {response.text}")
        return None


test_link = "https://www.instagram.com/p/C_m_X6fM7Wf/"
get_insta_post_data(test_link)