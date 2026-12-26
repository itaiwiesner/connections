"""Load puzzles from a JSON file (all or nothing)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand

from game.importer import UploadValidationError, save_upload


class Command(BaseCommand):
    help = "Load puzzles from a JSON file (all or nothing)."

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument("file", type=Path, help="Path to a JSON file.")

    def handle(self, *args: Any, **options: Any) -> None:
        try:
            data = json.loads(options["file"].read_text())
        except (OSError, json.JSONDecodeError) as error:
            self.stderr.write(f"Could not read {options['file']}: {error}")
            return
        try:
            save_upload(data)
        except UploadValidationError as error:
            for index, fields in error.errors.items():
                for field, messages in fields.items():
                    for message in messages:
                        self.stderr.write(f"Puzzle {index} field {field}: {message}")
            return
        self.stdout.write(f"Loaded {len(data)} puzzle(s) from {options['file']}.")
