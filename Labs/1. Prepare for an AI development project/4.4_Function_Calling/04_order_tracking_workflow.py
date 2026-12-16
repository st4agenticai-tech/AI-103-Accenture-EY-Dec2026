"""Demo 04 | Dependent function calls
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

ORDERS = {'ORD101': {'status': 'Shipped', 'tracking_id': 'TRK550'},
          'ORD102': {'status': 'Processing', 'tracking_id': None}}
SHIPMENTS = {'TRK550': {'location': 'Delhi distribution centre', 'eta': '2 business days'}}


def get_order_status(order_id):
    if not isinstance(order_id, str) or order_id not in ORDERS:
        raise ValueError('Order not found')
    return {'order_id': order_id, **ORDERS[order_id]}


def track_shipment(tracking_id):
    if not isinstance(tracking_id, str) or tracking_id not in SHIPMENTS:
        raise ValueError('Tracking ID not found')
    return {'tracking_id': tracking_id, **SHIPMENTS[tracking_id]}


TOOLS = [function_tool('get_order_status', 'Find order status and tracking ID using the order ID.', {'order_id': {'type': 'string'}}),
         function_tool('track_shipment', 'Find shipment location and ETA using the actual tracking ID returned by get_order_status.', {'tracking_id': {'type': 'string'}})]
HANDLERS = {'get_order_status': get_order_status, 'track_shipment': track_shipment}


def main():
    client, model = connect()
    messages = [{'role': 'developer', 'content': 'Look up the order first. Only track a shipment when the order result provides a tracking ID. Never guess IDs. All data is simulated.'},
                {'role': 'user', 'content': 'Where is order ORD101 now, and when will it arrive?'}]
    print('Answer:', run_turn(client, model, messages, TOOLS, HANDLERS, force_first=True))


if __name__ == '__main__':
    main()
