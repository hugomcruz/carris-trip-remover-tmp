#!/usr/bin/env python3
"""
Main script to delete completed trip data from Redis.
"""

import os
import sys
import argparse
import logging
from dotenv import load_dotenv
from typing import List, Optional

from redis_client import RedisClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('trip_processing.log')
    ],
    force=True  # Force reconfiguration to override any previous settings
)
logger = logging.getLogger(__name__)


class TripProcessor:
    """Main processor for deleting completed trip data."""
    
    def __init__(self):
        """Initialize the trip processor with configuration from environment."""
        load_dotenv()
        
        # Initialize Redis client only
        self.redis_client = RedisClient(
            host=os.getenv('REDIS_HOST'),
            port=int(os.getenv('REDIS_PORT', 6379)),
            password=os.getenv('REDIS_PASSWORD') or None,
            db=int(os.getenv('REDIS_DB', 0))
        )
        
    def connect(self):
        """Connect to Redis."""
        logger.info("Connecting to Redis...")
        self.redis_client.connect()
        logger.info("Successfully connected to Redis")
        
    def disconnect(self):
        """Disconnect from Redis."""
        logger.info("Disconnecting from Redis...")
        self.redis_client.disconnect()
        logger.info("Disconnected from Redis")
        
    def process_trip(self, trip_id: str) -> bool:
        """
        Process a single trip: delete it from Redis if it's completed.
        
        Args:
            trip_id: Trip identifier
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Processing trip: {trip_id}")
        
        try:
            # 1. Check if trip completion data exists
            completion_data = self.redis_client.get_trip_completion_data(trip_id)
            
            if not completion_data:
                logger.warning(f"No completion data found for trip {trip_id}")
                return False
            
            logger.info(f"Found completion data for trip {trip_id}")
            
            # 2. Check for stream data
            stream_key = self.redis_client.find_trip_stream(trip_id)
            
            if stream_key:
                logger.info(f"Found stream data for trip {trip_id}: {stream_key}")
            else:
                logger.info(f"No stream data found for trip {trip_id}")
            
            # 3. Delete trip data from Redis
            logger.info(f"Deleting Redis data for trip {trip_id}")
            if self.redis_client.delete_trip_data(trip_id):
                logger.info(f"Successfully deleted Redis data for trip {trip_id}")
                return True
            else:
                logger.warning(f"Failed to delete Redis data for trip {trip_id}")
                return False
            
        except Exception as e:
            logger.error(f"Error processing trip {trip_id}: {e}", exc_info=True)
            return False
    
    def process_all_trips(self) -> dict:
        """
        Process all trips found in Redis (delete completed trips).
        
        Returns:
            Dictionary with processing statistics
        """
        logger.info("Starting to process all trips...")
        
        # Get all completion keys
        keys = self.redis_client.get_trip_completion_keys()
        
        if not keys:
            logger.warning("No trip completion keys found in Redis")
            return {'total': 0, 'success': 0, 'failed': 0}
        
        stats = {
            'total': len(keys),
            'success': 0,
            'failed': 0
        }
        
        for key in keys:
            # Extract trip ID from key
            trip_id = self.redis_client.extract_trip_id_from_key(key)
            
            if not trip_id:
                logger.warning(f"Could not extract trip ID from key: {key}")
                stats['failed'] += 1
                continue
            
            # Process the trip
            if self.process_trip(trip_id):
                stats['success'] += 1
            else:
                stats['failed'] += 1
        
        logger.info(f"Processing complete. Total: {stats['total']}, "
                   f"Success: {stats['success']}, Failed: {stats['failed']}")
        
        return stats
    
    def list_trips_in_redis(self) -> List[str]:
        """
        List all trip IDs available in Redis.
        
        Returns:
            List of trip IDs
        """
        keys = self.redis_client.get_trip_completion_keys()
        trip_ids = []
        
        for key in keys:
            trip_id = self.redis_client.extract_trip_id_from_key(key)
            if trip_id:
                trip_ids.append(trip_id)
        
        return trip_ids
    
    def show_trip_info(self, trip_id: str):
        """
        Display information about a specific trip.
        
        Args:
            trip_id: Trip identifier
        """
        logger.info(f"Retrieving information for trip {trip_id}")
        
        # Get completion data from Redis
        completion_data = self.redis_client.get_trip_completion_data(trip_id)
        
        if completion_data:
            print("\n=== Trip Completion Data (Redis) ===")
            for key, value in completion_data.items():
                print(f"{key}: {value}")
        else:
            print(f"No completion data found in Redis for trip {trip_id}")
        
        # Check for stream data
        stream_key = self.redis_client.find_trip_stream(trip_id)
        
        if stream_key:
            print(f"\n=== Stream Data ===")
            print(f"Stream key: {stream_key}")
            
            # Get stream info
            stream_data = self.redis_client.get_stream_data(stream_key, count=5)
            if stream_data:
                print(f"Total messages: {len(stream_data)}")
                print(f"First message: {stream_data[0]}")
        else:
            print(f"\nNo stream data found for trip {trip_id}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Delete completed trip data from Redis'
    )
    
    parser.add_argument(
        '--trip-id',
        type=str,
        help='Process a specific trip ID'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all available trips in Redis'
    )
    
    parser.add_argument(
        '--info',
        type=str,
        metavar='TRIP_ID',
        help='Show information about a specific trip'
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Process all trips found in Redis'
    )
    
    args = parser.parse_args()
    
    # Create processor
    processor = TripProcessor()
    
    try:
        # Connect to Redis
        processor.connect()
        
        # Execute requested action
        if args.list:
            trip_ids = processor.list_trips_in_redis()
            print(f"\nFound {len(trip_ids)} trips in Redis:")
            for trip_id in trip_ids:
                print(f"  - {trip_id}")
                
        elif args.info:
            processor.show_trip_info(args.info)
            
        elif args.trip_id:
            success = processor.process_trip(args.trip_id)
            sys.exit(0 if success else 1)
            
        elif args.all:
            stats = processor.process_all_trips()
            print(f"\nProcessing Summary:")
            print(f"  Total trips: {stats['total']}")
            print(f"  Successfully deleted: {stats['success']}")
            print(f"  Failed: {stats['failed']}")
            sys.exit(0 if stats['failed'] == 0 else 1)
            
        else:
            # Default: process all trips
            stats = processor.process_all_trips()
            print(f"\nProcessing Summary:")
            print(f"  Total trips: {stats['total']}")
            print(f"  Successfully deleted: {stats['success']}")
            print(f"  Failed: {stats['failed']}")
            sys.exit(0 if stats['failed'] == 0 else 1)
            
    except KeyboardInterrupt:
        logger.info("Process interrupted by user")
        sys.exit(130)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
        
    finally:
        # Always disconnect
        processor.disconnect()


if __name__ == '__main__':
    main()
