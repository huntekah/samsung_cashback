# Samsung Cashback Promo Monitor

This project monitors the Samsung Poland promotions page for new cashback offers, scrapes product prices from various e-commerce sites, and sends alerts for high-value deals. It also provides a simple web UI for viewing current promotions and price history.

## Features
- Monitors Samsung Poland's promo page for new cashback offers
- Scrapes prices from x-kom, RTV Euro AGD, MediaMarkt, MediaExpert, and Samsung Shop
- Sends notifications via console, email, and Telegram (configurable)
- Prevents duplicate alerts and tracks price history
- Simple web UI for live promo and price viewing
- Dockerized for easy deployment

## Project Structure
```
├── src/                # Main application code
│   ├── main.py         # Orchestration logic
│   ├── scraper.py      # Web scraping logic
│   ├── notifier.py     # Notification system
│   ├── database.py     # Promo and price history database
│   ├── throttle.py     # Throttling utility
│   └── ui_server.py    # Web UI server
├── test/               # (To be filled with tests)
├── app_runner.py       # Entry point
├── config.json         # Configuration file
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker build file
├── docker-compose.yml  # Docker Compose config
├── ui.html             # Web UI HTML
└── README.md           # This file
```

## Usage

### 1. Configure
Edit `config.json` with your email, Telegram, and other settings.

### 2. Run with Docker
```
docker-compose up --build
```

### 3. Run Locally
```
pip install -r requirements.txt
python app_runner.py
```

### 4. Access the Web UI
Visit [http://localhost:8080](http://localhost:8080) in your browser.

## Customization
- Add or adjust retailer parsing logic in `src/scraper.py` as needed.
- Add tests in the `test/` directory.

## License
MIT
