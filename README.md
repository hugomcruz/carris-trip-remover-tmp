# Trip Remover System

This system identifies and deletes completed trip data from Redis. When trips are marked as completed, this tool removes all associated data including completion metadata and trip track streams.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables in `.env` file:
   - Redis connection details

## Docker Usage

Build the Docker image:
```bash
docker build -t trip-remover .
```

Run with Docker (passing environment variables):
```bash
docker run --rm \
  -e REDIS_HOST=your-redis-host \
  -e REDIS_PORT=6379 \
  -e REDIS_PASSWORD=your-password \
  -e REDIS_DB=0 \
  trip-remover --all
```

Or use an env file:
```bash
docker run --rm --env-file .env trip-remover --all
```

List trips:
```bash
docker run --rm --env-file .env trip-remover --list
```

Delete a specific trip:
```bash
docker run --rm --env-file .env trip-remover --trip-id <trip_id>
```

## Usage

Run the main script to delete completed trips:
```bash
python main.py
```

Delete a specific trip:
```bash
python main.py --trip-id <trip_id>
```

List all trips in Redis:
```bash
python main.py --list
```

Show information about a trip:
```bash
python main.py --info <trip_id>
```

## Data Flow

1. **Redis `trip:*:completion`**: Trip completion metadata is found and deleted
2. **Redis STREAM**: Trip track streams are found and deleted

## Project Structure

- `main.py` - Main orchestration script
- `redis_client.py` - Redis connection and data operations
- `examples.py` - Example usage patterns
- `explore_redis.py` - Redis exploration utilities
- `test_one_trip.py` - Test script for single trip processing
- `.env` - Environment configuration (not in git)
