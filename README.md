# Pick Vick

Pick Vick is a fantasy football league-management web application built with Django. The application allows users to manage fantasy teams, players, rosters, weekly matchups, standings, and player transactions through a responsive Bootstrap interface.

This project was created for Boise State University CS 408.

## Features

Pick Vick includes the following major features:

- User registration, login, and logout
- Fantasy team creation, viewing, editing, and deletion
- Player creation, viewing, editing, and deletion
- Player search and filtering
  - Name
  - Position
  - NFL team
  - Availability
- Fantasy team roster management
  - Add players
  - Drop players
  - Move players between starter and bench positions
- Weekly matchup creation
- Manual matchup score entry and score updates
- Automatic matchup winner calculation
- Automatic team win/loss updates
- Fantasy points tracking
- League standings with winning percentages
- Add and Drop transaction history
- League dashboard displaying:
  - Recent transactions
  - Recent matchups
  - Current standings
- Responsive Bootstrap navigation and layouts
- Automated Django test suite

## Technology Stack

- Python
- Django 6.1.2
- SQLite
- Bootstrap 5
- Gunicorn
- Nginx
- systemd
- AWS EC2
- Git and GitHub

## Project Structure

```text
pick-vick/
├── deploy/
│   ├── deploy.sh
│   ├── nginx-pick-vick.conf
│   ├── pick-vick.service
│   └── setup-ec2.sh
├── fantasy/
│   ├── migrations/
│   ├── templates/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── pick_vick/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── requirements.txt
├── start.sh
└── README.md
```

## Local Installation

### Requirements

Before running Pick Vick locally, install:

- Python 3
- Git
- Git Bash on Windows

Clone the repository:

```bash
git clone git@github.com:therrera6990/pick-vick.git
cd pick-vick
```

### Windows

The provided `start.sh` script detects Git Bash on Windows and performs the required setup automatically.

From PowerShell, run:

```powershell
& "C:\Program Files\Git\bin\bash.exe" start.sh
```

The script will:

1. Detect Python.
2. Install the packages listed in `requirements.txt`.
3. Apply Django database migrations.
4. Start the Django development server.

Open:

```text
http://127.0.0.1:8000/
```

### Linux

Run:

```bash
bash start.sh
```

On Linux, the script will:

1. Create a `.venv` virtual environment if one does not already exist.
2. Install project dependencies.
3. Apply Django migrations.
4. Start Pick Vick with Gunicorn on port 8000.

## Running Tests

Run the complete automated Django test suite with:

```bash
python manage.py test
```

The final project test suite includes coverage for:

- Models
- Forms
- Fantasy team CRUD operations
- Player CRUD operations
- Player search and filtering
- Rosters
- Matchups
- Standings
- Transactions
- Invalid form submissions
- Page verification

The final test suite contains 61 automated tests.

## AWS EC2 Deployment

Pick Vick is deployed on an Ubuntu EC2 instance using Nginx, Gunicorn, and systemd.

### EC2 Requirements

Use an Ubuntu Server 24.04 LTS EC2 instance.

The security group should allow:

- SSH on port 22
- HTTP on port 80

You also need an SSH `.pem` private key for the instance.

## Initial EC2 Setup

The `deploy/setup-ec2.sh` script prepares a clean Ubuntu EC2 instance.

The script:

- Updates the package list
- Installs Python
- Installs pip
- Installs Python virtual environment support
- Installs Nginx
- Installs rsync
- Creates `/var/www/pick-vick`
- Installs the Nginx configuration
- Enables Nginx
- Installs the Pick Vick systemd service
- Enables the Pick Vick service for automatic startup

First copy the `deploy` directory to the EC2 instance:

```bash
scp -i "path/to/key.pem" -r deploy ubuntu@PUBLIC_IP:/home/ubuntu/
```

SSH into the instance:

```bash
ssh -i "path/to/key.pem" ubuntu@PUBLIC_IP
```

Then run:

```bash
sudo bash /home/ubuntu/deploy/setup-ec2.sh
```

Verify the configuration:

```bash
sudo nginx -t
systemctl is-enabled nginx
systemctl is-enabled pick-vick
```

Both services should report:

```text
enabled
```

## Deploying the Application

After the EC2 instance has been prepared, use the deployment script from the local project directory.

On Windows PowerShell:

```powershell
& "C:\Program Files\Git\bin\bash.exe" deploy/deploy.sh -h PUBLIC_IP -i "path/to/key.pem"
```

Example:

```powershell
& "C:\Program Files\Git\bin\bash.exe" deploy/deploy.sh -h 44.245.234.95 -i "../Pick  Vick.pem"
```

The deployment script:

1. Copies the application files to `/var/www/pick-vick`.
2. Installs dependencies.
3. Runs Django migrations.
4. Restarts the `pick-vick.service`.
5. Checks the public site.
6. Retries the site check if Gunicorn is still starting.

A successful deployment ends with:

```text
Deployment successful!
```

## Gunicorn and systemd

Pick Vick runs in production using Gunicorn.

Check the service with:

```bash
sudo systemctl status pick-vick --no-pager
```

A successful service should show:

```text
Active: active (running)
```

Gunicorn listens on:

```text
0.0.0.0:8000
```

You can test Gunicorn directly from the EC2 instance with:

```bash
curl http://127.0.0.1:8000/
```

## Automatic Startup

The Pick Vick systemd service is enabled to start automatically when the EC2 instance boots.

Check that the service is enabled:

```bash
systemctl is-enabled pick-vick
```

Expected output:

```text
enabled
```

After rebooting the EC2 instance:

```bash
sudo reboot
```

Reconnect and verify:

```bash
sudo systemctl status pick-vick --no-pager
```

Pick Vick should automatically return to:

```text
Active: active (running)
```

## Production Site

The deployed application can be accessed at:

```text
http://44.245.234.95/
```

## Main Pages

The application includes the following major pages:

- Home / League Dashboard
- Login
- Register
- Fantasy Teams
- Fantasy Team Details
- Team Roster
- Players
- Player Details
- Matchups
- Standings
- Transactions

## Final Testing

Final testing included:

- Running the full automated Django test suite
- Verifying model tests
- Verifying form tests
- Verifying CRUD operations
- Verifying player search and filters
- Verifying roster functionality
- Verifying matchup scoring and record updates
- Testing invalid form submissions
- Verifying ten application pages
- Testing `start.sh` locally
- Testing `setup-ec2.sh` on a clean EC2 instance
- Testing `deploy.sh`
- Verifying Gunicorn
- Rebooting the production EC2 instance
- Verifying systemd automatically restarted Pick Vick after reboot
- Testing the publicly deployed application

## Screenshots

Final screenshots should be stored in a documentation or screenshots directory and can include:

### Landing Page

```text
screenshots/landing-page.png
```

### League Dashboard

```text
screenshots/dashboard.png
```

### Players Page

```text
screenshots/players.png
```

### Team Roster

```text
screenshots/roster.png
```

### Matchups

```text
screenshots/matchups.png
```

### Standings

```text
screenshots/standings.png
```

### Transactions

```text
screenshots/transactions.png
```

## Author

Thomas Herrera

Boise State University  
CS 408  
Fall 2026