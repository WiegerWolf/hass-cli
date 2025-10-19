#!/usr/bin/env python3

import os
import sys
import json
from urllib import request, error

def load_dotenv():
    """
    Load environment variables from .env file.
    """
    if not os.path.exists('.env'):
        return
    with open('.env') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ.setdefault(key.strip(), value.strip())

def main():
    """
    Main function to run the CLI.
    """
    load_dotenv()

    hass_api_url = os.getenv('HASS_API_URL')
    hass_api_token = os.getenv('HASS_API_TOKEN')

    if not hass_api_url or not hass_api_token:
        print('Please set HASS_API_URL and HASS_API_TOKEN environment variables or create a .env file.', file=sys.stderr)
        sys.exit(1)

    headers = {
        'Authorization': f'Bearer {hass_api_token}',
        'Content-Type': 'application/json'
    }

    args = sys.argv[1:]
    if not args:
        print('Usage: cli.py <toggle|get|list> <entity_id|domain>', file=sys.stderr)
        sys.exit(1)

    command = args[0]
    arg = args[1] if len(args) > 1 else None

    if command == 'toggle':
        if not arg:
            print('Usage: cli.py toggle <entity_id>', file=sys.stderr)
            sys.exit(1)
        toggle_entity(hass_api_url, headers, arg)
    elif command == 'get':
        if not arg:
            print('Usage: cli.py get <entity_id>', file=sys.stderr)
            sys.exit(1)
        get_entity_state(hass_api_url, headers, arg)
    elif command == 'list':
        list_entities(hass_api_url, headers, arg)
    else:
        print('Invalid command. Use "toggle", "get", or "list".', file=sys.stderr)
        sys.exit(1)

def toggle_entity(api_url, headers, entity_id):
    """
    Toggles an entity.
    """
    try:
        domain = entity_id.split('.')[0]
        url = f'{api_url}/api/services/{domain}/toggle'
        data = json.dumps({'entity_id': entity_id}).encode('utf-8')
        req = request.Request(url, data=data, headers=headers, method='POST')
        with request.urlopen(req) as response:
            print(f'Successfully toggled {entity_id}.')
            print(json.dumps(json.loads(response.read()), indent=4))
    except error.HTTPError as e:
        print(f'Error toggling {entity_id}: {e.read().decode()}', file=sys.stderr)
    except Exception as e:
        print(f'Error toggling {entity_id}: {e}', file=sys.stderr)


def get_entity_state(api_url, headers, entity_id):
    """
    Gets the state of an entity.
    """
    try:
        url = f'{api_url}/api/states/{entity_id}'
        req = request.Request(url, headers=headers)
        with request.urlopen(req) as response:
            print(json.dumps(json.loads(response.read()), indent=4))
    except error.HTTPError as e:
        print(f'Error getting state for {entity_id}: {e.read().decode()}', file=sys.stderr)
    except Exception as e:
        print(f'Error getting state for {entity_id}: {e}', file=sys.stderr)


def list_entities(api_url, headers, domain=None):
    """
    Lists entities, optionally filtered by domain.
    """
    try:
        url = f'{api_url}/api/states'
        req = request.Request(url, headers=headers)
        with request.urlopen(req) as response:
            entities = json.loads(response.read())
            if domain:
                entities = [e for e in entities if e['entity_id'].startswith(f'{domain}.')]
            for entity in entities:
                print(entity['entity_id'])
    except error.HTTPError as e:
        print(f'Error listing entities: {e.read().decode()}', file=sys.stderr)
    except Exception as e:
        print(f'Error listing entities: {e}', file=sys.stderr)

if __name__ == '__main__':
    main()
