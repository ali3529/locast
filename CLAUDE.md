# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Locust-based load testing framework for testing joordaroo.com and related services. The project uses Docker Compose to run Locust in a distributed master-worker architecture.

## Running Tests

Start load tests with default configuration (1 master + 1 worker):
```bash
docker-compose up
```

Scale to multiple workers for distributed load testing:
```bash
docker-compose up --scale worker=4
```

Access the Locust web UI at: http://127.0.0.1:8089

## Test Files Architecture

### Production Test Files (test/)

- **test/joordaroo_advanced_locustfile.py** - Most realistic production test with multiple user types, logging, and analytics:
  - RealisticBrowsingUser (60%) - detailed browsing with timing simulation
  - RealisticShoppingUser (30%) - complete shopping journey with cart management
  - MobileUserRealistic (10%) - mobile-specific user agents and patterns
  - Includes event listeners for test start/stop with statistics summary
  - Configured in docker-compose.yaml by default

- **test/joordaroo_locustfile.py** - Comprehensive multi-user simulation:
  - BrowsingUser (70%) - casual browsing, categories, search, static assets
  - ShoppingUser (20%) - sequential cart workflow with API interactions
  - MobileUser (10%) - mobile browsing patterns
  - APIUser (5%) - direct API endpoint testing
  - StressTestUser (0% default) - enable for aggressive stress testing by changing weight

### Legacy/Example Files (root)

- **locustfile.py** - Simple homepage test with commented endpoint examples

- **locustfile1.py** - URL shortener/redirect testing (301/302 validation)

- **media_center_upload.py** - File upload testing for gateway.demo.jdro.ir/platform/medias (requires image.jpg)

- **locustfile2.py** - Legacy HttpLocust API example (deprecated syntax)

- **locustfile3.py** - Wikipedia reference example

## Switching Test Files

To run a different test file, modify [docker-compose.yaml](docker-compose.yaml) line 10 and 16:

```yaml
# Change from:
command: -f /mnt/locust/locustfile.py --master -H https://joordaroo.com

# To (for example):
command: -f /mnt/locust/media_center_upload.py --master -H https://gateway.demo.jdro.ir
```

Note: media_center_upload.py has a hardcoded host parameter, so the -H flag will be overridden.

## File Mounting

All files in the project directory are mounted to `/mnt/locust` inside the Docker containers. Reference files using this path when accessing resources from within test scripts.

## Test Results

Historical test results are stored in `tests results/` directory, organized by date and target domain.
