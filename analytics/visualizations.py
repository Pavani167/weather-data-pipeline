"""
Weather data visualization module.
Creates interactive charts and dashboards for weather analysis.
"""
import os
import sys
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns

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


class WeatherVisualizer:
    """Weather data visualization generator."""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.output_dir = project_root / 'reports' / 'visualizations'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def get_weather_data(self, days_back: int = 30, cities: List[str] = None) -> pd.DataFrame:
        """Retrieve weather data for visualization."""
        base_query = """
        SELECT 
            city, country, temperature, feels_like, humidity, pressure,
            weather_condition, wind_speed, timestamp
        FROM weather_data 
        WHERE timestamp >= DATE_SUB(NOW(), INTERVAL %s DAY)
        """
        
        params = [days_back]
        
        if cities:
            placeholders = ','.join(['%s'] * len(cities))
            base_query += f" AND city IN ({placeholders})"
            params.extend(cities)
            
        base_query += " ORDER BY timestamp"
        
        try:
            data = self.db_manager.execute_query(base_query, tuple(params), fetch=True)
            
            if not data:
                logger.warning("No weather data found for visualization")
                return pd.DataFrame()
                
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            logger.info(f"Retrieved {len(df)} records for visualization")
            return df
            
        except Exception as e:
            logger.error(f"Error retrieving weather data: {e}")
            return pd.DataFrame()
            
    def create_temperature_trend_chart(self, df: pd.DataFrame, cities: List[str] = None) -> str:
        """Create temperature trend chart."""
        if df.empty:
            return ""
            
        try:
            fig = go.Figure()
            
            cities_to_plot = cities or df['city'].unique()
            
            for city in cities_to_plot:
                city_data = df[df['city'] == city]
                if not city_data.empty:
                    fig.add_trace(go.Scatter(
                        x=city_data['timestamp'],
                        y=city_data['temperature'],
                        mode='lines+markers',
                        name=city,
                        line=dict(width=2),
                        marker=dict(size=4)
                    ))
            
            fig.update_layout(
                title='Temperature Trends Over Time',
                xaxis_title='Date',
                yaxis_title='Temperature (°C)',
                hovermode='x unified',
                template='plotly_white',
                height=600
            )
            
            output_path = self.output_dir / 'temperature_trends.html'
            fig.write_html(str(output_path))
            
            logger.info(f"Temperature trend chart saved to {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error creating temperature trend chart: {e}")
            return ""
            
    def create_weather_distribution_chart(self, df: pd.DataFrame) -> str:
        """Create weather condition distribution chart."""
        if df.empty:
            return ""
            
        try:
            # Get weather condition counts
            weather_counts = df['weather_condition'].value_counts()
            
            fig = go.Figure(data=[
                go.Pie(
                    labels=weather_counts.index,
                    values=weather_counts.values,
                    hole=0.3,
                    textinfo='label+percent',
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                title='Weather Condition Distribution',
                template='plotly_white',
                height=500
            )
            
            output_path = self.output_dir / 'weather_distribution.html'
            fig.write_html(str(output_path))
            
            logger.info(f"Weather distribution chart saved to {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error creating weather distribution chart: {e}")
            return ""
            
    def create_humidity_pressure_correlation(self, df: pd.DataFrame) -> str:
        """Create humidity vs pressure correlation chart."""
        if df.empty:
            return ""
            
        try:
            fig = px.scatter(
                df, 
                x='humidity', 
                y='pressure',
                color='city',
                title='Humidity vs Pressure Correlation',
                labels={
                    'humidity': 'Humidity (%)',
                    'pressure': 'Pressure (hPa)'
                },
                template='plotly_white',
                height=600
            )
            
            fig.update_traces(marker=dict(size=6, opacity=0.7))
            
            output_path = self.output_dir / 'humidity_pressure_correlation.html'
            fig.write_html(str(output_path))
            
            logger.info(f"Correlation chart saved to {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error creating correlation chart: {e}")
            return ""
            
    def create_dashboard(self, days_back: int = 30, cities: List[str] = None) -> str:
        """Create comprehensive weather dashboard."""
        try:
            df = self.get_weather_data(days_back, cities)
            
            if df.empty:
                logger.warning("No data available for dashboard")
                return ""
                
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Temperature Trends', 'Weather Distribution', 
                              'Humidity vs Pressure', 'City Comparison'),
                specs=[[{"secondary_y": False}, {"type": "pie"}],
                       [{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            # Temperature trends
            cities_to_plot = cities or df['city'].unique()[:5]  # Limit to 5 cities
            for city in cities_to_plot:
                city_data = df[df['city'] == city]
                if not city_data.empty:
                    fig.add_trace(
                        go.Scatter(
                            x=city_data['timestamp'],
                            y=city_data['temperature'],
                            mode='lines',
                            name=f'{city} Temp',
                            showlegend=False
                        ),
                        row=1, col=1
                    )
            
            # Weather distribution
            weather_counts = df['weather_condition'].value_counts().head(8)
            fig.add_trace(
                go.Pie(
                    labels=weather_counts.index,
                    values=weather_counts.values,
                    showlegend=False
                ),
                row=1, col=2
            )
            
            # Humidity vs Pressure
            fig.add_trace(
                go.Scatter(
                    x=df['humidity'],
                    y=df['pressure'],
                    mode='markers',
                    marker=dict(size=4, opacity=0.6),
                    name='Data Points',
                    showlegend=False
                ),
                row=2, col=1
            )
            
            # City comparison (average temperature)
            city_avg_temp = df.groupby('city')['temperature'].mean().head(10)
            fig.add_trace(
                go.Bar(
                    x=city_avg_temp.index,
                    y=city_avg_temp.values,
                    name='Avg Temp',
                    showlegend=False
                ),
                row=2, col=2
            )
            
            fig.update_layout(
                title_text=f"Weather Data Dashboard - Last {days_back} Days",
                height=800,
                template='plotly_white'
            )
            
            output_path = self.output_dir / 'weather_dashboard.html'
            fig.write_html(str(output_path))
            
            logger.info(f"Weather dashboard saved to {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error creating dashboard: {e}")
            return ""
            
    def generate_all_visualizations(self, days_back: int = 30, cities: List[str] = None) -> Dict[str, str]:
        """Generate all visualization charts."""
        logger.info(f"Generating all visualizations for last {days_back} days")
        
        try:
            df = self.get_weather_data(days_back, cities)
            
            if df.empty:
                logger.warning("No data available for visualizations")
                return {}
                
            results = {
                'temperature_trends': self.create_temperature_trend_chart(df, cities),
                'weather_distribution': self.create_weather_distribution_chart(df),
                'correlation_chart': self.create_humidity_pressure_correlation(df),
                'dashboard': self.create_dashboard(days_back, cities)
            }
            
            # Filter out empty results
            results = {k: v for k, v in results.items() if v}
            
            logger.info(f"Generated {len(results)} visualizations successfully")
            return results
            
        except Exception as e:
            logger.error(f"Error generating visualizations: {e}")
            return {}


def main():
    """Main function to generate weather visualizations."""
    try:
        visualizer = WeatherVisualizer()
        
        # Generate all visualizations
        results = visualizer.generate_all_visualizations(days_back=30)
        
        if results:
            print("\n" + "="*60)
            print("WEATHER VISUALIZATIONS GENERATED")
            print("="*60)
            
            for viz_type, file_path in results.items():
                print(f"{viz_type.replace('_', ' ').title()}: {file_path}")
                
            print("="*60)
            logger.info("All visualizations generated successfully")
        else:
            print("No visualizations could be generated. Check data availability.")
            
    except Exception as e:
        logger.error(f"Visualization generation failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
