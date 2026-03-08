# Instagram-to-WhatsApp Sync Service 🔄📱

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![Flask](https://img.shields.io/badge/Flask-Lightweight-green.svg)
![Deployment](https://img.shields.io/badge/Deployment-Render-purple.svg)
![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-brightgreen.svg)

> An automated, cloud-native microservice that monitors target Instagram profiles for new Stories and securely forwards the media directly to a WhatsApp chat.

## 📖 Overview
A lightweight Python service designed to bridge Instagram and WhatsApp. Built with a focus on efficient data structures, secure configuration, and resilient cloud deployment. It extracts high-resolution images and videos via RESTful APIs and delivers them in near real-time.

## 🏗️ Architecture & Workflow
1. **Polling Engine:** Periodically fetches data from the RapidAPI Instagram endpoint.
2. **State Management:** Utilizes a Hash Table (`Set` in Python) backed by a local file system to achieve **$O(1)$ constant-time lookups** for duplicate detection.
3. **Media Parsing:** Processes complex JSON payloads to dynamically extract `.mp4` and `.jpg` candidate URLs.
4. **Delivery Pipeline:** Securely triggers the Green-API webhook to push media to the target WhatsApp client.
5. **Keep-Alive Server:** A Flask server runs on a background `daemon` thread to satisfy cloud provider (Render) health checks without blocking the main worker loop.

## 💻 Tech Stack & Core Concepts
* **Language & Frameworks:** Python 3, Flask, `requests`.
* **APIs Integrated:** RapidAPI (Instagram Scraper), Green-API (WhatsApp).
* **Engineering Concepts:** Multithreading, Time Complexity Optimization ($O(1)$ search), Environment Variable Security, REST API integration.

## 🚀 Quick Start / Setup

### Prerequisites
Define the following Environment Variables in your local environment or cloud deployment dashboard:
* `API_KEY`: RapidAPI access key.
* `GREEN_ID` & `GREEN_TOKEN`: Green-API credentials.
* `GREEN_HOST`: Green-API base URL (e.g., `https://7103.api.greenapi.com`).
* `TARGET_PHONE`: WhatsApp number (country code + number).
* `TARGET_USER`: Instagram username to track.

### Running Locally

```bash
git clone https://github.com/royeshechter-source/instagram-to-whatsapp-sync.git
cd instagram-to-whatsapp-sync
pip install requests flask
python main.py
