# API endpoint
API_BASE_URL = "https://www.olx.pl/api/v1/offers"

# Request configuration
REQUEST_TIMEOUT = 15

# Pagination configuration
DEFAULT_LIMIT = 40

# Category mapping
CATEGORIES = {
    "apartments": 1307,
    "houses": 1309,
    "plot": 709,
    "real-estate-abroad": 4514
}

# Default API parameters
DEFAULT_PARAMS = {
    "offset": 0,
    "limit": DEFAULT_LIMIT,
    "suggest_filters": "true",
    "return_filters": "true",
}

#Retry configuration
MAX_ATTEMPTS = 3
RETRY_DELAY = 1

RETRYABLE_STATUS_CODES = {
    500, 
    502, 
    503, 
    504
}