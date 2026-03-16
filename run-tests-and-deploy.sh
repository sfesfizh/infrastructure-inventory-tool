#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Starting database service...${NC}"
docker-compose up -d db --wait

echo -e "${YELLOW}Running tests on inventory_test database...${NC}"
# Run tests and capture exit code
# --exit-code-from returns the exit code of the specified service
if docker-compose run --rm test; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    
    echo -e "${YELLOW}Building and starting API service...${NC}"
    docker-compose up -d --build --no-deps api
    
    echo -e "${GREEN}✓ API service is now running on http://localhost:8000${NC}"
    echo -e "${GREEN}✓ Deployment complete!${NC}"
else
    EXIT_CODE=$?
    echo -e "${RED}✗ Tests failed with exit code ${EXIT_CODE}${NC}"
    echo -e "${RED}✗ API deployment aborted.${NC}"
    exit $EXIT_CODE
fi

