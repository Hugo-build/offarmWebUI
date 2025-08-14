import json

def findVarCite(structure: dict, varList:list) -> tuple[list, list]:
    """
    Find variable citations in a structure and return their locations.

    Args: 
        structure (dict): The structure to search through.
        varList (list)   : The list of variables to find.

    Returns:
        varFields (list): The list of fields containing variables.
        varIdx (list)   : The list of indices of the variables in the "varList".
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


