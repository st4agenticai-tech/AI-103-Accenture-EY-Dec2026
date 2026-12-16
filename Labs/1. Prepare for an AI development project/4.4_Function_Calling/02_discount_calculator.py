"""Demo 02 | Function arguments and JSON schema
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

import math


def calculate_discount(price, discount_percent):
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in (price, discount_percent)):
        raise ValueError('Both arguments must be finite numbers')
    if not 0 <= price <= 100000000 or not 0 <= discount_percent <= 100:
        raise ValueError('Invalid price or discount percentage')
    saving = round(price * discount_percent / 100, 2)
    return {'currency': 'INR', 'original_price': price, 'saving': saving,
            'final_price': round(price - saving, 2)}


TOOLS = [function_tool('calculate_discount', 'Calculate discount on a price in INR.', {
    'price': {'type': 'number', 'description': 'Original price in INR'},
    'discount_percent': {'type': 'number', 'description': 'Discount from 0 to 100'}})]


def main():
    client, model = connect()
    messages = [{'role': 'user', 'content': 'A laptop costs INR 60000 with a 15% discount. What do I pay?'}]
    response = request(client, model, messages, TOOLS, 'required')
    append_output(messages, response)
    calls = [item for item in response.output if item.type == 'function_call']
    if not calls:
        raise RuntimeError('No function call returned')
    for call in calls:
        print('Raw JSON arguments:', call.arguments)
        messages.append(execute(call, {'calculate_discount': calculate_discount}))
    final = request(client, model, messages, TOOLS, 'none')
    print('Final answer:', final.output_text)


if __name__ == '__main__':
    main()
