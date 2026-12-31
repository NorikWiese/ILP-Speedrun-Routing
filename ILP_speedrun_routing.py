# Imports
from graphviz import Digraph
from typing import List
from ortools.linear_solver import pywraplp
import math
import json

# Conditions
class Condition:
    def toString(self) -> str:
        return "Nani?"
    
    def toJSON(self) -> str:
        return "Nani?"

    @staticmethod
    def fromString(input : str):
        if input.startswith("Atom("):
            return Atom(input == "Atom(True)")
        if input.startswith("not("):
            return Not(Condition.fromString(input[4:-1]))
        if input.startswith("CheckBool("):
            parameters = input[10:-1].split(", ")
            return(CheckBool(
                parameters[0],
                parameters[1] == "True"
            ))
        if input.startswith("CompareBool("):
            parameters = input[12:-1].split(", ")
            return(CompareBool(
                parameters[0],
                parameters[1],
                parameters[2] == "True"
            ))
        if input.startswith("CheckInt("):
            parameters = input[9:-1].split(", ")
            return(CheckInt(
                parameters[0],
                int(parameters[1]),
                parameters[2] == "True",
                parameters[3] == "True"
            ))
        if input.startswith("CompareIntI("):
            parameters = input[12:-1].split(", ")
            return(CompareIntInequality(
                parameters[0],
                parameters[1],
                parameters[2] == "True",
                parameters[3] == "True"
            ))
        if input.startswith("CompareIntE("):
            parameters = input[12:-1].split(", ")
            return(CompareIntEquality(
                parameters[0],
                parameters[1],
                parameters[2] == "True"
            ))
        if input.startswith("and"):
            count = 0
            found = False
            for index in range(len(input))[3:]:
                if (not found):
                    if (input[index] == "("):
                        count = count + 1
                    elif (input[index] == ")"):
                        count = count - 1
                        if (count == 0):
                            # return True
                            return(And(
                                Condition.fromString(input[4:index]),
                                Condition.fromString(input[index+2:-1])
                            ))
        if input.startswith("or"):
                    count = 0
                    found = False
                    for index in range(len(input))[2:]:
                        if (not found):
                            if (input[index] == "("):
                                count = count + 1
                            elif (input[index] == ")"):
                                count = count - 1
                                if (count == 0):
                                    # return True
                                    return(Or(
                                        Condition.fromString(input[3:index]),
                                        Condition.fromString(input[index+2:-1])
                                    ))

        return Atom(True)

class Atom(Condition):
    def __init__(self, value : bool):
        self.value = value

    def toString(self):
        return str(self.value)
    
    def toJSON(self) -> str:
        return "Atom(" + str(self.value) + ")"

class Not(Condition):
    def __init__(self, a : Condition):
        self.a = a

    def toString(self):
        return "not(" + self.a.toString() + ")"
    
    def toJSON(self) -> str:
        return "not(" + self.a.toJSON() + ")"

class And(Condition):
    def __init__(self, a : Condition, b : Condition):
        self.a = a
        self.b = b

    def toString(self):
        return "(" + self.a.toString() + " and " + self.b.toString() + ")"
    
    def toJSON(self) -> str:
        return "and(" + self.a.toJSON() + ")(" + self.b.toJSON() + ")"

class Or(Condition):
    def __init__(self, a : Condition, b : Condition):
        self.a = a
        self.b = b

    def toString(self):
        return "(" + self.a.toString() + " or " + self.b.toString() + ")"
    
    def toJSON(self) -> str:
        return "or(" + self.a.toJSON() + ")(" + self.b.toJSON() + ")"

class CheckBool(Condition):
    def __init__(self, var : str, val : bool):
        self.var = var
        self.val = val

    def toString(self):
        return "(" + self.var + " == " + str(self.val) + ")"
    
    def toJSON(self) -> str:
        return "CheckBool(" + self.var + ", " + str(self.val) + ")"

class CompareBool(Condition):
    def __init__(self, var1 : str, var2 : str, equals : bool):
        self.var1 = var1
        self.var2 = var2
        self.equals = equals

    def toString(self):
        return "(" + self.var1 + (" == " if self.equals else " != ") + self.var2 + ")"
    
    def toJSON(self) -> str:
        return "CompareBool(" + ", ".join([self.var1, self.var2, str(self.equals)]) + ")"

