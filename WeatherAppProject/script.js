// OpenWeatherMap API Configuration
const API_KEY = window.API_CONFIG?.KEY || '';
const API_BASE_URL = 'https://api.openweathermap.org/data/2.5/weather';
const FORECAST_BASE_URL = 'https://api.openweathermap.org/data/2.5/onecall';

// DOM Elements
const cityInput = document.getElementById('cityInput');
const searchBtn = document.getElementById('searchBtn');
const temperatureEl = document.getElementById('temperature');
const conditionEl = document.getElementById('condition');
const humidityEl = document.getElementById('humidity');
const windEl = document.getElementById('wind');
const pressureEl = document.getElementById('pressure');
const feelsLikeEl = document.getElementById('feelsLike');
const tempCelsiusEl = document.getElementById('tempCelsius');
const errorEl = document.getElementById('error');
const forecastEl = document.getElementById('forecast');

// Event Listeners
searchBtn.addEventListener('click', fetchWeather);
cityInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        fetchWeather();
    }
});

// Fetch weather data from OpenWeatherMap API
async function fetchWeather() {
    const city = cityInput.value.trim();
    
    if (!city) {
        displayError('Please enter a city name');
        return;
    }
    
    if (!API_KEY) {
        displayError('Please set your API key in secrets.js');
        return;
    }

    try {
        errorEl.textContent = '';
        
        const encodedCity = encodeURIComponent(city);
        const url = `${API_BASE_URL}?q=${encodedCity}&appid=${API_KEY}&units=imperial`;
        
        console.debug('Request URL:', url);
        const response = await fetch(url);

        if (!response.ok) {
            let errMsg = `Error: ${response.status}`;
            try {
                const errData = await response.json();
                if (errData && errData.message) {
                    errMsg = `${response.status}: ${errData.message}`;
                }
            } catch (e) {
                // ignore JSON parse errors
            }

            if (response.status === 404) {
                displayError('City not found');
            } else if (response.status === 401) {
                displayError(errMsg || 'Invalid API key');
            } else {
                displayError(errMsg);
            }
            console.error('API error response:', response.status);
            return;
        }

        const data = await response.json();
        updateWeatherDisplay(data);
        // fetch weekly forecast using returned coordinates
        if (data.coord && data.coord.lat && data.coord.lon) {
            fetchForecast(data.coord.lat, data.coord.lon);
        }
        
    } catch (error) {
        displayError('Failed to fetch weather data');
        console.error('Error:', error);
    }
}

// Update the weather display with fetched data
function updateWeatherDisplay(data) {
    const temp = Math.round(data.main.temp);
    const tempC = Math.round((data.main.temp - 32) * 5 / 9);
    const feelsLikeTemp = Math.round(data.main.feels_like);
    const condition = data.weather[0].main;
    const humidity = data.main.humidity;
    const windSpeed = Math.round(data.wind.speed);
    const pressure = data.main.pressure;
    
    temperatureEl.textContent = `${temp}°F`;
    tempCelsiusEl.textContent = `${tempC}°C`;
    feelsLikeEl.textContent = `Feels like: ${feelsLikeTemp}°F`;
    conditionEl.textContent = condition.toUpperCase();
    humidityEl.textContent = `${humidity}%`;
    windEl.textContent = `${windSpeed} mph`;
    pressureEl.textContent = pressure;
}

// Fetch 7-day forecast using One Call API
async function fetchForecast(lat, lon) {
    try {
        const url = `${FORECAST_BASE_URL}?lat=${lat}&lon=${lon}&exclude=minutely,hourly,alerts&units=imperial&appid=${API_KEY}`;
        console.debug('Forecast URL:', url);
        const resp = await fetch(url);
        if (!resp.ok) {
            console.error('Forecast API error', resp.status);
            forecastEl.innerHTML = '';
            return;
        }
        const fdata = await resp.json();
        updateForecastDisplay(fdata);
    } catch (err) {
        console.error('Failed to fetch forecast', err);
        forecastEl.innerHTML = '';
    }
}

function updateForecastDisplay(fdata) {
    if (!fdata || !fdata.daily) {
        forecastEl.innerHTML = '';
        return;
    }

    // Show next 6 days (skip today)
    const days = fdata.daily.slice(1, 7);
    forecastEl.innerHTML = `
        <div class="forecast-title">Weekly Forecast</div>
        <div class="forecast-grid">
            ${days.map(d => {
                const dt = new Date(d.dt * 1000);
                const weekday = dt.toLocaleDateString(undefined, { weekday: 'short' });
                const icon = d.weather && d.weather[0] && d.weather[0].icon ? d.weather[0].icon : '01d';
                const desc = d.weather && d.weather[0] && d.weather[0].description ? d.weather[0].description : '';
                const min = Math.round(d.temp.min);
                const max = Math.round(d.temp.max);
                const iconUrl = `https://openweathermap.org/img/wn/${icon}@2x.png`;

                return `
                    <div class="forecast-day" title="${desc}">
                        <div class="day-name">${weekday}</div>
                        <img class="icon" src="${iconUrl}" alt="${desc}">
                        <div class="temp">${max}° / ${min}°</div>
                    </div>
                `;
            }).join('')}
        </div>
    `;
}

// Display error message
function displayError(message) {
    errorEl.textContent = `⚠ ${message}`;
    temperatureEl.textContent = '--°F';
    tempCelsiusEl.textContent = '--°C';
    feelsLikeEl.textContent = 'Feels like: --°F';
    conditionEl.textContent = '--';
    humidityEl.textContent = '--%';
    windEl.textContent = '-- mph';
    pressureEl.textContent = '--';
}

// Fetch weather on page load when input already contains a city
window.addEventListener('load', () => {
    if (cityInput.value.trim()) {
        fetchWeather();
    }
});
