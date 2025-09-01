"""
Weather data analysis module for generating insights and reports.
Provides statistical analysis and trend identification.
"""
import os
import sys
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd
import numpy as np

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from config.database import DatabaseManager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WeatherAnalyzer:
    """Weather data analyzer for generating insights and reports."""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        
    def get_weather_data(self, days_back: int = 30, cities: List[str] = None) -> pd.DataFrame:
        """
        Retrieve weather data for analysis.
        
        Args:
            days_back: Number of days to look back
            cities: List of specific cities to analyze (None for all)
            
        Returns:
            DataFrame with weather data
        """
        base_query = """
        SELECT 
            city, country, latitude, longitude, temperature, feels_like,
            humidity, pressure, weather_condition, weather_description,
            wind_speed, wind_direction, visibility, uv_index,
            timestamp, created_at
        FROM weather_data 
        WHERE timestamp >= DATE_SUB(NOW(), INTERVAL %s DAY)
        """
        
        params = [days_back]
        
        if cities:
            placeholders = ','.join(['%s'] * len(cities))
            base_query += f" AND city IN ({placeholders})"
            params.extend(cities)
            
        base_query += " ORDER BY timestamp DESC"
        
        try:
            data = self.db_manager.execute_query(base_query, tuple(params), fetch=True)
            
            if not data:
                logger.warning("No weather data found for analysis")
                return pd.DataFrame()
                
            df = pd.DataFrame(data)
            
            # Convert timestamp to datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['created_at'] = pd.to_datetime(df['created_at'])
            
            logger.info(f"Retrieved {len(df)} weather records for analysis")
            return df
            
        except Exception as e:
            logger.error(f"Error retrieving weather data: {e}")
            return pd.DataFrame()
            
    def generate_summary_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate summary statistics for weather data.
        
        Args:
            df: Weather data DataFrame
            
        Returns:
            Dictionary with summary statistics
        """
        if df.empty:
            return {}
            
        try:
            summary = {
                'data_overview': {
                    'total_records': len(df),
                    'unique_cities': df['city'].nunique(),
                    'date_range': {
                        'start': df['timestamp'].min().isoformat(),
                        'end': df['timestamp'].max().isoformat()
                    },
                    'countries': df['country'].unique().tolist()
                },
                'temperature_stats': {
                    'mean': float(df['temperature'].mean()),
                    'median': float(df['temperature'].median()),
                    'std': float(df['temperature'].std()),
                    'min': float(df['temperature'].min()),
                    'max': float(df['temperature'].max()),
                    'range': float(df['temperature'].max() - df['temperature'].min())
                },
                'humidity_stats': {
                    'mean': float(df['humidity'].mean()),
                    'median': float(df['humidity'].median()),
                    'std': float(df['humidity'].std()),
                    'min': int(df['humidity'].min()),
                    'max': int(df['humidity'].max())
                },
                'pressure_stats': {
                    'mean': float(df['pressure'].mean()),
                    'median': float(df['pressure'].median()),
                    'std': float(df['pressure'].std()),
                    'min': float(df['pressure'].min()),
                    'max': float(df['pressure'].max())
                }
            }
            
            logger.info("Generated summary statistics")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary statistics: {e}")
            return {}
            
    def generate_comprehensive_report(self, days_back: int = 30, cities: List[str] = None) -> Dict[str, Any]:
        """
        Generate a comprehensive weather analysis report.
        
        Args:
            days_back: Number of days to analyze
            cities: Specific cities to analyze
            
        Returns:
            Comprehensive analysis report
        """
        logger.info(f"Generating comprehensive weather report for last {days_back} days")
        
        try:
            # Get weather data
            df = self.get_weather_data(days_back, cities)
            
            if df.empty:
                return {'error': 'No data available for analysis'}
                
            # Generate all analyses
            report = {
                'report_metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'analysis_period_days': days_back,
                    'cities_analyzed': cities or 'all',
                    'total_records': len(df)
                },
                'summary_statistics': self.generate_summary_statistics(df)
            }
            
            logger.info("Comprehensive weather report generated successfully")
            return report
            
        except Exception as e:
            logger.error(f"Error generating comprehensive report: {e}")
            return {'error': str(e)}


def main():
    """Main function to run weather analysis."""
    try:
        analyzer = WeatherAnalyzer()
        
        # Generate comprehensive report
        report = analyzer.generate_comprehensive_report(days_back=30)
        
        if 'error' in report:
            print(f"Error generating report: {report['error']}")
            sys.exit(1)
            
        # Print summary
        print("\n" + "="*60)
        print("WEATHER ANALYSIS REPORT")
        print("="*60)
        
        metadata = report.get('report_metadata', {})
        print(f"Generated: {metadata.get('generated_at', 'Unknown')}")
        print(f"Analysis Period: {metadata.get('analysis_period_days', 0)} days")
        print(f"Total Records: {metadata.get('total_records', 0)}")
        
        # Summary statistics
        summary = report.get('summary_statistics', {})
        if summary:
            overview = summary.get('data_overview', {})
            temp_stats = summary.get('temperature_stats', {})
            
            print(f"\nData Overview:")
            print(f"  Unique Cities: {overview.get('unique_cities', 0)}")
            print(f"  Countries: {', '.join(overview.get('countries', []))}")
            
            print(f"\nTemperature Statistics:")
            print(f"  Average: {temp_stats.get('mean', 0):.1f}°C")
            print(f"  Range: {temp_stats.get('min', 0):.1f}°C to {temp_stats.get('max', 0):.1f}°C")
            
        print("="*60)
        
        logger.info("Weather analysis completed successfully")
        
    except Exception as e:
        logger.error(f"Weather analysis failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
