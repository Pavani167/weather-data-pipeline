"""
Automation and scheduling module for weather data pipeline.
Provides scheduling capabilities using APScheduler and cron-like functionality.
"""
import os
import sys
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
import schedule
import time
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from etl.weather_pipeline import WeatherETLPipeline
from analytics.weather_analysis import WeatherAnalyzer
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(project_root / 'logs' / 'scheduler.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class WeatherPipelineScheduler:
    """Scheduler for weather data pipeline automation."""
    
    def __init__(self, use_background: bool = False):
        self.scheduler = BackgroundScheduler() if use_background else BlockingScheduler()
        self.pipeline = WeatherETLPipeline()
        self.analyzer = WeatherAnalyzer()
        
        # Create logs directory
        (project_root / 'logs').mkdir(exist_ok=True)
        
    def setup_default_schedule(self):
        """Set up default scheduling for weather data pipeline."""
        logger.info("Setting up default pipeline schedule")
        
        # Main ETL pipeline - every hour
        self.scheduler.add_job(
            func=self.run_etl_pipeline,
            trigger=CronTrigger(minute=0),  # Every hour at minute 0
            id='etl_pipeline_hourly',
            name='Weather ETL Pipeline (Hourly)',
            max_instances=1,
            coalesce=True
        )
        
        # Generate analytics report - daily at 2 AM
        self.scheduler.add_job(
            func=self.generate_daily_report,
            trigger=CronTrigger(hour=2, minute=0),  # Daily at 2:00 AM
            id='daily_analytics_report',
            name='Daily Analytics Report',
            max_instances=1,
            coalesce=True
        )
        
        logger.info("Default schedule configured successfully")
        
    def run_etl_pipeline(self):
        """Execute the main ETL pipeline."""
        logger.info("Starting scheduled ETL pipeline execution")
        
        try:
            result = self.pipeline.run_pipeline()
            
            if result['success']:
                logger.info(f"ETL pipeline completed successfully: {result['records_loaded']} records loaded")
            else:
                logger.error(f"ETL pipeline failed: {result['message']}")
                
            return result
            
        except Exception as e:
            logger.error(f"ETL pipeline execution failed: {e}")
            return {'success': False, 'error': str(e)}
            
    def generate_daily_report(self):
        """Generate daily analytics report."""
        logger.info("Starting daily analytics report generation")
        
        try:
            report = self.analyzer.generate_comprehensive_report(days_back=7)
            
            if 'error' not in report:
                logger.info("Daily analytics report generated successfully")
                
                # Save report to file
                report_path = project_root / 'reports' / f"daily_report_{datetime.now().strftime('%Y%m%d')}.json"
                report_path.parent.mkdir(exist_ok=True)
                
                import json
                with open(report_path, 'w') as f:
                    json.dump(report, f, indent=2, default=str)
                    
                logger.info(f"Report saved to {report_path}")
            else:
                logger.error(f"Failed to generate daily report: {report['error']}")
                
            return report
            
        except Exception as e:
            logger.error(f"Daily report generation failed: {e}")
            return {'error': str(e)}
            
    def start_scheduler(self):
        """Start the scheduler."""
        try:
            logger.info("Starting weather pipeline scheduler")
            
            # Set up default schedule if no jobs exist
            if not self.scheduler.get_jobs():
                self.setup_default_schedule()
                
            self.scheduler.start()
            
        except KeyboardInterrupt:
            logger.info("Scheduler interrupted by user")
            self.stop_scheduler()
        except Exception as e:
            logger.error(f"Scheduler failed to start: {e}")
            raise
            
    def stop_scheduler(self):
        """Stop the scheduler."""
        try:
            logger.info("Stopping weather pipeline scheduler")
            self.scheduler.shutdown(wait=True)
            logger.info("Scheduler stopped successfully")
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")


def main():
    """Main function to run the scheduler."""
    try:
        scheduler = WeatherPipelineScheduler()
        scheduler.start_scheduler()
            
    except Exception as e:
        logger.error(f"Scheduler execution failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
