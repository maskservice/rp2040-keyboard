"""
Configuration validator for RP2040-One HID Keypad
==================================================

Validates GPIO conflicts and parameter ranges.
"""

from .generator import AVAILABLE_GPIOS, KEYCODES, VALID_MODIFIER_VALUES, PadConfig, modifier_tokens


def validate_config(config: PadConfig) -> tuple[bool, list[str]]:
    """Waliduje konfigurację pod kątem konfliktów GPIO i poprawności parametrów."""
    errors = []
    used_gpios = set()
    
    # Sprawdź przyciski
    for key in config.keys:
        if key.gpio not in AVAILABLE_GPIOS:
            errors.append(f"GPIO {key.gpio} nie jest dostępne")
        elif key.gpio in used_gpios:
            errors.append(f"GPIO {key.gpio} używane wielokrotnie")
        else:
            used_gpios.add(key.gpio)
            
        if key.keycode not in KEYCODES.values():
            errors.append(f"Nieznany keycode: {key.keycode}")
            
        try:
            tokens = modifier_tokens(key.modifier)
        except ValueError as error:
            errors.append(str(error))
        else:
            invalid_modifiers = [token for token in tokens if token not in VALID_MODIFIER_VALUES]
            if invalid_modifiers:
                errors.append(f"Nieznany modifier: {', '.join(invalid_modifiers)}")
    
    # Sprawdź enkoder
    if config.encoder:
        enc_gpios = [config.encoder.clk_gpio, config.encoder.dt_gpio, config.encoder.sw_gpio]
        for gpio in enc_gpios:
            if gpio not in AVAILABLE_GPIOS:
                errors.append(f"GPIO {gpio} enkodera nie jest dostępne")
            elif gpio in used_gpios:
                errors.append(f"GPIO {gpio} enkodera koliduje z innym pinem")
            else:
                used_gpios.add(gpio)
                
        if config.encoder.clk_gpio == config.encoder.dt_gpio:
            errors.append("CLK i DT enkodera nie mogą być tym samym pinem")
            
        if not (1 <= config.encoder.scroll_speed <= 10):
            errors.append("Scroll speed musi być między 1 a 10")
            
        if not (1 <= config.encoder.debounce_ms <= 50):
            errors.append("Debounce time musi być między 1 a 50 ms")
    
    return len(errors) == 0, errors

CONFIG_INVALID = "RP2040-CONFIG-INVALID"


def validate_submission(config: dict) -> dict:
    """Convert a configurator request into the validation result shared by both transports."""
    try:
        valid, errors = validate_config(PadConfig.from_dict(config))
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        valid, errors = False, [str(error)]
    return {"valid": valid, "errors": errors}


__all__ = ["CONFIG_INVALID", "validate_config", "validate_submission"]
