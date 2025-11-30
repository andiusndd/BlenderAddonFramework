import argparse
import sys
import os
from pathlib import Path

# Add parent dir to path to import generators
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

from generators import feature_generator

def main():
    parser = argparse.ArgumentParser(description="Blender Addon Framework CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Command: create-feature
    create_parser = subparsers.add_parser("create-feature", help="Create a new feature")
    create_parser.add_argument("name", help="Name of the feature (e.g., my_awesome_tool)")
    create_parser.add_argument("--title", help="Display title (e.g., 'My Awesome Tool')", default=None)
    
    args = parser.parse_args()
    
    if args.command == "create-feature":
        feature_generator.generate(args.name, args.title)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
