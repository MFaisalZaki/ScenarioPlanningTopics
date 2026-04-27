
import os
import z3

class Encoder:
    """!
    The main role of an Encoder is to receive a Unified Planning task and
    produce a SMT encoding.  This class is an interface for all encodings to
    implement.
    
    Typical encodings iteratively add layers (or timesteps) until the solver
    proves its satisfiability.  That is, finds a plan of a given number of
    steps. Therefore, encoders generally keep a record of which timesteps have
    been encoded.  Note that requirements of some encodings will leave some
    methods unimplemented if they do not need them.
    """

    def __iter__(self):
        """!
        The iterator goes through the raw actions, allowing a clean interface
        when for example extracting a plan from a model.
        """
        raise NotImplementedError
    
    def __len__(self):
        """!
        @returns the number of timesteps that have been encoded
        """
        raise NotImplementedError

    def create_variables(self, t):
        """!
        Creates the Z3 variables needed for a given timestep

        @param t: The timestep for which the variables need to be created
        """
        raise NotImplementedError

    def encode(self, t):
        """!
        Encodes and returns the formula for a single transition step (from t to t+1).

        @param t: the timestep to consider when encoding the single transition step
        """
        raise NotImplementedError

    def encode_initial_state(self):
        """!
        Encodes the initial state.
        @returns the encoded formula/s
        """
        raise NotImplementedError

    def encode_goal_state(self, t):
        """!
        Encodes the goal state.
        @returns the encoded formula/s
        """
        raise NotImplementedError

    def encode_actions(self, t):
        """!
        Encodes the transition function.
        @returns the encoded formula/s
        """
        raise NotImplementedError

    def encode_frame(self, t):
        """!
        Encodes the frame axioms.
        @returns the encoded formula/s
        """
        raise NotImplementedError

    def encode_execution_semantics(self):
        """!
        Encodes the possible needed mutexes between actions
        @returns the encoded formula/s
        """
        raise NotImplementedError
    
    def dumpProblem(self, solver, file_path=None, add_check_sat=True):    
        """ Dumps the current state of the asserts/vars to a file/stdout """
        # this is done to avoid printing lots of lets
        z3.set_option("pp.min_alias_size", 1000000)
        z3.set_option("pp.max_depth",1000000)
        content = str(solver.sexpr())

        if add_check_sat:
            content += "\n(check-sat)\n"

        if file_path:
            with open(file_path, 'w') as f:
                f.write(str(content))
                
        return content


class Modifier:
    """
    Modifier class.
    """
    def __init__(self, name):
        self.name = name
        self.mutexes = []

    def encode(self, encoder, actions) -> set:
        raise NotImplementedError('Modifier.encode() not implemented.')
