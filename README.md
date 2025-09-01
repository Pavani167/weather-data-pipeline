# Weather Data Pipeline

A comprehensive ETL pipeline that extracts weather data from OpenWeatherMap API, transforms it for analysis, and loads it into MySQL database. This project demonstrates core data engineering skills including API integration, database design, data validation, and automated scheduling.

## 🚀 Features

- **ETL Pipeline**: Extract data from OpenWeatherMap API, transform for storage, load into MySQL
- **Data Validation**: Comprehensive error handling and data quality checks
- **Historical Storage**: Store weather data with proper indexing and partitioning
- **Analytics**: Query and visualize weather trends over time
- **Automation**: Scheduled data collection using cron jobs
- **Performance Optimization**: Database indexing and query optimization

## 🏗️ Architecture

```
OpenWeatherMap API → ETL Pipeline → MySQL Database → Analytics & Visualization
```

## 📋 Prerequisites

- Python 3.8+
- MySQL 8.0+
- OpenWeatherMap API Key (free at https://openweathermap.org/api)

## 🛠️ Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/weather-data-pipeline.git
cd weather-data-pipeline
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up MySQL database:
```bash
mysql -u root -p < sql/create_database.sql
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your API key and database credentials
```

5. Initialize database schema:
```bash
python scripts/setup_database.py
```

## 🔧 Configuration

Create a `.env` file with the following variables:

```env
# OpenWeatherMap API
OPENWEATHER_API_KEY=your_api_key_here

# MySQL Database
DB_HOST=localhost
DB_PORT=3306
DB_NAME=weather_data
DB_USER=your_username
DB_PASSWORD=your_password

# Cities to track (comma-separated)
CITIES=London,New York,Tokyo,Mumbai,Sydney
```

## 🚀 Usage

### Manual ETL Run
```bash
python etl/weather_pipeline.py
```

### Schedule Automated Runs
```bash
# Add to crontab for hourly data collection
0 * * * * /path/to/python /path/to/weather-data-pipeline/etl/weather_pipeline.py
```

### Run Analytics
```bash
python analytics/weather_analysis.py
```

## 📊 Database Schema

### weather_data table
- `id`: Primary key
- `city`: City name
- `country`: Country code
- `temperature`: Temperature in Celsius
- `humidity`: Humidity percentage
- `pressure`: Atmospheric pressure
- `weather_condition`: Weather description
- `wind_speed`: Wind speed in m/s
- `timestamp`: Data collection timestamp
- `created_at`: Record creation time

## 📈 Analytics Features

- Temperature trends over time
- Humidity and pressure correlations
- Weather pattern analysis
- City-wise comparisons
- Data quality reports

## 🔍 Data Engineering Best Practices

- **Error Handling**: Robust exception handling for API failures
- **Data Validation**: Schema validation and data quality checks
- **Logging**: Comprehensive logging for monitoring and debugging
- **Performance**: Optimized queries with proper indexing
- **Scalability**: Partitioned tables for large datasets
- **Monitoring**: Data pipeline health checks

## 📁 Project Structure

```
weather-data-pipeline/
├── etl/
│   ├── weather_pipeline.py      # Main ETL pipeline
│   ├── data_extractor.py        # API data extraction
│   ├── data_transformer.py      # Data transformation logic
│   └── data_loader.py           # Database loading
├── sql/
│   ├── create_database.sql      # Database creation
│   ├── create_tables.sql        # Table schemas
│   └── indexes.sql              # Performance indexes
├── analytics/
│   ├── weather_analysis.py      # Data analysis scripts
│   └── visualizations.py        # Data visualization
├── scripts/
│   ├── setup_database.py        # Database initialization
│   └── data_quality_check.py    # Data validation
├── config/
│   └── database.py              # Database configuration
├── logs/                        # Application logs
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
└── README.md                    # This file
```

## 🧪 Testing

```bash
python -m pytest tests/
```

## 📝 Logging

Logs are stored in the `logs/` directory:
- `etl.log`: ETL pipeline logs
- `database.log`: Database operation logs
- `api.log`: API interaction logs

## 🚨 Monitoring

The pipeline includes monitoring for:
- API rate limits and failures
- Database connection issues
- Data quality anomalies
- Pipeline execution times

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenWeatherMap for providing weather data API
- MySQL for robust database storage
- Python community for excellent libraries
# weather-data-pipeline
