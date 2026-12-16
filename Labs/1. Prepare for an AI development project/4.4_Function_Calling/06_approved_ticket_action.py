"""Demo 06 | Safe write action, human approval and validation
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

import uuid
from datetime import datetime, timezone

TICKET_FILE = Path(__file__).with_name('demo_tickets.jsonl')


def create_ticket(title, priority):
    # Validate even if the model follows a strict schema.
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 120:
        raise ValueError('Title must be 1 to 120 characters')
    if not isinstance(priority, str) or priority not in ('low', 'medium', 'high'):
        raise ValueError('Priority must be low, medium or high')
    title = ' '.join(title.split())
    print('\nProposed LOCAL demo ticket:', repr(title), '| Priority:', priority)
    # Approval is enforced by application code, not by the model's instructions.
    if input('Type YES to create this ticket: ').strip() != 'YES':
        return {'status': 'cancelled', 'reason': 'Human approval not granted'}
    ticket = {'ticket_id': 'DEMO-' + uuid.uuid4().hex[:8], 'title': title,
              'priority': priority, 'created_at': datetime.now(timezone.utc).isoformat()}
    with TICKET_FILE.open('a', encoding='utf-8') as f:
        f.write(json.dumps(ticket) + '\n')
    return {'status': 'created', **ticket, 'system': 'local classroom simulation'}


TOOLS = [function_tool('create_ticket', 'Create a local demonstration IT ticket after human approval.', {
    'title': {'type': 'string', 'description': 'Short description of the issue'},
    'priority': {'type': 'string', 'enum': ['low', 'medium', 'high']}})]
HANDLERS = {'create_ticket': create_ticket}


def main():
    client, model = connect()
    messages = [{'role': 'developer', 'content': 'Request create_ticket once when the user asks to create a ticket. Explain the actual result. If cancelled, do not retry. Never claim success without a created result.'},
                {'role': 'user', 'content': 'Create a high priority IT ticket: Unable to connect to corporate VPN.'}]
    # Single action round: the application does not allow the model to repeat writes.
    response = request(client, model, messages, TOOLS, 'required')
    append_output(messages, response)
    calls = [item for item in response.output if item.type == 'function_call']
    if len(calls) != 1:
        raise RuntimeError('Expected exactly one action request; no action executed')
    messages.append(execute(calls[0], HANDLERS))
    final = request(client, model, messages, TOOLS, 'none')
    print('Answer:', final.output_text)
    print('Local ticket file:', TICKET_FILE)


if __name__ == '__main__':
    main()
