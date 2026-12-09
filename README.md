# Sunrise Status Dashboard

A lightweight Flask-based status dashboard for a Raspberry Pi.  
It monitors the Raspberry Pi system, Internet connectivity, a custom Sunrise Lamp API, and a Kavita media server.

The dashboard is designed for personal use and runs locally on port 5050.

## Features

- Monitors CPU, memory, disk usage, and Raspberry Pi temperature.
- Checks Internet connectivity using `ping`.
- Checks whether the Sunrise Lamp API is responding.
- Displays the lamp state, current colour, automatic sunrise and sunset times.
- Checks Kavita availability, version, and update status.
- Generates an overall status: `Correct`, `Warning`, or `Critical`.
- Saves health-check results to a log file.
- Displays results in a responsive web dashboard.

## Project Structure

```text
sunrise-status-dashboard/
├── app.py               # Flask web server and routes
├── checks.py            # System, Internet, lamp, and Kavita checks
├── templates/
│   └── dashboard.html   # Dashboard page structure
├── static/
│   ├── style.css        # Dashboard styling
│   └── images/          # Images used by the dashboard
├── logs/
│   └── health.log       # Health-check log
├── requirements.txt     # Python dependencies
└── venv/                # Python virtual environment
└── .gitignore           
```

## How It Works

```text
checks.py        → Collects system and service data
app.py           → Runs the checks and sends data to the template
dashboard.html   → Displays the results in the browser
style.css        → Controls the layout, colours, and visual style
```

## Requirements

- Raspberry Pi OS
- Python 3
- Flask
- psutil
- requests
- python-dotenv

## Installation

Clone or copy the project to your Raspberry Pi, then run:

```bash
cd ~/sunrise-status-dashboard
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```bash
nano .env
```

Add your configuration:

```env
SUNRISE_LAMP_URL=http://127.0.0.1:5000/status
KAVITA_URL=http://127.0.0.1:5001
KAVITA_API_KEY=your_kavita_api_key
```

Do not share or commit your `.env` file, as it may contain private API keys.

## Run Manually

```bash
cd ~/sunrise-status-dashboard
source venv/bin/activate
python app.py
```

The dashboard will be available at:

```text
http://127.0.0.1:5050/dashboard
```

## Run as a systemd Service

The dashboard is configured as a systemd service called `sunrise-status`.

Start the service:

```bash
sudo systemctl start sunrise-status
```

Check its status:

```bash
sudo systemctl status sunrise-status
```

Restart it after changing code, HTML, CSS, or configuration:

```bash
sudo systemctl restart sunrise-status
```

View recent service logs:

```bash
sudo journalctl -u sunrise-status -n 40 --no-pager
```

## Quick Health Checks

Check the dashboard API locally:

```bash
curl -s http://127.0.0.1:5050/api/health | python3 -m json.tool
```

Check that the systemd service is running:

```bash
sudo systemctl status sunrise-status
```

View the latest health log entries:

```bash
tail -n 40 logs/health.log
```

## Status Levels

| Status | Meaning |
|---|---|
| `Correct` | Everything is working normally |
| `Warning` | Something needs attention |
| `Critical` | A serious issue has been detected |

<img width="400" height="700" alt="IMG_9295" src="https://github.com/user-attachments/assets/9429b692-38bd-4562-a731-3dc9bf58470c" />

<img width="400" height="700" alt="IMG_9296" src="https://github.com/user-attachments/assets/723e4ba8-0ea4-4b06-a543-422dae4e6e00" />

## Learning

- Building a Flask dashboard with separate routes, checks and templates.
- Collecting system metrics (CPU, memory, disk, temperature) with `psutil`.
- Checking services over HTTP with `requests`, including a Kavita API key kept in `.env`.
- Turning raw results into one overall status (`Correct`, `Warning`, `Critical`).
- Writing health-check logs to a file.
- Running a Python app as a systemd service and reading its logs with `journalctl`.
- Using a virtual environment and `requirements.txt`.
- Keeping secrets out of Git with `.env` and `.gitignore`.
- Technical documentation and project organisation.

## Problems encountered

1. Kavita API: I confused the OPDS URL with an API key. The key has to be generated in the Kavita user settings itself.
2. The background image did not load: the browser could not reach the file where it was stored.
3. The layout looked too plain and needed several rounds of HTML and CSS adjustments.

## Applied solutions

- Created a dedicated API key in Kavita and stored it in `.env` as `KAVITA_API_KEY`.
- Moved the image into `static/images/` and referenced it through Flask's static route, so the browser can request it.
- Iterated on `style.css` and `dashboard.html` to improve the layout, colours and visual style.

## Security Notes

- Keep API keys in the `.env` file.
- Do not commit `.env`, API keys, or private URLs to a public repository.
- The project uses Flask’s development server, which is suitable for a private, personal Raspberry Pi setup.
- For a public deployment, Flask recommends using a dedicated production WSGI server instead of its built-in development server.

## Future Improvements

- Add automatic refresh to the dashboard.
- Add email or notification alerts.
- Add historical graphs for CPU, memory, and temperature.
- Add authentication before exposing the dashboard outside the private network.
- Replace the Flask development server with a production WSGI server if the project is made publicly available.
  
## Related projects

- [sunrise-lamp](https://github.com/samhainsam/sunrise-lamp): the LED lamp whose `/status` endpoint this dashboard reads.

## Author

Created by [samhainsam](https://github.com/samhainsam) as a hands-on Raspberry Pi, Python, Flask, and technical support project.
Artwork, background images, and visual design by [samhainsam](https://samhainsam.art)  
Made with love for a cozy Raspberry Pi setup. 💌
Images are original artwork created for this project.
Please do not reuse or redistribute them without permission.

## License

GNU General Public License v3.0

