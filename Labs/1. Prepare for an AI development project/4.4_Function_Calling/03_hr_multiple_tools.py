"""Demo 03 | Multiple tools and automatic selection
Run from this folder after configuring .env. All business data is fictional.
"""
import os
import json
from pathlib import Path


def connect():
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(Path(__file__).with_name('.env'))
    endpoint = os.environ['AZURE_OPENAI_ENDPOINT'].rstrip('/')
    if not endpoint.endswith('/openai/v1'):
        endpoint += '/openai/v1'
    mode = os.getenv('AUTH_MODE', 'entra').lower()
    if mode == 'entra':
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        credential = get_bearer_token_provider(
            DefaultAzureCredential(), 'https://ai.azure.com/.default')
    elif mode == 'key':
        credential = os.environ['AZURE_OPENAI_API_KEY']
    else:
        raise ValueError('AUTH_MODE must be entra or key')
    return OpenAI(base_url=endpoint+'/', api_key=credential), os.environ['MODEL_DEPLOYMENT']


def function_tool(name, description, properties):
    # Responses API uses a flat function definition, not a nested function object.
    return {'type': 'function', 'name': name, 'description': description,
            'parameters': {'type': 'object', 'properties': properties,
                           'required': list(properties), 'additionalProperties': False},
            'strict': True}


def request(client, model, messages, tools, choice='auto'):
    options = {}
    # For supported reasoning models, keep encrypted reasoning items for replay.
    if os.getenv('REASONING_REPLAY', 'false').lower() == 'true':
        options['include'] = ['reasoning.encrypted_content']
    return client.responses.create(model=model, input=messages, tools=tools,
                                   tool_choice=choice, store=False, **options)


def append_output(messages, response):
    # Keep the original tool calls (and other output items) in conversation order.
    messages.extend(item.model_dump(exclude_none=True) for item in response.output)


def execute(call, handlers):
    # Never evaluate model-generated code. Only dispatch registered functions.
    try:
        if call.name not in handlers:
            raise ValueError('Unknown function')
        args = json.loads(call.arguments)
        if not isinstance(args, dict):
            raise ValueError('Expected a JSON object')
        print(f'[Function requested] {call.name}({args})')
        result = handlers[call.name](**args)
    except (ValueError, TypeError, KeyError) as exc:
        result = {'error': str(exc)}
    print('[Function result]', result)
    return {'type': 'function_call_output', 'call_id': call.call_id,
            'output': json.dumps(result, ensure_ascii=False)}

def run_turn(client, model, messages, tools, handlers, force_first=False):
    # A finite loop supports several tool calls and prevents unbounded execution.
    for round_no in range(6):
        choice = 'required' if force_first and round_no == 0 else 'auto'
        response = request(client, model, messages, tools, choice)
        append_output(messages, response)
        calls = [item for item in response.output if item.type == 'function_call']
        if not calls:
            if response.status != 'completed':
                raise RuntimeError(f'Response status: {response.status}')
            return response.output_text
        for call in calls:
            messages.append(execute(call, handlers))
    raise RuntimeError('Maximum tool rounds reached; review the workflow.')

# Fictional HR records; no real employee data.
EMPLOYEES = {'E101': {'leave': 12, 'department': 'IT'},
             'E102': {'leave': 8, 'department': 'Finance'}}


def get_leave_balance(employee_id):
    if not isinstance(employee_id, str) or employee_id not in EMPLOYEES:
        raise ValueError('Employee not found')
    return {'employee_id': employee_id, 'remaining_days': EMPLOYEES[employee_id]['leave']}


def get_department(employee_id):
    if not isinstance(employee_id, str) or employee_id not in EMPLOYEES:
        raise ValueError('Employee not found')
    return {'employee_id': employee_id, 'department': EMPLOYEES[employee_id]['department']}


def get_holiday_policy():
    return {'annual_public_holidays': 12, 'note': 'Fictional classroom policy'}


TOOLS = [function_tool('get_leave_balance', 'Look up remaining annual leave for an employee.', {'employee_id': {'type': 'string'}}),
         function_tool('get_department', 'Look up an employee department.', {'employee_id': {'type': 'string'}}),
         function_tool('get_holiday_policy', 'Retrieve the company public holiday policy.', {})]
HANDLERS = {'get_leave_balance': get_leave_balance, 'get_department': get_department, 'get_holiday_policy': get_holiday_policy}


def main():
    client, model = connect()
    questions = ['How many leave days does E101 have left?',
                 'Which department does E102 work in and how much leave is left?',
                 'How many public holidays does the company provide?',
                 'What is the meaning of teamwork?']
    for question in questions:
        print('\nQuestion:', question)
        messages = [{'role': 'developer', 'content': 'Use tools for company facts; answer general definitions directly. Never invent records.'},
                    {'role': 'user', 'content': question}]
        print('Answer:', run_turn(client, model, messages, TOOLS, HANDLERS))


if __name__ == '__main__':
    main()
