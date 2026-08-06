# Weather App

A small, client-side weather app that fetches current conditions and a 7-day forecast from OpenWeatherMap and displays them in the browser.

## Files
- `index.html` — app UI
- `script.js` — main JavaScript that calls the OpenWeatherMap API
- `style.css` — styles

## Prerequisites
- A modern browser (Chrome, Edge, Firefox, Safari)
- A free OpenWeatherMap API key (see Setup)
- A simple HTTP server to serve files locally (recommended)

## Setup
1. Get an API key from OpenWeatherMap: https://openweathermap.org/api
2. Create a file named `secrets.js` in the project root (same folder as `index.html`) with the following content:

```js
window.API_CONFIG = {
  KEY: 'YOUR_OPENWEATHERMAP_API_KEY'
};
```

Note: `script.js` reads the key from `window.API_CONFIG.KEY` or from a `secrets.js` file. Do not commit your real API key to version control.

## Run locally
Serve the project folder with a simple HTTP server and open `index.html` in your browser. Examples:

Python 3 (built-in):

```bash
python -m http.server 8000
# then open http://localhost:8000 in your browser
```

Node (http-server):

```bash
npm install -g http-server
http-server -p 8000
# then open http://localhost:8000
```

VS Code: Install the Live Server extension and choose `Open with Live Server`.

## Usage
- Open the app in your browser.
- Type a city name into the search box and press Enter or click Search.
- The app shows current temperature, condition, humidity, wind, pressure, and a 6-day forecast.

## Configuration
- By default the app uses imperial units (°F). To change to metric (°C), edit `script.js` and replace `units=imperial` with `units=metric` in the API request URLs.
- API base URLs are defined near the top of `script.js` if you need to change endpoints.

## Troubleshooting
- If you see `Invalid API key` or a 401 error: verify your key in `secrets.js` and check the browser console for the exact message.
- If a city is not found: check spelling or try a different location; a 404 will be shown for unknown names.
- If requests fail when opening `index.html` directly from the file system (`file://`), run a local HTTP server — some browsers block fetch requests from `file://` origins.
- Check the browser console (Developer Tools) for network requests and error details.

## Development notes
- The app calls the OpenWeatherMap current weather and One Call APIs from `script.js`.
- Forecast icons are loaded from OpenWeatherMap's icon URLs.

## Contributing
Feel free to open issues or pull requests. For quick improvements: better error handling, mobile styling, or caching responses.

## License
This project is provided as-is. Use and modify freely.