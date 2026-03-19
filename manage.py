#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from pathlib import Path


def _inject_local_venv_site_packages():
    """
    Allow `python manage.py ...` to work even when the local venv is not activated.
    """
    base_dir = Path(__file__).resolve().parent
    candidate_paths = [
        base_dir / "env" / "Lib" / "site-packages",
        base_dir / ".venv" / "Lib" / "site-packages",
    ]
    for site_packages in candidate_paths:
        if site_packages.exists():
            site_packages_str = str(site_packages)
            if site_packages_str not in sys.path:
                sys.path.insert(0, site_packages_str)
            return True
    return False


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        # Retry once with local venv site-packages if available.
        if _inject_local_venv_site_packages():
            try:
                from django.core.management import execute_from_command_line
            except ImportError:
                pass
            else:
                execute_from_command_line(sys.argv)
                return
        raise ImportError(
            "Couldn't import Django. Install dependencies with:\n"
            "  env\\Scripts\\python.exe -m pip install -r requirements.txt\n"
            "or activate your virtual environment first."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
