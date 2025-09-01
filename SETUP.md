# Weather Data Pipeline Setup Guide

This guide provides step-by-step instructions for setting up and running the Weather Data Pipeline project.

## Prerequisites

- Python 3.8 or higher
- MySQL 8.0 or higher
- OpenWeatherMap API key (free at https://openweathermap.org/api)
- Git (for version control)

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/weather-data-pipeline.git
cd weather-data-pipeline
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

#### Install MySQL
- Download and install MySQL 8.0+ from https://dev.mysql.com/downloads/
- Start MySQL service
- Create a database user (optional but recommended)

#### Initialize Database Schema
```bash
# Create database
mysql -u root -p < sql/create_database.sql

# Create tables
mysql -u root -p weather_data < sql/create_tables.sql

# Or use the setup script
python scripts/setup_database.py
```

### 4. Environment Configuration

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your configuration
```

Required environment variables:
- `OPENWEATHER_API_KEY`: Your OpenWeatherMap API key
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`: MySQL connection details
- `CITIES`: Comma-separated list of cities to track

### 5. Test Installation

```bash
# Test database connection
python scripts/setup_database.py

# Run unit tests
python -m pytest tests/ -v

# Test ETL pipeline
python etl/weather_pipeline.py
```

## Usage

### Manual ETL Execution
```bash
python etl/weather_pipeline.py
```

### Automated Scheduling
```bash
# Start scheduler
python automation/scheduler.py
```

### Generate Analytics
```bash
python analytics/weather_analysis.py
```

### Create Visualizations
```bash
python analytics/visualizations.py
```

## Project Structure

```
weather-data-pipeline/
├── analytics/          # Data analysis and reporting
├── automation/         # Scheduling and automation
├── config/            # Configuration management
├── etl/               # Extract, Transform, Load modules
├── logs/              # Application logs
├── reports/           # Generated reports and visualizations
├── scripts/           # Utility scripts
├── sql/               # Database schema and queries
├── tests/             # Unit tests
├── .env.example       # Environment variables template
├── requirements.txt   # Python dependencies
└── README.md          # Project documentation
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify MySQL is running
   - Check database credentials in `.env`
   - Ensure database exists

2. **API Key Error**
   - Verify OpenWeatherMap API key is valid
   - Check API rate limits

3. **Import Errors**
   - Ensure virtual environment is activated
   - Install all requirements: `pip install -r requirements.txt`

### Logs
Check application logs in the `logs/` directory for detailed error information.

## Performance Optimization

- Database indexes are automatically created
- Consider partitioning for large datasets
- Monitor API rate limits
- Use batch processing for bulk operations

## Security Best Practices

- Never commit `.env` file to version control
- Use strong database passwords
- Restrict database user permissions
- Keep API keys secure
