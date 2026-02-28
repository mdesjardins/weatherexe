# Weather Forecast App

A simple Flask web application that requests the user's location and displays current weather conditions and a 7-day forecast using the Open Meteo API.

## Features

- Requests user location on page load
- Displays current temperature and wind speed
- Shows 7-day weather forecast with high/low temperatures
- Error handling for location denial and API failures

## Requirements

- Python 3.11 or later
- `uv` package manager (recommended) or `pip`

## Installation

### Using uv (Recommended)

1. Install `uv` if you haven't already:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. Install dependencies:
   ```bash
   uv pip install -r requirements.txt
   ```

   This will automatically create and use a virtual environment managed by `uv`.

3. To run the app with uv:
   ```bash
   uv run app.py
   ```

   Or activate the virtual environment manually:
   ```bash
   source .venv/bin/activate  # On Linux/Mac
   ```

### Using pip

1. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

1. Make sure your virtual environment is activated (if using pip).

2. Run the Flask application:
   ```bash
   python app.py
   ```

   Or with uv (no need to activate venv):
   ```bash
   uv run app.py
   ```

3. Open your browser and navigate to `http://localhost:5000`

4. Allow location access when prompted to see the weather forecast.

## Project Structure

```
weatherexe/
├── app.py              # Main Flask application
├── templates/          # Jinja2 HTML templates
│   ├── index.html      # Root page (requests location)
│   ├── weather.html    # Weather display page
│   ├── no_location.html # Location denied page
│   └── error.html      # Error page
├── static/             # Static files
│   └── style.css       # Stylesheet
├── pyproject.toml      # uv dependency management
├── requirements.txt    # pip dependency management
└── README.md           # This file
```

## Deployment

### Deploying to Fly.io

1. Install the Fly CLI:
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. Login to Fly.io:
   ```bash
   fly auth login
   ```

3. Launch your app:
   ```bash
   fly launch
   ```

4. Follow the prompts to configure your app. The `fly.toml` file will be created automatically.

### Deploying to DigitalOcean Droplet

1. Set up a Ubuntu droplet on DigitalOcean.

2. SSH into your droplet and install Python and necessary tools:
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv nginx -y
   ```

3. Clone your repository or upload files to the droplet.

4. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt gunicorn
   ```

5. Run with Gunicorn:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

6. Configure Nginx as a reverse proxy (optional but recommended for production).

## Development

The application runs in debug mode by default when running `app.py` directly. For production deployments, ensure debug mode is disabled and use a production WSGI server like Gunicorn.

## License

This project is open source and available for personal use and modification.

