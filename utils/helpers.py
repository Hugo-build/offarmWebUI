import streamlit as st
import json
import os
import numpy as np


def create_varSys():
    varSys = {
        "vars":[],
        "varNames":[],
        "varUnits":[],
        "varDescripion":[],
        "exprs":[]
    }
    return varSys

def read_varSys(filePath:str):
    if not os.path.exists(filePath+"/varSys.json"):
        varSys = create_varSys()
        with open(filePath+"/varSys.json", "w") as f:
            json.dump(varSys, f, indent=4)
    else:
        with open(filePath+"/varSys.json", "r") as f:
            varSys = json.load(f)
    return varSys

def create_irgWave():
    irgWave = {
        "specType": "",
        "Hs": "",
        "Tp": "",
        "gamma":[],
        "propDir": "",
        "dfreq": 0.001,
        "domega": 0.0062831853071795866,
        "omegaVec": [],
        "freqVec": [],
        "dirVec": [],
        "k": [],
        "kX": [],
        "kY": [],
        "Szz": [],
        "SzzDir": [],
        "ZaCal": [],
        "omegaCal": [],
        "kXCal": [],
        "kYCal": [],
        "phaseCal": []
    }
    return irgWave

def create_current():
    current = {
        "vel": [],
        "zlevel": [],
        "wakeRatio": 1,
        "propDir": ""
    }
    return current

def create_simu():
    """Create a default simulation configuration template"""
    simulation = {
        "solver": "RK4",
        "simTime": 100.0,
        "timeStep": 0.01,
        "numIterations": 1000,
        "outputFreq": 10,
        "savePath": "./results",
        "tolerances": {
            "absolute": 1e-6,
            "relative": 1e-3
        },
        "advanced": {
            "enableDebug": False,
            "maxRetries": 5
        }
    }
    return simulation

def inputWithVar(name:str, unit:str, description:str, defaultVal:float, index:int=0, col1:None=None, col2:None=None):
    """
    Create a parameter input with options for Constant, Variable, or Expression
    
    Args:
        name: Parameter name (e.g., "Significant wave height")
        unit: Unit of measurement (e.g., "m")
        description: Parameter description
        defaultVal: Default value for constant input
        index: Index to create unique keys for multiple instances (default=0)
    
    Returns:
        value: The parameter value (number, var string, or expression)
        varSys: Updated varSys if a new variable was created
    """
    col1, col2 = st.columns([0.3,0.3])
    with col1:
        paramType = st.selectbox(
            f"Input Type for {name}",
            ["Constant", "Variable", "Expression"],
            key = f"paramType_{name}_{index}"
        )
    if paramType == "Constant":
        with col2:
            value = st.number_input(
                f"{description} ({unit})",
                value = defaultVal,
                key = f"value_{name}_{index}",
                help = "Enter a constant value for this parameter"   
            )
    elif paramType == "Variable":
        # Initialize session state for varSys if it doesn't exist
        
        
        varSys = st.session_state.varSys
        value = f"var{len(varSys['vars'])+1}"
        
        varSys["vars"].append(value)
        varSys["varNames"].append(name)
        varSys["varUnits"].append(unit)
        varSys["varDescription"].append(description)
        st.session_state.varSys = varSys
        # with open("varSys.json", "w") as f:
        #     json.dump(varSys, f, indent=4)
    elif paramType == "Expression":
        # TODO: Add expression input !!!
        value = "expr is not implemented yet"
        pass

    return value

def findVar(structure: dict) -> list:
    """
    Find all variables in a structure and return their locations and values.

    Args:
        structure (dict): The structure to search through.

    Returns:
        varFields (list): The list of fields containing variables.
        vars            : The list of variables in the structure.
    """
    varFields = []
    vars = []
    def _checkValue(value, fieldName):
        if isinstance(value, dict):
            # Recursively search through the structure
            for key, val in value.items():
                newFieldName = f"{fieldName}.{key}" if fieldName else key
                _checkValue(val, newFieldName)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                newFieldName = f"{fieldName}[{i}]" if fieldName else f"[{i}]"
                _checkValue(item, newFieldName)
        elif isinstance(value, str):
            if str(value).startswith("var"):
                varFields.append(fieldName)
                vars.append(value)
    _checkValue(structure, "")
    return varFields, vars

def findVarCite(structure: dict, varList:list) -> tuple[list, list]:
    """
    Find variable citations in a structure and return their locations.

    Args: 
        structure (dict): The structure to search through.
        varList (list)   : The list of variables to find.

    Returns:
        varFields (list): The list of fields containing variables.
        varIdx:             The list of indices of the variables in the "varList".
    """
    varFields = []
    varIdx    = []

    def _checkValue(value, var, fieldName):
        """
        Local function to check if the value is the end attr or a dict or a list of dict
        If it is a dict, the function will be called recursively.
        """
        if isinstance(value, dict):
            # Recursively search through the structure
            # newFieldName is the name of the field in the structure
            for key, value in value.items():
                newFieldName = f"{fieldName}.{key}" if fieldName else key
                _checkValue(value, var, newFieldName)
        elif isinstance(value, list):
            for item in value:
                _checkValue(item, var, fieldName)
        elif isinstance(value, str):
            if str(value) == str(var):
                varFields.append(fieldName)
                varIdx.append(iVar)


    for iVar, var in enumerate(varList):
        _checkValue(structure, var, "")
        
    return varFields, varIdx

