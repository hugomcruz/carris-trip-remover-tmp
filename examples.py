#!/usr/bin/env python3
"""
Example script demonstrating how to use the trip remover system.
"""

from redis_client import RedisClient
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def example_1_delete_single_trip():
    """Example: Delete a single completed trip."""
    print("=== Example 1: Deleting a single trip ===\n")
    
    # Initialize Redis client
    redis = RedisClient(
        host=os.getenv('REDIS_HOST'),
        port=int(os.getenv('REDIS_PORT', 6379)),
        password=os.getenv('REDIS_PASSWORD') or None,
        db=int(os.getenv('REDIS_DB', 0))
    )
    
    try:
        # Connect
        redis.connect()
        
        # Get first trip
        keys = redis.get_trip_completion_keys()
        if not keys:
            print("No trips found in Redis")
            return
        
        trip_id = redis.extract_trip_id_from_key(keys[0])
        print(f"Processing trip: {trip_id}\n")
        
        # Get completion data
        completion = redis.get_trip_completion_data(trip_id)
        print(f"Completion data: {completion}\n")
        
        # Get stream data
        stream_key = redis.find_trip_stream(trip_id)
        if stream_key:
            print(f"Found stream: {stream_key}")
            track_data = redis.get_stream_data(stream_key, count=5)
            print(f"Found {len(track_data)} track points\n")
        
        # Delete the trip
        if redis.delete_trip_data(trip_id):
            print(f"✓ Successfully deleted trip {trip_id} from Redis")
        else:
            print(f"✗ Failed to delete trip {trip_id}")
        
    finally:
        redis.disconnect()


def example_2_list_all_trips():
    """Example: List all available trips in Redis."""
    print("\n=== Example 2: Listing all trips ===\n")
    
    redis = RedisClient(
        host=os.getenv('REDIS_HOST'),
        port=int(os.getenv('REDIS_PORT', 6379)),
        password=os.getenv('REDIS_PASSWORD') or None,
        db=int(os.getenv('REDIS_DB', 0))
    )
    
    try:
        redis.connect()
        
        keys = redis.get_trip_completion_keys()
        print(f"Found {len(keys)} trips:\n")
        
        for i, key in enumerate(keys[:10], 1):  # Show first 10
            trip_id = redis.extract_trip_id_from_key(key)
            print(f"{i}. Trip ID: {trip_id}")
            
            # Get basic info
            data = redis.get_trip_completion_data_by_key(key)
            if data:
                status = data.get('status', 'unknown')
                vehicle = data.get('vehicle_id', 'N/A')
                print(f"   Status: {status}, Vehicle: {vehicle}")
        
        if len(keys) > 10:
            print(f"\n... and {len(keys) - 10} more trips")
            
    finally:
        redis.disconnect()


def example_3_inspect_trip_before_deletion():
    """Example: Inspect a trip's data before deleting it."""
    print("\n=== Example 3: Inspecting trip data ===\n")
    
    redis = RedisClient(
        host=os.getenv('REDIS_HOST'),
        port=int(os.getenv('REDIS_PORT', 6379)),
        password=os.getenv('REDIS_PASSWORD') or None,
        db=int(os.getenv('REDIS_DB', 0))
    )
    
    try:
        redis.connect()
        
        keys = redis.get_trip_completion_keys()
        if not keys:
            print("No trips found")
            return
        
        trip_id = redis.extract_trip_id_from_key(keys[0])
        print(f"Inspecting trip: {trip_id}\n")
        
        # Get completion data
        completion = redis.get_trip_completion_data(trip_id)
        if completion:
            print("Completion data:")
            for key, value in completion.items():
                print(f"  {key}: {value}")
        
        # Check for stream
        stream_key = redis.find_trip_stream(trip_id)
        if stream_key:
            print(f"\nStream key: {stream_key}")
            
            # Get stream length
            stream_data = redis.get_stream_data(stream_key, count=1)
            if stream_data:
                print(f"Stream has data (showing first entry):")
                print(f"  Message ID: {stream_data[0]['message_id']}")
                print(f"  Timestamp: {stream_data[0]['timestamp']}")
                print(f"  Data: {stream_data[0]['data']}")
        else:
            print("\nNo stream data found")
            
    finally:
        redis.disconnect()


def example_4_delete_multiple_trips():
    """Example: Delete multiple completed trips."""
    print("\n=== Example 4: Deleting multiple trips ===\n")
    
    redis = RedisClient(
        host=os.getenv('REDIS_HOST'),
        port=int(os.getenv('REDIS_PORT', 6379)),
        password=os.getenv('REDIS_PASSWORD') or None,
        db=int(os.getenv('REDIS_DB', 0))
    )
    
    try:
        redis.connect()
        
        keys = redis.get_trip_completion_keys()
        if not keys:
            print("No trips found")
            return
        
        # Delete first 3 trips (or all if less than 3)
        trips_to_delete = min(3, len(keys))
        print(f"Deleting {trips_to_delete} trips:\n")
        
        success_count = 0
        for i in range(trips_to_delete):
            trip_id = redis.extract_trip_id_from_key(keys[i])
            print(f"Deleting trip {trip_id}...", end=" ")
            
            if redis.delete_trip_data(trip_id):
                print("✓")
                success_count += 1
            else:
                print("✗")
        
        print(f"\nSuccessfully deleted {success_count}/{trips_to_delete} trips")
            
    finally:
        redis.disconnect()


if __name__ == '__main__':
    print("Trip Remover System - Examples\n")
    print("=" * 50)
    
    # Run examples
    try:
        example_1_delete_single_trip()
        example_2_list_all_trips()
        example_3_inspect_trip_before_deletion()
        example_4_delete_multiple_trips()
    except Exception as e:
        print(f"\nError running examples: {e}")
        print("\nMake sure you have:")
        print("1. Configured .env file with correct Redis credentials")
        print("2. Installed dependencies: pip install -r requirements.txt")
        print("3. Redis server is running and accessible")

