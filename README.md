
# AgriVision

AgriVision is a web application that helps farmers make better farming decisions using weather forecasts. It provides weather information and practical farming advice based on rainfall, temperature, and wind conditions.

- **Website:** [https://aubinn.tech](https://aubinn.tech)
- **Demo video:** `<https://drive.google.com/file/d/1igMBHo-IKTQmoWO1zV1uJ8IIe1VE8FI0/view?usp=sharing>`
- **Repository:** `<https://github.com/aubin-karaha/Agrivision->`

## Features

- Search weather forecasts by city
- View rainfall, temperature, and wind conditions
- Receive practical farming recommendations
- Filter forecasts by city and advice
- Sort results by date, rainfall, temperature, or wind
- Display weather alerts using the Alerts Only filter
- Receive Telegram notifications for important weather conditions
- Cache API responses to reduce unnecessary requests
- Display loading for each search and error messages if any.

## Technologies

- Python and Flask
- HTML, CSS, and JavaScript
- Gunicorn
- Nginx
- Systemd
- Certbot for HTTPS
- Telegram Bot API

## APIs

AgriVision uses a Open weather 13 API through RapidAPI to retrieve city coordinates and weather forecasts.

- **Weather API:** `[Open Weather 13 on RapidAPI](https://rapidapi.com/worldapi/api/open-weather13)` and **Forecast data format:** [OpenWeatherMap 5 day forecast documentation](https://openweathermap.org/forecast5)
- **Telegram Bot API:** [Official documentation](https://core.telegram.org/bots/api)

API services are provided and maintained by their respective providers.

## Environment Variables

API credentials and configuration are stored in a `.env` file and are excluded from Git.

The application requires:

```
RAPIDAPI_KEY=
WEATHER_HOST=open-weather13.p.rapidapi.com
GEO_URL=https://open-weather13.p.rapidapi.com/city
FORECAST_URL=https://open-weather13.p.rapidapi.com/fivedaysforcast
TELEGRAM_TOKEN=
TELEGRAM_CHAT_ID=
ALERT_CITIES=Kigali

```

Create a `.env` file in the project root and configure these variables before running the application.

## Run Locally

Clone the repository:

```bash
git clone <GITHUB_REPOSITORY_URL>
cd agrivision
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your `.env` file, then start the application:

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000).

## Deployment

AgriVision is deployed on Web01.

| Server | Role | Address |
|---|---|---|
| Web01 | Flask application, Gunicorn and Nginx | `35.176.235.173` |
| Domain | Public application | [aubinn.tech](https://aubinn.tech) |

### Web01 Setup

The application was deployed to `/home/ubuntu/agrivision`.

The deployment involved:

1. Installing Python dependencies and configuring the virtual environment.
2. Creating the `.env` file for application credentials.
3. Running Flask through Gunicorn on `127.0.0.1:8000`.
4. Creating a systemd service to keep Gunicorn running.
5. Configuring Nginx as a reverse proxy to Gunicorn.
6. Configuring HTTPS using Certbot and Let's Encrypt.
7. Testing the application locally and through the public domain.

### Load Balancing

Only Web01 was available for this deployment. Web02 and LB01 were not available due to my mistake, so a multi-server load-balancing configuration could not be implemented or tested.

Nginx on Web01 currently works as a reverse proxy, forwarding incoming requests to the Gunicorn application.


## Telegram Notifications

The `notify.py` script checks weather forecasts for configured cities and sends Telegram notifications when predefined weather conditions require attention.

A cron job runs the notification script every six hours:

```cron
0 */6 * * * cd /home/ubuntu/agrivision && /home/ubuntu/agrivision/venv/bin/python notify.py >> /home/ubuntu/agrivision/alerts.log 2>&1
```

## Challenges

- **API limitations:** Used caching to reduce repeated API requests and stay within free-tier limits.
- **Forecast data:** Switched from current weather information to forecast data to provide useful farming recommendations.
- **Time zones:** Converted UTC timestamps to local dates when grouping forecasts.
- **Flask configuration:** Corrected the project directory structure to ensure Flask could locate its templates and static files.
- **Deployment security:** Moved the `.env` file out of the publicly accessible static directory and restricted its permissions.
- **Infrastructure limitations:** Completed deployment using Web01 because Web02 and LB01 were unavailable.
- **Telegram bot sends alerts in my Telegram chat only since I didn't share its token**
