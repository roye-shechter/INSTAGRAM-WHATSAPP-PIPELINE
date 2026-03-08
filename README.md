# Real-Time Instagram Story to WhatsApp Forwarding Service 🔄

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![Flask](https://img.shields.io/badge/Flask-Lightweight-green.svg)
![Deployment](https://img.shields.io/badge/Deployment-Render-purple.svg)
![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-brightgreen.svg)

> An automated, cloud-native microservice that monitors multiple target Instagram profiles for new Stories and securely forwards them to WhatsApp in near real-time.

## 🎯 Problem
Instagram and WhatsApp are two of the most widely used social platforms, yet they lack a convenient way to synchronize story content between them. 

In many social circles, some users actively use Instagram while others avoid the platform entirely. As a result, important or interesting story content often fails to reach people who only communicate through WhatsApp. Additionally, manually downloading and reposting stories between platforms is inconvenient and time-consuming.

## 💡 Solution
This service acts as a lightweight synchronization bridge. It automatically monitors selected Instagram accounts and forwards newly published story media to WhatsApp — either as Status updates or as Direct Messages — enabling seamless cross-platform content sharing without manual intervention.

## 👥 Target Audience & Use Cases
* **Social Groups & Families:** Seamlessly sharing life updates with relatives or friends who prefer WhatsApp and avoid creating Instagram accounts.
* **Social Media Managers & Agencies:** Automatically distributing cross-platform content to WhatsApp broadcast lists or community groups.
* **Developers & Automation Enthusiasts:** A robust, configuration-driven boilerplate for building advanced content pipelines.

## 🏗️ System Architecture

```text
             +----------------------+
             |   Instagram Stories  |
             |  (RapidAPI Scraper)  |
             +----------+-----------+
                        |
                        v
              +-------------------+
              |   Polling Engine  |
              +---------+---------+
                        |
                        v
              +-------------------+
              |   State Manager   |
              |   (Local DB)      |
              +---------+---------+
                        |
                        v
             +---------------------+
             |  Delivery Pipeline  |
             +---------+-----------+
                       |
        +--------------+--------------+
        |                             |
        v                             v
+---------------+             +---------------+
|  WhatsApp DM  |             |WhatsApp Status|
|  (Green API)  |             |  (Green API)  |
+---------------+             +---------------+
```
## 📖 Overview
A lightweight, highly versatile Python service designed to bridge Instagram and WhatsApp. Built with a focus on efficient data structures, secure configuration management, and resilient cloud deployment. 

**Key Feature:** The service is completely configuration-driven. Using environment-based feature flags, it can dynamically broadcast media to WhatsApp Status, send it as a Direct Message to a specific client, or do both simultaneously - all without altering a single line of code.

## ⚙️ Architecture & Workflow
1. **Polling Engine:** Periodically fetches data for multiple configured targets (`TARGET_USERS`) from the RapidAPI Instagram endpoint.
2. **State Management:** Utilizes a Hash Table (`Set` in Python) backed by a local file system to achieve $O(1)$ constant-time lookups for duplicate detection.
3. **Media Parsing:** Processes complex JSON payloads to dynamically extract `.mp4` and `.jpg` candidate URLs.
4. **Versatile Delivery Pipeline:** Evaluates environment flags (`ENABLE_STATUS`, `TARGET_PHONE`) at runtime to route payloads independently, ensuring graceful error handling and system resilience.
5. **Keep-Alive Server:** A Flask server runs on a background `daemon` thread to satisfy cloud provider (Render) health checks without blocking the main worker loop.

## 🧠 Design Decisions
* **Polling over Webhooks:** Instagram does not provide public story webhooks, therefore a polling architecture was implemented to ensure near real-time updates.
* **Set-based State Management:** Story IDs are stored in a Python Set to guarantee constant-time duplicate detection and prevent redundant processing.
* **Environment-based Configuration:** All behavior is controlled via environment variables to enable safe cloud deployment and feature toggling without code changes.
## 📊 Observability
The service includes built-in observability features to ensure reliable production monitoring:
* **Structured Logging:** Detailed execution logs for tracking system behavior, API responses, and delivery status.
* **Processing Metrics:** Continuous logging of story handling statistics (e.g., duplicate detection rates, media types).
* **Health Check Endpoint:** A lightweight Flask route (`/`) serving as a keep-alive and readiness probe for cloud platforms like Render.
## 💻 Tech Stack & Core Concepts
* **Language & Frameworks:** Python 3, Flask, `requests`.
* **APIs Integrated:** RapidAPI (Instagram Scraper), Green-API (WhatsApp).
* **Engineering Concepts:** Configuration-Driven Architecture (Feature Flags), Multi-target Monitoring, Time Complexity Optimization ($O(1)$ search), Environment Variable Security, REST API integration.

## 🚀 Quick Start / Setup

### Prerequisites
Define the following Environment Variables in your local environment or cloud deployment dashboard:

| Variable | Description | Required / Default |
|----------|-------------|--------------------|
| `API_KEY` | RapidAPI access key. | Required |
| `GREEN_ID` | Green-API instance ID. | Required |
| `GREEN_TOKEN` | Green-API authentication token. | Required |
| `GREEN_HOST` | Base URL for Green-API (e.g., `https://7103...`). | Required |
| `TARGET_USERS` | Comma-separated list of IG accounts (e.g., `user1,user2`). | Required |
| `TARGET_PHONE` | WhatsApp number to receive DMs (country code + number). | Optional (Leave empty to disable) |
| `ENABLE_STATUS`| Set to `True` to enable publishing to WhatsApp Status. | Optional (Default: `False`) |

### Running Locally

    git clone https://github.com/royeshechter-source/instagram-to-whatsapp-sync.git
    cd instagram-to-whatsapp-sync
    pip install requests flask
    python main.py



