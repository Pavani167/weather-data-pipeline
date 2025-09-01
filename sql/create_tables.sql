-- Weather data pipeline table schema
USE weather_data;

-- Main weather data table
CREATE TABLE IF NOT EXISTS weather_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(10) NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    temperature DECIMAL(5, 2) NOT NULL COMMENT 'Temperature in Celsius',
    feels_like DECIMAL(5, 2) COMMENT 'Feels like temperature in Celsius',
    humidity TINYINT UNSIGNED NOT NULL COMMENT 'Humidity percentage (0-100)',
    pressure DECIMAL(7, 2) NOT NULL COMMENT 'Atmospheric pressure in hPa',
    weather_condition VARCHAR(50) NOT NULL,
    weather_description VARCHAR(100),
    wind_speed DECIMAL(5, 2) COMMENT 'Wind speed in m/s',
    wind_direction SMALLINT UNSIGNED COMMENT 'Wind direction in degrees (0-360)',
    visibility DECIMAL(6, 2) COMMENT 'Visibility in meters',
    uv_index DECIMAL(3, 1) COMMENT 'UV index',
    timestamp DATETIME NOT NULL COMMENT 'Weather observation timestamp',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_city_timestamp (city, timestamp),
    INDEX idx_timestamp (timestamp),
    INDEX idx_created_at (created_at),
    INDEX idx_city_country (city, country)
) ENGINE=InnoDB 
PARTITION BY RANGE (YEAR(timestamp)) (
    PARTITION p2023 VALUES LESS THAN (2024),
    PARTITION p2024 VALUES LESS THAN (2025),
    PARTITION p2025 VALUES LESS THAN (2026),
    PARTITION p_future VALUES LESS THAN MAXVALUE
);

-- Cities configuration table
CREATE TABLE IF NOT EXISTS cities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL,
    country_code VARCHAR(10) NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    timezone VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE KEY unique_city_country (city_name, country_code),
    INDEX idx_active (is_active)
) ENGINE=InnoDB;

-- ETL job logs table
CREATE TABLE IF NOT EXISTS etl_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    job_name VARCHAR(100) NOT NULL,
    status ENUM('STARTED', 'SUCCESS', 'FAILED', 'PARTIAL') NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NULL,
    records_processed INT DEFAULT 0,
    records_failed INT DEFAULT 0,
    error_message TEXT,
    execution_time_seconds INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_job_status (job_name, status),
    INDEX idx_start_time (start_time)
) ENGINE=InnoDB;

-- Data quality metrics table
CREATE TABLE IF NOT EXISTS data_quality_metrics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(100) NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15, 4),
    threshold_min DECIMAL(15, 4),
    threshold_max DECIMAL(15, 4),
    status ENUM('PASS', 'FAIL', 'WARNING') NOT NULL,
    check_timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_table_metric (table_name, metric_name),
    INDEX idx_check_timestamp (check_timestamp)
) ENGINE=InnoDB;