class CheckInt(Condition):
    def __init__(self, var : str, val : int, less : bool, equals_ok : bool):
        self.var = var
        self.val = val
        self.less = less
        self.equals_ok = equals_ok
    
    def toString(self):
        return "(" + self.var + (" <" if self.less else " >") + ("= " if self.equals_ok else " ") + str(self.val) + ")"
    
    def toJSON(self) -> str:
        return "CheckInt(" + ", ".join([self.var, str(self.val), str(self.less), str(self.equals_ok)]) + ")"

class CompareIntInequality(Condition):
    def __init__(self, var1 : str, var2 : str, less : bool, equals_ok : bool):
        self.var1 = var1
        self.var2 = var2
        self.less = less
        self.equals_ok = equals_ok

    def toString(self):
        return "(" + self.var1 + (" <" if self.less else (" >")) + ("= " if self.equals_ok else " ") + self.var2 + ")"
    
    def toJSON(self) -> str:
        return "CompareIntI(" + ", ".join([self.var1, self.var2, str(self.less), str(self.equals_ok)]) + ")"

class CompareIntEquality(Condition):
    def __init__(self, var1 : str, var2 : str, equals : bool):
        self.var1 = var1
        self.var2 = var2
        self.equals = equals

    def toString(self):
        return "(" + self.var1 + (" =" if self.equals else (" !")) + "= " + self.var2 + ")"
    
    def toJSON(self) -> str:
        return "CompareIntE(" + ", ".join([self.var1, self.var2, str(self.equals)]) + ")"

# Operations
class Operation:
    def toString(self) -> str:
        return "Nani?"
    
    def toJSON(self) -> str:
        return "Nani?"

    @staticmethod
    def fromString(input : str):
        if (input.startswith("SetBool(")):
            parameters = (input[(input.index("(")+1):-1]).split(", ")
            return SetBool(parameters[0], (parameters[1] == "True"))
        elif (input.startswith("SetInt(")):
            parameters = (input[(input.index("(")+1):-1]).split(", ")
            return SetInt(parameters[0], int(parameters[1]))
        elif (input.startswith("ChangeInt(")):
            parameters = (input[(input.index("(")+1):-1]).split(", ")
            return ChangeInt(parameters[0], int(parameters[1]))
        return SetBool("lol", False)

class SetBool(Operation):
    def __init__(self, var : str, val : bool):
        self.var = var
        self.val = val

    def toString(self):
        return "set " + self.var + " to " + ("True" if self.val else "False")
    
    def toJSON(self) -> str:
        return "SetBool(" + ", ".join([self.var, str(self.val)]) + ")"

class SetInt(Operation):
    def __init__(self, var : str, val : int):
        self.var = var
        self.val = val

    def toString(self):
        return "set " + self.var + " to " + str(self.val)
    
    def toJSON(self) -> str:
        return "SetInt(" + ", ".join([self.var, str(self.val)]) + ")"

class ChangeInt(Operation):
    def __init__(self, var : str, val : int):
        self.var = var
        self.val = val

    def toString(self):
        return "change " + self.var + " by " + str(self.val)
    
    def toJSON(self) -> str:
        return "ChangeInt(" + ", ".join([self.var, str(self.val)]) + ")"

# Graph
class Node:
    def __init__(self, name : str):
        self.name = name

    def toJSON(self):
        return json.dumps({"name": self.name})

class Edge:
    def __init__(self, from_node : Node, to_node : Node, time, condition : Condition, operations : List[Operation], hidden : bool = False, desc : str = ""):
        self.from_node = from_node
        self.to_node = to_node
        self.time = time
        self.condition = condition
        self.operations = operations
        self.hidden = hidden
        self.desc = desc

    def toJSON(self):
        return json.dumps({
            "from_node": self.from_node.name,
            "to_node": self.to_node.name,
            "time": self.time,
            "condition": self.condition.toJSON(),
            "operations": "|".join([op.toJSON() for op in self.operations]),
            "hidden": self.hidden,
            "desc": self.desc
        })

class Variable:
    def __init__(self, name : str, is_bool : bool, initial : int, upper = None, lower = None):
        self.name = name
        self.is_bool = is_bool
        self.initial = initial
        self.upper = upper if (upper != None) else math.inf
        self.lower = lower if (lower != None) else -math.inf

    def toJSON(self):
        return json.dumps({
            "name": self.name,
            "is_bool": self.is_bool,
            "initial": self.initial,
            "upper": self.upper,
            "lower": self.lower
        })

