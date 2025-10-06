import base64
import json

from . import log


def key_encode(data):
    try:
        json_string = json.dumps(data)
        encoded_bytes = base64.b64encode(json_string.encode('utf-8'))
        encoded_string = encoded_bytes.decode('utf-8')
        return encoded_string
    except (TypeError, json.JSONDecodeError) as e:
        print(f'Error encoding: {e}')
        return None


def key_decode(encoded_string):
    try:
        decoded_bytes = base64.b64decode(encoded_string.encode('utf-8'))
        json_string = decoded_bytes.decode('utf-8')
        decoded_dict = json.loads(json_string)
        return decoded_dict
    except (base64.binascii.Error, json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f'Error decoding: {e}')
        return None