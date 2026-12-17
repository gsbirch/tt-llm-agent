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

    def __init__(self):
        super().__init__('llm', None, None, None, None, None, None, None)
        self.id = LLMBaseline.next_id
        LLMBaseline.next_id += 1
    
    def __str__(self):
        return f"LLM Baseline {self.id}"
    
    def on_connect(self, connect):
        """
        Runs when the client connects to the server.
        """
        print(f"{self} has connected to the server.")
    
    def on_start(self, world, role, state):
        """
        Runs when the client starts its session.
        """
        print(f"{self} has started its session as the {role} in world \"{world['name']}\".")
    
    def on_choice(self, status):
        """
        Runs each time the world updates and it is the client's turn.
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
        Runs when the story reaches an ending.
        """
        print(f"{self} has reached an ending: \"{ending['description']}\"")
    
    def on_close(self):
        """
        Runs when the client stops normally by the `close` method or
        because the story ended. Does not run if client crashes.
        """
        print(f"{self} has closed.")
    
    def on_stop(self, message):
        """
        Runs when the session stops.
        """
        if message is None:
            print(f"{self} has stopped.")
        else:
            print(f"{self} has stopped: \"{message}\"")
    
    def on_disconnect(self):
        """
        Runs when the client disconnects from the server.
        """
        print(f"{self} has disconnected.")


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
