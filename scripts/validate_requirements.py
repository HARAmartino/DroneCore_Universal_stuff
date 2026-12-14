#!/usr/bin/env python3
import sys
from validate_repository import main
if __name__ == "__main__":
    sys.argv[1:] = ["--only", "requirements"]
    sys.exit(main())
