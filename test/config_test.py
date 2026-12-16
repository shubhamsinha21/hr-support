import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent 
sys.path.insert(0, str(PROJECT_ROOT))

# __file__ gives the location of config_test.py.
# .parent takes you to test/.
# .parent.parent takes you to the project root.ells Python to search the project root for imports.
# sys.path.insert() tells Python to search the project root for imports.

from app.config import Settings

from app.config import settings
print(settings().aws_region)