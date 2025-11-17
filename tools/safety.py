import config


def is_command_blocked(command: str) -> bool:
    """
    Return True if the command obviously contains dangerous patterns.
    This is a hard block.
    """
    cmd_lower = command.lower()
    for bad in config.ALWAYS_BLOCK_SUBSTRINGS:
        if bad in cmd_lower:
            return True
    return False


def is_command_whitelisted(command: str) -> bool:
    """
    Return True if the command starts with one of our known-safe prefixes.
    These are normal dev commands like 'pytest', 'npm test', etc.
    """
    stripped = command.strip()
    for prefix in config.SAFE_COMMAND_PREFIXES:
        if stripped.startswith(prefix):
            return True
    return False


def needs_confirmation(command: str) -> bool:
    """
    Decide whether this command should ask the user for confirmation.

    - If it's clearly dangerous -> True.
    - If it's whitelisted (safe dev command) -> False.
    - Otherwise -> True (ask the human).
    """
    if is_command_blocked(command):
        return True
    if is_command_whitelisted(command):
        return False
    return True
