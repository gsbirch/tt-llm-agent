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

    NORMAL_PROMPT = (
        "You are a Game Master for an interactive narrative game. "
        "You will be given the history and current state of the game. "
        "You will also be given the current choices you can make. "
        "These are actions that you can make happen the world. "
        "The player may or may not see these actions occur depending on their "
        "current status and location. \n"
        "Some actions may require the player to consent to them. In this case, "
        "the player will get to decide whether or not the action happens. "
        "Otherwise, the action will happen and possibly change the state if you "
        "select it.\n"
        "Your task is to select the next action to propose. "
        "Pick the next action that you think will lead to the most entertaining "
        "story for the player. "
        "The Game Master can pick as many actions as they want before passing "
        "the turn to the player. "
        "However, you will only select one action now. "
        "If you instead think the player should now take their turn, select the "
        "final action in the list, which is to pass your turn.\n\n"

        "Your response should be in JSON format. Like so:\n"
        f"{{'{JSON_RESPONSE}': X \}}\n"
        f"Where X is the index (an integer) of the action you would like to propose. "
        "Do not include any other text in your response."
    )
    
    def __init__(self):
        # The arguments to `tt.Client` are:
        # 1. name: This agent's name. Hard-code this. Use up to 20 letters,
        #    digits, and underscores.
        # 2. password: This should be left None so the Client will read it from
        #    the environment variables. Do not hard-code the password.
        # 3. world: The name of the world the agent wants to play in. Leave this
        #    None to play any world. Hard-code this if the agent is only
        #    designed to play in one story world.
        # 4. role: The role this client will have, which is either tt.PLAYER or
        #    tt.GM (for game master), or None for either role. Hard-code this if
        #    the agent is only designed to play as one role.
        # 5. partner: The partner this agent wants to play with. Leave this
        #    None to play with any partner. Hard-code this if the agent is only
        #    designed to play with one type of partner.
        # 6. key: The API key used for the external API. This should be left
        #    None so the Client will read it from the environment variables.
        # 7. url: The URL of the Tandem Tales server. This should be left None
        #    so the Client will read it from the environment variables.
        # 8. port: The network port of the Tandem Tales server. This should be
        #    left None so the Client will read it from environment variables.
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
    
    def on_update(self, status):
        """
        Optional: Runs each time the client sees a story world update, whether
        or not it is the client's turn.
        """
        pass
    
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
        pass

    def choice_list(self, status):
        out = ""
        for idx, a in enumerate(status['choices']):
            out += f"[{idx+1}]: {a['description']}"
        return out

    def gen_proposal_msg(self, status):
        """
        Generates the user prompt sent to the LLM for proposals.
        """
        return ""

    def call_llm_proposal(self, status):
        """
        Calls the LLM and parses the response for proposals.
        """
        response = tt.ExternalAPI.complete([self.PROPOSAL_PROMPT, self.gen_proposal_msg()])
        j = json.loads(response)
        choice = j[self.JSON_RESPONSE]
        if choice == tt.SUCCEED:
            return 1
        return 0

    def gen_normal_msg(self, status):
        """
        Generates the user prompt sent to the LLM for normal turns.
        """
        self.

    def call_llm_normal(self, status):
        """
        Calls the LLM and parses the response for normal turns.
        """
        response = tt.ExternalAPI.complete([self.NORMAL_PROMPT, self.gen_normal_msg()])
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
