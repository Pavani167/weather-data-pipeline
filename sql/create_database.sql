-- Create database for weather data pipeline
CREATE DATABASE IF NOT EXISTS weather_data 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Create user for the application (optional, for security)
-- CREATE USER IF NOT EXISTS 'weather_user'@'localhost' IDENTIFIED BY 'secure_password';
-- GRANT ALL PRIVILEGES ON weather_data.* TO 'weather_user'@'localhost';
-- FLUSH PRIVILEGES;

USE weather_data;
