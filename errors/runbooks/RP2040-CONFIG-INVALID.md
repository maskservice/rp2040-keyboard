# RP2040-CONFIG-INVALID: Keypad configuration rejected by the validation endpoint

## Error DSL

```log-error-dsl
{"category":"CONFIGURATION","causes":["A key or encoder uses an unavailable or duplicate GPIO.","A keycode or modifier is unknown, or a key or encoder object has the wrong shape."],"code":"RP2040-CONFIG-INVALID","doNot":["Keep request data and exception text out of the rejection log."],"meaning":"The validation endpoint returned valid=false for the submitted keypad configuration.","owner":"service:rp2040-keyboard","relatedEventTypes":["validation_failed"],"remediation":["Read the errors array returned to the caller.","Check the key fields and use the supported values returned by GET /api/keycodes.","Submit the corrected object to POST /api/validate."],"schema":"wellmanifest.logs/error/v1","severity":"WARNING","title":"Keypad configuration rejected by the validation endpoint","verification":["Check valid is true and errors is empty for the corrected object.","Run python -m pytest tests/test_validation_diagnostics.py."],"version":1}
```

## Situation

A caller submitted a configuration object to `POST /api/validate` and received `valid: false`. Requests rejected by FastAPI before the handler are reported as HTTP 422.

## Meaning

The validation endpoint returned valid=false for the submitted keypad configuration.

## Safe resolution

1. Read the errors array returned to the caller.
2. Check the key fields and use the supported values returned by GET /api/keycodes.
3. Submit the corrected object to POST /api/validate.

## Verification

Check valid is true and errors is empty for the corrected object. Run python -m pytest tests/test_validation_diagnostics.py.

## Do not

Keep request data and exception text out of the rejection log.

## Related events

The web handler logs one warning per rejection. For a planned query, the URTLog subprocess adapter emits the same code and the executor records an in-flight warning linked to that plan. The terminal result contains the validation outcome.
