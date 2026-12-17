"""
Contains the text and functions for creating prompts for the Game Master role.
"""

import tt
import shared as s
import json

SYSTEM_NORMAL = "You are a Game Master for an interactive narrative game. " \
    "I will tell you what has happened so far and give you a list of what actions can happen next. " \
    "Your job is to select the best action to happen next in the story. " \
    "If instead you believe the player should now decide what happens next, select the last action, which is to pass your turn."

SYSTEM_PROPOSAL = "You are a Game Master for an interactive narrative game. " \
    "The player of the game has proposed an action that they would like to take, your task will be to decide whether " \
    "to accept or reject their proposal. If you accept, the action will take effect. Otherwise, nothing will happen."

PROMPT_NORMAL = "Pick the next action that you think will lead to the most entertaining " \
    "story for the player. The Game Master can pick as many actions as they want before passing " \
    "the turn to the player. However, you will only select one action now. " \
    "Note that just because an action is possible does not mean it makes sense. For each action, consider it strictly from the perspective " \
    "of the character taking it. Ask yourself: given what that character currently believes and wants, would they choose to do this? A " \
    "character can only act on what they know and believe to be true right now. They cannot know things they have not observed, and " \
    "they would not take actions that conflict with their own goals.\n" \
    "Your response should be in JSON format. Like so:\n" \
    f"{{'{s.JSON_RESPONSE}': X \}}\n" \
    "Where X is the index (an integer) of the action you would like to propose. " \
    "Do not include any other text in your response.\n" \
    "Only select actions that make sense. Do not select actions that are possible but unmotivated. Do not use knowledge that the " \
    "acting character would not have. Do not invent new characters, objects, or actions. If none of the actions make sense return the index " \
    "of the last action, which is to pass the turn."

def gen_proposal_prompt(player_action):
    """
    Generates the "Prompt" section based on what action the user is proposing.
    """

    # consenting represents the characters, other than the player,
    # that must consent to the action.
    # So the LLM must reason about whether they would consent.
    consenting = [ x['name'] for x in player_action['action']['consenting']]
    consenting.remove('Adventurer')

    basic = "The player has proposed the following action:" \
        f"{player_action['description']}\n" \
        "You should choose whether the action succeeds or fails based on what would make the best story." \
        "This may not mean always allowing the player's actions to succeed."
    if len(consenting) > 0:
        next = f"The following characters must consent to this action: {", ".join(consenting)}" \
            "Note that just because an action is possible does not mean it makes sense. For each character, consider the action strictly from the perspective " \
            "of the character taking it. Ask yourself: given what that character currently believes and wants, would they choose to do consent to this action?" \
            "Characters will not take actions that conflict with their own goals." \
            "If you believe any of the listed characters would not consent, you should reject the action.\n"
    else:
        next = "The player is the only character that needs to consent, but any other mentioned characters may be impacted by the action.\n"

    formatting = "Your response should be in JSON format. Like so:\n" \
        f"{{'{s.JSON_RESPONSE}': X \}}\n" \
        f"Where X is either '{tt.SUCCEED}' or '{tt.FAIL}'." \
        "Do not include any other text in your response."

    return basic + next + formatting
     

def gen_proposal_msg(status):
    """
    Generates the user prompt sent to the LLM for proposals.
    """
    # This LLM prompt is based on the one used previously by Senanayake in
    # this work: https://cs.uky.edu/~sgware/reading/papers/senanayake2026narrative.pdf
    big_prompt = (
                s.DOMAIN + '\n' +
                s.history(status) + '\n' + 
                s.state(status) + '\n' + 
                s.choice_list(status) + '\n' +
                gen_proposal_prompt(status['history'][-1])
            )
    return big_prompt

def call_llm_proposal(status):
    """
    Calls the LLM and parses the response for proposals.
    """
    response = tt.ExternalAPI.complete([SYSTEM_PROPOSAL, gen_proposal_msg(status)], reasoning=s.reasoning_level)
    j = json.loads(response)
    choice = j[s.JSON_RESPONSE]
    if choice == tt.SUCCEED:
        return 1
    return 0

def gen_normal_msg(status):
    """
    Generates the user prompt sent to the LLM for normal turns.
    """
    # This LLM prompt is based on the one used previously by Senanayake et al. in
    # this work: https://cs.uky.edu/~sgware/reading/papers/senanayake2026narrative.pdf
    big_prompt = (
        s.DOMAIN + '\n' +
        s.history(status) + '\n' + 
        s.state(status) + '\n' + 
        s.choice_list(status) + '\n' +
        PROMPT_NORMAL
    )
    return big_prompt

def call_llm_normal(status):
    """
    Calls the LLM and parses the response for normal turns.
    """
    response = tt.ExternalAPI.complete([SYSTEM_NORMAL, gen_normal_msg(status)], reasoning=s.reasoning_level)
    j = json.loads(response)
    return j[s.JSON_RESPONSE]