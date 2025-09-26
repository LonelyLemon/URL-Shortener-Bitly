"""
Subscription Lifecycle Background Job

This script should be run periodically (e.g., via cron) to process:
- Expired subscriptions
- Trial expirations  
- Auto-renewals
- Scheduled plan changes
- Grace period handling
    
"""

import asyncio
import logging
from datetime import datetime, timezone
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.subscriptions.lifecycle import process_subscription_lifecycle

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/subscription_lifecycle.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

async def main():
    """Main function to run subscription lifecycle processing"""
    logger.info("Starting subscription lifecycle processing...")
    start_time = datetime.now(timezone.utc)
    
    try:
        results = await process_subscription_lifecycle()
        
        # Log results
        logger.info(f"Lifecycle processing completed. Processed {len(results)} items:")
        for result in results:
            logger.info(f"  - {result}")
        
        end_time = datetime.now(timezone.utc)
        duration = (end_time - start_time).total_seconds()
        logger.info(f"Total processing time: {duration:.2f} seconds")
        
    except Exception as e:
        logger.error(f"Error during lifecycle processing: {str(e)}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)
    
    # Run the main function
    asyncio.run(main())