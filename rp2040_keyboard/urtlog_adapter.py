"""Read a keypad configuration from stdin for the URTLog subprocess adapter."""

import json
import sys

from rp2040_keyboard.firmware.validator import CONFIG_INVALID, validate_submission


def main():
    config = json.load(sys.stdin)
    if not isinstance(config, dict):
        raise SystemExit("Expected a JSON configuration object")
    result = validate_submission(config)
    if not result["valid"]:
        event = {"log_type": "warning", "payload": {"error_code": CONFIG_INVALID}}
        print("URTLOG_EVENT:" + json.dumps(event), file=sys.stderr)
    json.dump(result, sys.stdout, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