class Graph:
    def __init__(self, nodes : List[Node], edges : List[Edge], variables : List[Variable]):
        self.nodes = nodes
        self.edges = edges
        self.variables = variables

    def toJSON(self, filename = "output"):
        with open(filename + ".txt", "w") as f:
            f.write("# Nodes:\n")
            for node in self.nodes:
                f.write("N:" + node.toJSON())
                f.write("\n")
            f.write("\n")

            f.write("# Variables:\n")
            for var in self.variables:
                f.write("V:" + var.toJSON())
                f.write("\n")
            f.write("\n")

            f.write("# Edges:\n")
            for edge in self.edges:
                f.write("E:" + edge.toJSON())
                f.write("\n")

    @staticmethod
    def from_file(filename):
        nodes = []
        variables = []
        edges = []

        with open(filename, "r") as f:
            for line in f:
                if (len(line) > 1):
                    if (line[0] != "#"):
                        dict = json.loads(line[line.index("{"):line.index("}")+1])
                        match line[0]:
                            case "N":
                                nodes.append(
                                    Node(dict["name"])
                                )
                            case "V":
                                variables.append(
                                    Variable(
                                        dict["name"],
                                        dict["is_bool"],
                                        dict["initial"],
                                        dict["upper"],
                                        dict["lower"]
                                    )
                                )
                            case "E":
                                edges.append(
                                    Edge(
                                        next(node for node in nodes if node.name == dict["from_node"]),
                                        next(node for node in nodes if node.name == dict["to_node"]),
                                        dict["time"],
                                        Condition.fromString(dict["condition"]),
                                        [Operation.fromString(op) for op in dict["operations"].split("|")] if (len(dict["operations"]) != 0) else [],
                                        dict["hidden"],
                                        dict["desc"]
                                    )
                                )
                
        return Graph(nodes, edges, variables)

# Graph Visualization
def toDigraph(graph : Graph) -> Digraph:
    nodes = graph.nodes
    edges = graph.edges
    dot = Digraph()

    for node in nodes:
        dot.node(node.name)

    for i in range(len(edges)):
        edge = edges[i]                
        if (not edge.hidden):
            dot.edge(
                edge.from_node.name,
                edge.to_node.name,
                tooltip =
                    ((edge.desc + "\n") if (edge.desc != "") else "") + 
                    "time = " + str(edge.time) +
                    "\ncondition = " + edge.condition.toString() +
                    "\noperations = " + ((''.join(map(lambda x : "\n    " + x.toString(), edge.operations))) if len(edge.operations) != 0 else "None"),
                penwidth="2",
                label=str(i)
            )
    
    return dot

def resultsToDigraph(graph : Graph, x_n_i : List[List[pywraplp.Variable]]):
    edges = graph.edges
    dot = Digraph()
    for n in range(len(x_n_i)):
        for i in range(len(x_n_i[n])):
            if (x_n_i[n][i].solution_value() == 1):
                edge = edges[i]
                dot.edge(
                    edge.from_node.name,
                    edge.to_node.name,
                    label=str(n)
                )
    return dot