def structVar2Value(structure: dict, varSys: dict, caseList: list) -> dict:
    """
    Convert the "var$" in a structure to a value, based on the "varSys" and "caseList".

    Args:
        structure (dict): The structure to convert.
        varSys (dict): The variable system.
        caseList (list): The list of cases.

    Returns:
        dict: The converted structure.
    """
    if not isinstance(structure, dict):
        raise TypeError("The structure must be a dictionary.")
    
    if not isinstance(varSys, dict):
        raise TypeError("The varSys must be a dictionary.")
    
    if not isinstance(caseList, list):
        raise TypeError("The caseList must be a list.")
    

    def _updNested(struct, partsLeft, value, replaceTerm="", goal="vars" ):
                    """
                    Local function to navigate and update a nested structure
                    """
                    currentPart = partsLeft[0]
                    remainParts = partsLeft[1:]
                    if not remainParts:
                        # We are at the last part, update the value
                        if currentPart in struct:
                            # Avoid the case that the current part does not exist in the list

                            # print(f"The current part is {currentPart}")
                            # print(f"The replaceTerm is {replaceTerm}")
                            # print(f"The value to update is {value}")
                            # print(f"The goal is {goal}")
                            # print(struct[currentPart])
                            # print(replaceTerm)
                            # print(struct[currentPart] == replaceTerm)
                            if struct[currentPart] == replaceTerm:
                                print("value updated")
                                struct[currentPart] = value
                            elif isinstance(struct[currentPart], list):
                                for iItem, item in enumerate(struct[currentPart]):
                                    if item == replaceTerm:
                                        print("value updated")
                                        struct[currentPart][iItem] = value
                            return
                        else:
                            return 
                    
                    # Handle intermediate parts
                    if currentPart in struct:
                        if isinstance(struct[currentPart], list):
                            # Handle list indexing if present
                            for item in struct[currentPart]:
                                if isinstance(item, dict):
                                    _updNested(item, remainParts, value, replaceTerm, goal)
                        elif isinstance(struct[currentPart],dict):
                            # For dictionary, recursively update the nested structure
                            _updNested(struct[currentPart], remainParts, value, replaceTerm, goal)

    updStruct = structure.copy()
    if "vars" in varSys:
        varFields, varCiteIdx = findVarCite(structure, varSys["vars"])
        print("------------------------------------------------")
        print("Fields containing variables:")
        print(varFields)
        print("The Index in variable menu:")
        print(varCiteIdx)
        print("\n")

        # Replace the variables with values
        for i, field in enumerate(varFields):
            # Get the value to replace with
            replaceValue = caseList[varCiteIdx[i]]
            replaceTerm  = varSys["vars"][varCiteIdx[i]]
            print(f"The replaceTerm is {replaceTerm}")
            # Split the field into parts
            parts = field.split(".")
            
            # Start the recursive update from the root structure
            _updNested(updStruct, parts, replaceValue, replaceTerm, "vars")

    if "exprs" in varSys:
        exprFields, exprCiteIdx = findVarCite(structure, varSys["exprs"])
        print("------------------------------------------------")
        print("Fields containing expressions:")
        print(exprFields)
        print("The Index in expression menu:")
        print(exprCiteIdx)
        print("\n------------------------------------------------")

        # Replace the expressions with values
        for i, field in enumerate(exprFields):
            currentExpr = varSys["exprs"][exprCiteIdx[i]]
            replaceTerm = currentExpr

            # Replace the variables in the expression with their values
            for j, var in enumerate(varSys["vars"]):
                if var in currentExpr:
                    print(f"The expression contains variable NO.{j+1}: {var}")
                    # Replace the variable with its value from caseList
                    
                    currentExpr = currentExpr.replace(var, str(caseList[j]))
            try:         
                currentExpr = eval(currentExpr)
            except Exception as e:
                print(f"Error evaluating expression: {e}")
                raise e 
            parts = field.split(".")
            _updNested(updStruct, parts, currentExpr, replaceTerm, goal="exprs")
            


            
    return updStruct

def one2zero(intData):
    """
    Convert integers indexed from "1" to "0" in a list or 2D list/array
    """
    if isinstance(intData, list):
        if not intData:  # Empty list
            return intData
        if isinstance(intData[0], list):  # 2D list
            return [[i-1 for i in row] for row in intData]
        return [i-1 for i in intData]  # 1D list
    elif isinstance(intData, np.ndarray):
        if intData.ndim == 1:  # 1D array
            return np.array([i-1 for i in intData])
        elif intData.ndim == 2:  # 2D array
            return np.array([[i-1 for i in row] for row in intData])
        else:
            raise ValueError("Array with more than 2 dimensions not supported")
    else:
        return intData  # Return unchanged if not list or array
    
def zero2one(intData):
    """
    Convert integers indexed from "0" to "1" in a list or 2D list/array
    """
    if isinstance(intData, list):
        if not intData:  # Empty list
            return intData
        if isinstance(intData[0], list):  # 2D list
            return [[i+1 for i in row] for row in intData]
        return [i+1 for i in intData]  # 1D list
    elif isinstance(intData, np.ndarray):
        if intData.ndim == 1:  # 1D array
            return np.array([i+1 for i in intData])
        elif intData.ndim == 2:  # 2D array
            return np.array([[i+1 for i in row] for row in intData])
        else:
            raise ValueError("Array with more than 2 dimensions not supported")
    else:
        return intData  # Return unchanged if not list or array
    
