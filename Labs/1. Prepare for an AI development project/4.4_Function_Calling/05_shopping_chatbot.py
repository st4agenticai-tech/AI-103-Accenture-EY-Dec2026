"""Demo 05 | Multi-turn chatbot with local history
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

PRODUCTS = {'laptop': {'price': 60000, 'stock': 4},
            'monitor': {'price': 12000, 'stock': 10},
            'keyboard': {'price': 1500, 'stock': 25}}


def get_product(product):
    if not isinstance(product, str) or product.lower() not in PRODUCTS:
        raise ValueError('Unknown product; available: laptop, monitor, keyboard')
    return {'product': product.lower(), 'currency': 'INR', **PRODUCTS[product.lower()]}


def calculate_cart(product, quantity):
    data = get_product(product)
    if type(quantity) is not int or not 1 <= quantity <= data['stock']:
        raise ValueError('Quantity must be a positive integer within available stock')
    return {'product': data['product'], 'quantity': quantity, 'currency': 'INR',
            'total': data['price'] * quantity, 'note': 'Quote only; no purchase made'}


TOOLS = [function_tool('get_product', 'Get product price and stock from the demo inventory.', {'product': {'type': 'string'}}),
         function_tool('calculate_cart', 'Calculate a quote for a product and quantity. Does not place an order.', {'product': {'type': 'string'}, 'quantity': {'type': 'integer'}})]
HANDLERS = {'get_product': get_product, 'calculate_cart': calculate_cart}


def main():
    client, model = connect()
    instructions = {'role': 'developer', 'content': 'You are a shopping assistant. Use tools for stock, price and quotes. Ask for clarification when needed. No purchases can be made.'}
    messages = [instructions]
    print('Try: What is the price of a monitor? Then: How much for 3? Type quit or reset.')
    while True:
        question = input('You: ').strip()
        if question.lower() == 'quit':
            break
        if question.lower() == 'reset':
            messages = [instructions]
            continue
        if not question:
            continue
        # Keep a snapshot so an API failure cannot leave incomplete tool history.
        before = list(messages)
        messages.append({'role': 'user', 'content': question})
        try:
            print('Assistant:', run_turn(client, model, messages, TOOLS, HANDLERS))
        except Exception as exc:
            messages = before
            print('Request failed:', exc)


if __name__ == '__main__':
    main()
