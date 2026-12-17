"""
Text and functions that are shared between the player and game master roles, for easy editing.
"""

import os

JSON_RESPONSE = 'respose'

DOMAIN = "This story is set in a world called The Crown. The " \
    "kingdom is without a ruler. The would-be Heir to the throne has just had their " \
    "magical Crown stolen by a Bandit. Anyone who brings the Crown to the Palace " \
    "has the power to become enthroned as the new monarch. Other contenders " \
    "include the Guard in service to the Heir, or the potion-toting Alchemist. Players " \
    "choose their own paths for the Adventurer: to help restore the Heir, to help " \
    "someone else usurp the throne, or even to become the monarch themselves. "

reasoning_level = os.getenv("reasoning", "low")

def history(status):
    """
    Generates a string describing the story so far.
    """
    output = "These are the events that have happened so far in the story:\n"
    for t in status['history']:
        output += t['description'] + '\n'
    # trim the last newline
    return output[0:-1]

def state(status):
    """
    Generates a string describing the current state.
    """
    output = f"This is the current situation after those events: {status['description']}"
    return output

def choice_list(status):
    out = "These are all of the actions that could possibly happen next:\n"
    for idx, a in enumerate(status['choices']):
        out += f"[{idx+1}]: {a['description']}\n"
    # Trim the last newline
    return out[0:-1]