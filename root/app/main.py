"""
TODO
"""
import tt
import json

class LLMBaseline(tt.Client):
    """
    A Tandem Tales agent that calls an LLM to make all decisions
    
    Arguments:
        url (str): The URL of the Tandem Tales server.
        port (int): The network port of the Tandem Tales server.
    """
    
    # ID number that will be assigned to the next agent created.
    next_id = 0

    JSON_RESPONSE = 'respose'

    SYSTEM_NORMAL = "You are a Game Master for an interactive narrative game. " \
    "I will tell you what has happened so far and give you a list of what actions can happen next. " \
    "Your job is to select the best action to happen next in the story. " \
    "If instead you believe the player should now decide what happens next, select the last action, which is to pass your turn."

    SYSTEM_PROPOSAL = "You are a Game Master for an interactive narrative game. " \
    "The player of the game has proposed an action that they would like to take, your task will be to decide whether " \
    "to accept or reject their proposal. If you accept, the action will happen. Otherwise, nothing will happen."

    DOMAIN = "This story is set in a world called The Crown. The " \
    "kingdom is without a ruler. The would-be Heir to the throne has just had their " \
    "magical Crown stolen by a Bandit. Anyone who brings the Crown to the Palace " \
    "has the power to become enthroned as the new monarch. Other contenders " \
    "include the Guard in service to the Heir, or the potion-toting Alchemist. Players " \
    "choose their own paths for the Adventurer: to help restore the Heir, to help " \
    "someone else usurp the throne, or even to become the monarch themselves. "

    PROMPT_NORMAL = "Pick the next action that you think will lead to the most entertaining " \
    "story for the player. The Game Master can pick as many actions as they want before passing " \
    "the turn to the player. However, you will only select one action now. " \
    "Note that just because an action is possible does not mean it makes sense. For each action, consider it strictly from the perspective " \
    "of the character taking it. Ask yourself: given what that character currently believes and wants, would they choose to do this? A " \
    "character can only act on what they know and believe to be true right now. They cannot know things they have not observed, and " \
    "they would not take actions that conflict with their own goals.\n" \
    "Your response should be in JSON format. Like so:\n" \
    f"{{'{JSON_RESPONSE}': X \}}\n" \
    "Where X is the index (an integer) of the action you would like to propose. " \
    "Do not include any other text in your response.\n" \
    "Only select actions that make sense. Do not select actions that are possible but unmotivated. Do not use knowledge that the " \
    "acting character would not have. Do not invent new characters, objects, or actions. If none of the actions make sense return the index " \
    "of the last action, which is to pass the turn."

    PROMPT_PROPOSAL = "The player has proposed the following action:" \
    ""

    PROPOSAL_PROMPT = (
            "You are a Game Master for an interactive narrative game. "
            "You will be given the history and current state of the game. "
            "The player has proposed an action, your task will be to decide whether "
            "to accept or reject their proposal. If you accept, the action happens. "
            "if you reject, nothing happens. In either case, the players turn ends "
            "and control is passed to the Game Master. Make the choice that will "
            "result in the most entertaining story for the player. This may not "
            "always mean accepting their proposal.\n\n"
    
            "Your response should be in JSON format. Like so:\n"
            f"{{'{JSON_RESPONSE}': X \}}\n"
            f"Where X is either {tt.SUCCEED} or {tt.FAIL}."
            "Do not include any other text in your response."
        )

    def __init__(self):
        super().__init__('llm', None, None, None, None, None, None, None)
        self.id = LLMBaseline.next_id
        LLMBaseline.next_id += 1
    
    def __str__(self):
        return f"LLM Baseline {self.id}"
    
    def on_connect(self, connect):
        """
        Optional: Runs when the client connects to the server.
        """
        print(f"{self} has connected to the server.")
    
    def on_start(self, world, role, state):
        """
        Optional: Runs when the client starts its session.
        """
        print(f"{self} has started its session as the {role} in world \"{world['name']}\".")
    
    def on_choice(self, status):
        """
        Required: Runs each time the world updates and it is the client's turn.
        """
        choices = status['choices']
        count = len(choices)
        # If this is a proposal...
        if count == 2 and choices[0]['type'] == tt.SUCCEED and choices[1]['type'] == tt.FAIL:
            # Call the LLM to see whether to succeed or fail
            choice = self.call_llm_proposal(status)
        # If this is a normal turn...
        else:
            # If pass is the only option, do that.
            if count == 1:
                choice = 0
            # Otherwise, call the LLM.
            else:
                choice = self.call_llm_normal(status)
        print(f"{self} chooses: \"{choices[choice]['description']}\"")
        return choice
    
    def on_end(self, ending):
        """
        Optional: Runs when the story reaches an ending.
        """
        print(f"{self} has reached an ending: \"{ending['description']}\"")
    
    def on_close(self):
        """
        Optional: Runs when the client stops normally by the `close` method or
        because the story ended. Does not run if client crashes.
        """
        print(f"{self} has closed.")
    
    def on_stop(self, message):
        """
        Optional: Runs when the session stops.
        """
        if message is None:
            print(f"{self} has stopped.")
        else:
            print(f"{self} has stopped: \"{message}\"")
    
    def on_disconnect(self):
        """
        Optional: Run when the client disconnects from the server.
        """
        print(f"{self} has disconnected.")

    def history(self, status):
        """
        Generates a string describing the story so far.
        """
        output = "These are the events that have happened so far in the story:\n"
        for t in status['history']:
            output += t['description'] + '\n'
        # trim the last newline
        return output[0:-1]

    def state(self, status):
        """
        Generates a string describing the current state.
        """
        output = f"This is the current situation after those events: {status['description']}"
        return output

    def choice_list(self, status):
        out = "These are all of the actions that could possibly happen next:\n"
        for idx, a in enumerate(status['choices']):
            out += f"[{idx+1}]: {a['description']}\n"
        # Trim the last newline
        return out[0:-1]

    def gen_proposal_msg(self, status):
        """
        Generates the user prompt sent to the LLM for proposals.
        """
        # This LLM prompt is based on the one used previously by Senanayake in
        # this work: https://cs.uky.edu/~sgware/reading/papers/senanayake2026narrative.pdf
        big_prompt = (
                    self.DOMAIN + '\n' +
                    self.history(status) + '\n' + 
                    self.state(status) + '\n' + 
                    self.choice_list(status) + '\n' +
                    self.PROMPT_PROPOSAL
                )
        return big_prompt

    def call_llm_proposal(self, status):
        """
        Calls the LLM and parses the response for proposals.
        """
        response = tt.ExternalAPI.complete([self.SYSTEM_PROPOSAL, self.gen_proposal_msg()])
        j = json.loads(response)
        choice = j[self.JSON_RESPONSE]
        if choice == tt.SUCCEED:
            return 1
        return 0

    def gen_normal_msg(self, status):
        """
        Generates the user prompt sent to the LLM for normal turns.
        """
        # This LLM prompt is based on the one used previously by Senanayake in
        # this work: https://cs.uky.edu/~sgware/reading/papers/senanayake2026narrative.pdf
        big_prompt = (
            self.DOMAIN + '\n' +
            self.history(status) + '\n' + 
            self.state(status) + '\n' + 
            self.choice_list(status) + '\n' +
            self.PROMPT_NORMAL
        )
        return big_prompt

    def call_llm_normal(self, status):
        """
        Calls the LLM and parses the response for normal turns.
        """
        response = tt.ExternalAPI.complete([self.SYSTEM_NORMAL, self.gen_normal_msg()])
        j = json.loads(response)
        return j[self.JSON_RESPONSE]


class LLMBaselineFactory(tt.Factory):
    """
    TODO
    
    Arguments:
        max (int): The maximum number of clients that may be running at a time
            or 0 for no limit.
    """
    
    def __init__(self, max=0):
        super().__init__(max)
    
    def __str__(self):
        return 'LLM Baseline Factory'
    
    def on_start(self):
        """
        Optional: Runs when the factory starts.
        """
        print(f"{self} has started.")
    
    def create(self):
        """
        Required: Creates a new client.
        """
        return LLMBaseline()
    
    def on_close(self):
        """
        Optional: Runs when the factory is closed or because a client raised an
        exception. Does not run if the factory is interrupted.
        """
        print(f"{self} has been closed.")
    
    def on_stop(self):
        """
        Optional: Runs when the factory has stopped running and all clients
        have finished their sessions and disconnected.
        """
        print(f"{self} has stopped.")

# Start a new factory and run until it is closed or interrupted.
factory = LLMBaselineFactory()
factory.run()