# Graph -> ILP translation
def graph_to_ILP(graph : Graph, start : Node, goal : Node, n_max : int):
    # extract information
    nodes = graph.nodes
    edges = graph.edges
    vars = graph.variables
    initials = {v.name: v.initial for v in vars}
    upper_bounds = {v.name: v.upper for v in vars}
    lower_bounds = {v.name: v.lower for v in vars}
    is_bool = {v.name: v.is_bool for v in vars}
    setters = {v.name: [] for v in vars}

    ## no double var names
    if (len([var.name for var in vars]) != len(set([var.name for var in vars]))):
        raise Exception("all variables need unique names")
    for edge in edges:
        # All to and from nodes are in Nodes list
        if (edge.from_node not in nodes):
            raise Exception(edge.from_node.name + " in edge to " + edge.to_node.name + " not in nodes")
        if (edge.to_node not in nodes):
            raise Exception(edge.to_node.name + " in edge from " + edge.from_node.name + " not in nodes")
        # int conditions use int vars (analoguous for bool)
        # bounds available for all vars that get compared with others
        def recursive_condition_sanity_check(condition : Condition):
            match condition:
                case CheckBool():
                    if (not is_bool[condition.var]):
                        raise Exception(condition.var + " is an int variable and shouldnt be used in CheckBool")
                case CompareBool():
                    if (not is_bool[condition.var1]):
                        raise Exception(condition.var1 + " is an int variable and shouldnt be used in CheckBool")
                    if (not is_bool[condition.var2]):
                        raise Exception(condition.var2 + " is an int variable and shouldnt be used in CheckBool")
                case CheckInt():
                    if (is_bool[condition.var]):
                        raise Exception(condition.var + " is a bool variable and shouldnt be used in CompareIntInequality")
                case CompareIntEquality():
                    if (is_bool[condition.var1]):
                        raise Exception(condition.var1 + " is a bool variable and shouldnt be used in CompareIntInequality")
                    if (is_bool[condition.var2]):
                        raise Exception(condition.var2 + " is a bool variable and shouldnt be used in CompareIntInequality")
                    if (lower_bounds[condition.var1] == -math.inf):
                        raise Exception(condition.var1 + " gets compared to another variable somewhere and therefor needs a lower bound")
                    if (upper_bounds[condition.var1] == math.inf):
                        raise Exception(condition.var1 + " gets compared to another variable somewhere and therefor needs an upper bound")
                    if (lower_bounds[condition.var2] == -math.inf):
                        raise Exception(condition.var2 + " gets compared to another variable somewhere and therefor needs a lower bound")
                    if (upper_bounds[condition.var2] == math.inf):
                        raise Exception(condition.var2 + " gets compared to another variable somewhere and therefor needs an upper bound")
                case CompareIntInequality():
                    if (is_bool[condition.var1]):
                        raise Exception(condition.var1 + " is a bool variable and shouldnt be used in CompareIntEquality")
                    if (is_bool[condition.var2]):
                        raise Exception(condition.var2 + " is a bool variable and shouldnt be used in CompareIntEquality")
                    if condition.less: # var1 < var2
                        if (upper_bounds[condition.var1] == math.inf):
                            raise Exception(condition.var1 + " gets compared to another variable somewhere and therefor needs an upper bound")
                        if (lower_bounds[condition.var2] == -math.inf):
                            raise Exception(condition.var2 + " gets compared to another variable somewhere and therefor needs a lower bound")
                    else: # var1 > var2
                        if (lower_bounds[condition.var1] == -math.inf):
                            raise Exception(condition.var1 + " gets compared to another variable somewhere and therefor needs a lower bound")
                        if (upper_bounds[condition.var2] == math.inf):
                            raise Exception(condition.var2 + " gets compared to another variable somewhere and therefor needs an upper bound")
                case And():
                    recursive_condition_sanity_check(condition.a)
                    recursive_condition_sanity_check(condition.b)
                case Or():
                    recursive_condition_sanity_check(condition.a)
                    recursive_condition_sanity_check(condition.b)
                case _:
                    pass
        recursive_condition_sanity_check(edge.condition)
        for operation in edge.operations:      
            if type(operation) == SetInt:
                # bounds available for all vars that get set
                if (lower_bounds[operation.var] == -math.inf):
                    raise Exception(operation.var + " gets Set somewhere and therefor needs a lower bound")
                if (upper_bounds[operation.var] == math.inf):
                    raise Exception(operation.var + " gets Set somewhere and therefor needs an upper bound")
                # seters dont break bounds
                if (operation.val < lower_bounds[operation.var]):
                    raise Exception("seter for " + operation.var + " breaks lower bound of " + str(lower_bounds[operation.var]))
                if (operation.val > upper_bounds[operation.var]):
                    raise Exception("seter for " + operation.var + " breaks upper bound of " + str(upper_bounds[operation.var]))
            match operation:
                case SetBool():
                    if (not is_bool[operation.var]):
                        raise Exception(operation.var + " is an int variable and shouldnt be used in SetBool")
                case ChangeInt():
                    if (is_bool[operation.var]):
                        raise Exception(operation.var + " is a bool variable and shouldnt be used in ChangeInt")
                case SetInt():
                    if (is_bool[operation.var]):
                        raise Exception(operation.var + " is a bool variable and shouldnt be used in SetInt")
    ## no set edges break bounds
    for var in vars:
        ## bool initial values are 0 or 1
        if var.is_bool:
            if (initials[var.name] not in [0, 1]):
                raise Exception(var.name + " initial value is neither 0 nor 1")
        ## no initial values break bounds
        else:
            if (initials[var.name] > upper_bounds[var.name]):
                raise Exception(var.name + " initial value to high")
            if (initials[var.name] < lower_bounds[var.name]):
                raise Exception(var.name + " initial value to low")
    ## start is in nodes
    if (start not in nodes):
        raise Exception("start node not part of the graph")
    ## goal is in nodes
    if (goal not in nodes):
        raise Exception("goal node not part of the graph")

    # pre-processing the graph
    ## de-morganing all negations down to the bottom
    def recursive_negation_elimination(condition : Condition) -> Condition:
        match condition:
            case Atom():
                return condition
            case Not():
                match condition.a:
                    case Atom():
                        return Atom(not condition.a.value)
                    case Not():
                        return recursive_negation_elimination(condition.a.a)
                    case And():
                        return Or(
                            recursive_negation_elimination(Not(condition.a.a)),
                            recursive_negation_elimination(Not(condition.a.b)))
                    case Or():
                        return And(
                            recursive_negation_elimination(Not(condition.a.a)),
                            recursive_negation_elimination(Not(condition.a.b)))
                    case CheckBool():
                        return CheckBool(condition.a.var, not condition.a.val)
                    case CompareBool():
                        return CompareBool(condition.a.var1, condition.a.var2, condition.a.equals)
                    case CheckInt():
                        return CheckInt(condition.a.var, condition.a.val, not condition.a.less, not condition.a.equals_ok)
                    case CompareIntEquality():
                        return CompareIntEquality(condition.a.var1, condition.a.var2, condition.a.equals)
                    case CompareIntInequality():
                        return CompareIntInequality(condition.a.var1, condition.a.var2, not condition.a.less, not condition.a.equals_ok)
            case And():
                return And(recursive_negation_elimination(condition.a), recursive_negation_elimination(condition.b))
            case Or():
                return Or(recursive_negation_elimination(condition.a), recursive_negation_elimination(condition.b))
            case CheckBool():
                return condition
            case CompareBool():
                return condition
            case CheckInt():
                return condition
            case CompareIntEquality():
                return condition
            case CompareIntInequality():
                return condition
        return Atom(True)

    for edge in edges:
        edge.condition = recursive_negation_elimination(edge.condition)

    ## splitting ANDs and ORs into seperate Edges
    new_node_index = 0
    def split_ors_ands(edge : Edge) -> tuple[list[Node], list[Edge]]:
        match edge.condition:
            case Atom():
                return ([], [edge])
            case And():
                nonlocal new_node_index
                new_node_index = new_node_index + 1
                new_node = Node("split " + str(new_node_index))
                new_a = Edge(edge.from_node, new_node, edge.time, edge.condition.a, [], edge.hidden, edge.desc)
                new_b = Edge(new_node, edge.to_node, 0, edge.condition.b, edge.operations, edge.hidden, edge.desc)
                new_a_split = split_ors_ands(new_a)
                new_b_split = split_ors_ands(new_b)
                new_nodes = [new_node]
                new_nodes.extend(new_a_split[0])
                new_nodes.extend(new_b_split[0])
                new_edges = new_a_split[1]
                new_edges.extend(new_b_split[1])
                return (new_nodes, new_edges)
            case Or():
                new_a = Edge(edge.from_node, edge.to_node, edge.time, edge.condition.a, edge.operations, edge.hidden, edge.desc)
                new_b = Edge(edge.from_node, edge.to_node, edge.time, edge.condition.b, edge.operations, edge.hidden, edge.desc)
                new_a_split = split_ors_ands(new_a)
                new_b_split = split_ors_ands(new_b)
                new_nodes = []
                new_nodes.extend(new_a_split[0])
                new_nodes.extend(new_b_split[0])
                new_edges = []
                new_edges.extend(new_a_split[1])
                new_edges.extend(new_b_split[1])
                return (new_nodes, new_edges)
            case CheckBool():
                return ([], [edge])
            case CompareBool():
                return ([], [edge])
            case CheckInt():
                return ([], [edge])
            case CompareIntEquality():
                return ([], [edge])
            case CompareIntInequality():
                return ([], [edge])
            case Not():
                # shouldnt exist anymore. why are we here
                raise Exception("how did we get here?")
            case _:
                return ([], [])

    new_edges = []
    for edge in edges:
        split_edge = split_ors_ands(edge)
        nodes.extend(split_edge[0])
        new_edges.extend(split_edge[1])
    edges = new_edges

    # splitting int inequalitys
    for edge in edges:
        pass

    # actual method
    dummy_start = Node("dummy start")
    dummy_goal = Node("dummy goal")
    nodes = [dummy_start, dummy_goal] + nodes
    edges = [
        Edge(dummy_start, start, 0, Atom(True), []),
        Edge(goal, dummy_goal, 0, Atom(True), []),
        Edge(goal, goal, 0, Atom(True), [])
    ] + edges

    # differentiating between variables that are set and ones that are not
    for i in range(len(edges)):
        for operation in edges[i].operations:
            if type(operation) is SetInt:
                setters[operation.var].append(i)

    i_max = len(edges)

    res = pywraplp.Solver.CreateSolver('CP-SAT')

    # declare variables and constants
    ## decision variables
    x_n_i = [
        [
            res.BoolVar(name = "x(" + str(n) + ", " + str(i) + ")")
            for i in range(i_max)
        ]
        for n in range(n_max)
    ]

    ## variables
    ilp_variables = {
        v.name: [
            (res.BoolVar(v.name + "(" + str(n) + ")") if v.is_bool else res.IntVar(lower_bounds[v.name], upper_bounds[v.name], v.name + "(" + str(n) + ")")) for n in range(n_max)
        ] for v in vars
    }
    ## timecosts
    time = [x.time for x in edges]

    # declare objective
    res.Minimize(
        res.Sum(
            [x_n_i[n][i]*time[i] for n in range(n_max) for i in range(i_max)]
        )
    )

    # declare constraints
    ## general step conditions
    ### exactly one edge per step
    for n in range(n_max):
        res.Add(
            res.Sum(
                [x_n_i[n][i] for i in range(i_max)]
            ) == 1
        )
    ### starting edge
    res.Add(x_n_i[0][0] == 1)
    ### last edge
    res.Add(x_n_i[n_max-1][1] == 1)

    ## specific edge traversal conditions
    for i in range(len(edges)):
        edge = edges[i]
        condition = edge.condition
        match condition:
            case Atom():
                if (condition.value):
                    pass
                else:
                    # why though
                    for n in range(n_max):
                        res.Add(x_n_i[n][i] == 0)
            case CheckBool():
                if (condition.val):
                    for n in range(1, n_max):
                        res.Add(x_n_i[n][i] <= ilp_variables[condition.var][n-1])
                else:
                    for n in range(1, n_max):
                        res.Add(x_n_i[n][i] <= 1 - ilp_variables[condition.var][n-1])
            case CompareBool():
                if (condition.equals):
                    for n in range(1, n_max):
                        res.Add(x_n_i[n][i] <= ilp_variables[condition.var1][n-1] + 1 - ilp_variables[condition.var2][n-1])
                        res.Add(x_n_i[n][i] <= ilp_variables[condition.var2][n-1] + 1 - ilp_variables[condition.var1][n-1])
                else:
                    for n in range(1, n_max):
                        res.Add(x_n_i[n][i] <= ilp_variables[condition.var1][n-1] + ilp_variables[condition.var2][n-1])
                        res.Add(x_n_i[n][i] <= 2 - ilp_variables[condition.var2][n-1] - ilp_variables[condition.var1][n-1])
            case CheckInt():
                if (condition.less):
                    for n in range(1, n_max):
                        if (condition.equals_ok):
                            res.Add(condition.val * x_n_i[n][i] <= 2 * condition.val - ilp_variables[condition.var][n-1])
                        else:
                            res.Add(condition.val * x_n_i[n][i] + 1 <= 2 * condition.val - ilp_variables[condition.var][n-1])
                else:
                    for n in range(1, n_max):
                        if (condition.equals_ok):
                            res.Add(condition.val * x_n_i[n][i] <= ilp_variables[condition.var][n-1])
                        else:
                            res.Add(condition.val * x_n_i[n][i] + 1 <= ilp_variables[condition.var][n-1])
            case CompareIntEquality():
                if (condition.equals):
                    for n in range(1, n_max):
                        res.Add(ilp_variables[condition.var1][n-1] <= ilp_variables[condition.var2][n-1] + (1 - x_n_i[n][i]) * (upper_bounds[condition.var1] - lower_bounds[condition.var2]))
                        res.Add(ilp_variables[condition.var2][n-1] <= ilp_variables[condition.var1][n-1] + (1 - x_n_i[n][i]) * (upper_bounds[condition.var2] - lower_bounds[condition.var1]))
                else:
                    z_n_i = [
                        [
                            res.BoolVar(name = "z_" + str(i) + "_(" + str(n) + ", " + str(i2) + ")")
                            for i2 in range(i_max)
                        ]
                        for n in range(n_max)
                    ]
                    for n in range(1, n_max):
                        res.Add(ilp_variables[condition.var1][n-1] - ilp_variables[condition.var2][n-1] - (1 - x_n_i[n][i]) <= (upper_bounds[condition.var1] - lower_bounds[condition.var2]) * z_n_i[n][i] - 1)
                        res.Add(ilp_variables[condition.var2][n-1] - ilp_variables[condition.var1][n-1] - (1 - x_n_i[n][i]) <= (upper_bounds[condition.var2] - lower_bounds[condition.var1]) * (1 - z_n_i[n][i]) - 1)
            case CompareIntInequality():
                if (condition.less):
                    for n in range(1, n_max):
                        if condition.equals_ok:
                            res.Add(ilp_variables[condition.var1][n-1] <= ilp_variables[condition.var2][n-1] + (1 - x_n_i[n][i]) * (upper_bounds[condition.var1] - lower_bounds[condition.var2]))
                        else:
                            res.Add(ilp_variables[condition.var1][n-1] + 1 <= ilp_variables[condition.var2][n-1] + (1 - x_n_i[n][i]) * (upper_bounds[condition.var1] - lower_bounds[condition.var2]))
                else:
                    for n in range(1, n_max):
                        if condition.equals_ok:
                            res.Add(ilp_variables[condition.var2][n-1] <= ilp_variables[condition.var1][n-1] + (1 - x_n_i[n][i]) * (upper_bounds[condition.var2] - lower_bounds[condition.var1]))
                        else:
                            res.Add(ilp_variables[condition.var2][n-1] + 1 <= ilp_variables[condition.var1][n-1] + (1 - x_n_i[n][i]) * (upper_bounds[condition.var2] - lower_bounds[condition.var1]))
            case _:
                print("didnt work")

    ## var manipulation
    ### Initial values
    for var in vars:
        res.Add(ilp_variables[var.name][0] == initials[var.name])

    ### delta changes
    for var in vars:
        for n in range(1, n_max):
            parts = []
            if (var.is_bool):
                for i in range(len(edges)):
                    for operation in edges[i].operations:
                        if (type(operation) == SetBool):
                            if (operation.var == var.name):
                                parts.append(x_n_i[n][i] * (1 if operation.val else -1))       
            else:
                for i in range(len(edges)):
                    for operation in edges[i].operations:
                        if (type(operation) == ChangeInt):
                            if (operation.var == var.name):
                                # Does this work?
                                parts.append(x_n_i[n][i] * operation.val)
            if (len(setters[var.name]) == 0):
                res.Add(ilp_variables[var.name][n] == ilp_variables[var.name][n-1] + res.Sum(parts))
            else:
                res.Add(ilp_variables[var.name][n] >= ilp_variables[var.name][n-1] + res.Sum(parts) - sum([x_n_i[n][i_star] for i_star in setters[var.name]]) * (upper_bounds[var.name] - lower_bounds[var.name]))
                res.Add(ilp_variables[var.name][n] <= ilp_variables[var.name][n-1] + res.Sum(parts) + sum([x_n_i[n][i_star] for i_star in setters[var.name]]) * (upper_bounds[var.name] - lower_bounds[var.name]))

    ### set changes
    for n in range(1, n_max):
        for i in range(len(edges)):
            for o in edges[i].operations:
                if (type(o) is SetInt):
                    res.Add(ilp_variables[o.var][n] >= o.val - (o.val - lower_bounds[o.var]) * (1 - x_n_i[n][i]))
                    res.Add(ilp_variables[o.var][n] <= o.val - (o.val - upper_bounds[o.var]) * (1 - x_n_i[n][i]))

    ### node flow conditions
    incoming = {nodes[e]: [] for e in range(len(nodes))} 
    outgoing = {nodes[e]: [] for e in range(len(nodes))}

    for edge in range(len(edges)):
        outgoing[edges[edge].from_node].append(edge)
        incoming[edges[edge].to_node].append(edge)
    for n in range(1, n_max):
        for node in nodes:
            res.Add(
                res.Sum([x_n_i[n-1][i] for i in incoming[node]]) == res.Sum([x_n_i[n][i] for i in outgoing[node]])
            )

    return res, Graph(nodes, edges, vars), x_n_i
