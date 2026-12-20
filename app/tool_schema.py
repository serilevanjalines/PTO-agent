TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_policy",
            "description": "Search company leave policies using hybrid retrieval.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's policy question."
                    }
                },
                "required": ["query","employee_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_balance",
            "description": "Check an employee's leave balance.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "The ID of the employee."
                    },
                    "leave_type": {
                        "type": "string",
                        "description": "The type of leave to check."
                    }
                },
                "required": ["employee_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_leave_requests",
            "description": "List an employee's leave requests.",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "The ID of the employee."
                    },
                    "status": {
                        "type": "string",
                        "description": "The status of the leave requests to list."
                    },
                    "leave_type": {
                        "type": "string",
                        "description": "The type of leave to list."
                    }
                },
                "required": ["employee_id"]
            }
        }
    },
    {
    "type": "function",
    "function": {
        "name": "submit_leave_request",
        "description": "Submit a new leave request for an employee.",
        "parameters": {
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string"
                },
                "leave_type": {
                    "type": "string"
                },
                "start_date": {
                    "type": "string"
                },
                "end_date": {
                    "type": "string"
                },
                "reason": {
                    "type": "string"
                }
            },
            "required": [
                "employee_id",
                "leave_type",
                "start_date",
                "end_date",
                "reason"
            ]
        }
    }
}
]






from google.genai import types


GEMINI_TOOLS = [
    types.Tool(
        function_declarations=[

            # 1. Search company leave policies
            types.FunctionDeclaration(
                name="search_policy",
                description="Search company leave policies using hybrid retrieval.",
                parameters_json_schema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The user's policy question."
                        }
                    },
                    "required": ["query"]
                }
            ),

            # 2. Check leave balance
            types.FunctionDeclaration(
                name="check_balance",
                description="Check an employee's leave balance.",
                parameters_json_schema={
                    "type": "object",
                    "properties": {
                        "leave_type": {
                            "type": "string",
                            "description": "The type of leave to check."
                        }
                    },
                    "required": []
                }
            ),

            # 3. List leave requests
            types.FunctionDeclaration(
                name="list_leave_requests",
                description="List an employee's leave requests.",
                parameters_json_schema={
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "description": "The status of leave requests to list."
                        },
                        "leave_type": {
                            "type": "string",
                            "description": "The type of leave to list."
                        }
                    },
                    "required": []
                }
            ),

            # 4. Submit a leave request
            types.FunctionDeclaration(
                name="submit_leave_request",
                description="Submit a new leave request for an employee.",
                parameters_json_schema={
                    "type": "object",
                    "properties": {
                        "leave_type": {
                            "type": "string"
                        },
                        "start_date": {
                            "type": "string"
                        },
                        "end_date": {
                            "type": "string"
                        },
                        "reason": {
                            "type": "string"
                        }
                    },
                    "required": [
                        "leave_type",
                        "start_date",
                        "end_date",
                        "reason"
                    ]
                }
            )
        ]
    )
]
