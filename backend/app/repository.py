import json
import logging
from pathlib import Path

from pydantic import ValidationError

from app.models import Listing

logger = logging.getLogger(__name__)

DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "sample_listings.json"
)

class DataLoadError(Exception):
    """The listings file as whole could not be loaded"""


def load_listings(path: Path = DEFAULT_DATA_PATH) -> list[Listing]:
    """Load and validate listings
    
    File level problems (missing, not JSON, not array) raise DataLoadError
    Record level problems (one bad listing) are logged and skipped, so one
    bad record from one feed can't take down search for everyone
    """

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        raise DataLoadError(f"Lisiting file not found: {path}") from e
    except json.JSONDecodeError as e:
        raise DataLoadError(f"Ivalid JSON in {path} : {e}") from e
    

    if not isinstance(raw, list):
        raise DataLoadError("Expected a JSON array of listings")

    listings: list[Listing] = []
    seen_keys: set[tuple[str, str]] = set()


    for index, item in enumerate(raw):
        try:
            listing = Listing.model_validate(item)
        except ValidationError as e:
            logger.warning("Skipping invalid record at index %d: %s", index, e)
            continue


        if listing.key in seen_keys:
            logger.warning("Skipping duplicate key %s at index %d", listing.key, index)
            continue

        seen_keys.add(listing.key)
        listings.append(listing)

    return listings