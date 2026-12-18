"""Caching and fallback mechanism for real-time data."""
import time
import json
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from utils import get_logger

logger = get_logger("cache_manager")

class CacheManager:
    def __init__(self, cache_dir: str = "cache", default_ttl: int = 30):
        self.cache_dir = cache_dir
        self.default_ttl = default_ttl  # seconds
        self.memory_cache = {}
        
        # Create cache directory if it doesn't exist
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
    
    def _get_cache_file_path(self, key: str) -> str:
        """Get file path for cached data."""
        safe_key = key.replace("/", "_").replace("\\", "_")
        return os.path.join(self.cache_dir, f"{safe_key}.json")
    
    def _is_expired(self, timestamp: datetime, ttl: int) -> bool:
        """Check if cached data is expired."""
        return (datetime.now() - timestamp).total_seconds() > ttl
    
    def get(self, key: str, ttl: Optional[int] = None) -> Optional[Any]:
        """Get data from cache (memory first, then file)."""
        ttl = ttl or self.default_ttl
        
        # Check memory cache first
        if key in self.memory_cache:
            data, timestamp = self.memory_cache[key]
            if not self._is_expired(timestamp, ttl):
                logger.debug(f"Cache hit (memory): {key}")
                return data
            else:
                # Remove expired memory cache
                del self.memory_cache[key]
        
        # Check file cache
        cache_file = self._get_cache_file_path(key)
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r') as f:
                    cached_data = json.load(f)
                
                timestamp = datetime.fromisoformat(cached_data.get('timestamp', '1970-01-01'))
                if not self._is_expired(timestamp, ttl):
                    logger.debug(f"Cache hit (file): {key}")
                    # Store in memory for faster access
                    self.memory_cache[key] = (cached_data['data'], timestamp)
                    return cached_data['data']
                else:
                    # Remove expired file cache
                    os.remove(cache_file)
                    logger.debug(f"Removed expired cache file: {key}")
                    
            except Exception as e:
                logger.error(f"Error reading cache file {key}: {e}")
                # Remove corrupted cache file
                try:
                    os.remove(cache_file)
                except:
                    pass
        
        logger.debug(f"Cache miss: {key}")
        return None
    
    def set(self, key: str, data: Any, ttl: Optional[int] = None) -> None:
        """Store data in cache (both memory and file)."""
        ttl = ttl or self.default_ttl
        timestamp = datetime.now()
        
        # Store in memory
        self.memory_cache[key] = (data, timestamp)
        
        # Store in file
        cache_file = self._get_cache_file_path(key)
        try:
            cached_data = {
                'data': data,
                'timestamp': timestamp.isoformat(),
                'ttl': ttl
            }
            
            with open(cache_file, 'w') as f:
                json.dump(cached_data, f, indent=2, default=str)
                
            logger.debug(f"Cached data: {key}")
            
        except Exception as e:
            logger.error(f"Error writing cache file {key}: {e}")
    
    def clear(self, pattern: Optional[str] = None) -> None:
        """Clear cache entries."""
        if pattern:
            # Clear specific pattern
            keys_to_remove = [k for k in self.memory_cache.keys() if pattern in k]
            for key in keys_to_remove:
                del self.memory_cache[key]
            
            # Clear matching files
            for filename in os.listdir(self.cache_dir):
                if pattern in filename:
                    try:
                        os.remove(os.path.join(self.cache_dir, filename))
                    except:
                        pass
        else:
            # Clear all
            self.memory_cache.clear()
            try:
                for filename in os.listdir(self.cache_dir):
                    os.remove(os.path.join(self.cache_dir, filename))
            except:
                pass
        
        logger.info(f"Cleared cache: {pattern or 'all'}")
    
    def cleanup_expired(self) -> None:
        """Remove all expired cache entries."""
        current_time = datetime.now()
        
        # Clean memory cache
        expired_keys = []
        for key, (data, timestamp) in self.memory_cache.items():
            if self._is_expired(timestamp, self.default_ttl):
                expired_keys.append(key)
        
        for key in expired_keys:
            del self.memory_cache[key]
        
        # Clean file cache
        try:
            for filename in os.listdir(self.cache_dir):
                cache_file = os.path.join(self.cache_dir, filename)
                try:
                    with open(cache_file, 'r') as f:
                        cached_data = json.load(f)
                    
                    timestamp = datetime.fromisoformat(cached_data.get('timestamp', '1970-01-01'))
                    ttl = cached_data.get('ttl', self.default_ttl)
                    
                    if self._is_expired(timestamp, ttl):
                        os.remove(cache_file)
                        
                except:
                    # Remove corrupted files
                    try:
                        os.remove(cache_file)
                    except:
                        pass
        except:
            pass
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")

# Global instances
cache_manager = CacheManager()

def cached_call(key: str, func, ttl: Optional[int] = None):
    """Cache successful calls and return None when the source fails."""
    def wrapper(*args, **kwargs):
        cache_key = f"{key}_{hash(str(args) + str(kwargs))}"
        
        # Try to get from cache
        result = cache_manager.get(cache_key, ttl)
        if result is not None:
            return result
        
        # Call the function
        try:
            result = func(*args, **kwargs)
            if result is not None:
                cache_manager.set(cache_key, result, ttl)
            return result
        except Exception as e:
            logger.error(f"Error in cached call {key}: {e}")
            return None
    
    return wrapper

def cleanup_cache():
    """Clean up expired cache entries."""
    cache_manager.cleanup_expired()
