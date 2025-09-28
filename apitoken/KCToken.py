import configparser
import requests
import base64
import os
from pathlib import Path
from userconfig.UserAPIConfig import UserAPIConfig

class KCToken:

    def __init__(self):

        self.token_config = configparser.ConfigParser()
        print(Path(__file__).parent.absolute())
        config_file_path = Path(__file__).parent.absolute()

        # Below is old way of implementing the file paths and dirs
        # os.path.join(os.path.dirname(__file__), 'files', 'token_config.ini')

        # self.config.read(['files/config.ini', 'files/token_config.ini'])
        if os.path.exists(config_file_path / 'api_token_config'):
            print('Yes I do exists')


        self.token_config.read(config_file_path/'api_token_config')
        print(self.token_config.sections())

    def get_token(self):
        print('Hello token')

        user_api_config_obj = UserAPIConfig()
        user_api_config =  user_api_config_obj.get_config_data()
        print('***********************************')
        print(user_api_config.sections())

        kc_server_url = self.token_config.get('KCServer', 'server_url')

        client_id = user_api_config.get('TOKEN_CONFIG', 'client_id')
        client_secret = user_api_config.get('TOKEN_CONFIG', 'client_secret')
        scopes = user_api_config.get('TOKEN_CONFIG', 'scopes')

        # the output of this will be in byte type
        encode_creds = base64.b64encode((client_id + ':' + client_secret).encode('utf-8'))

        # This will decode the encoded creds into string type
        print(encode_creds.decode('utf-8'))

        params = {"scope": scopes,
                  "grant_type": "client_credentials"}

        headers = {"Content-Type": "application/x-www-form-urlencoded",
                   "Authorization": "Basic " + encode_creds.decode('utf-8')}

        iam_respones = requests.post(kc_server_url, headers=headers, data=params)

        kc_token = iam_respones.json()['access_token']
        print(kc_token)

        return kc_token


    def get_token_ui(self, client_id, client_secret, scopes ):
        print('Hello token')

        user_api_config_obj = UserAPIConfig()
        user_api_config =  user_api_config_obj.get_config_data()
        print('***********************************')
        print(user_api_config.sections())

        kc_server_url = self.token_config.get('KCServer', 'server_url')

        client_id = client_id
        client_secret = client_secret
        scopes = scopes

        # the output of this will be in byte type
        encode_creds = base64.b64encode((client_id + ':' + client_secret).encode('utf-8'))

        # This will decode the encoded creds into string type
        print(encode_creds.decode('utf-8'))

        params = {"scope": scopes,
                  "grant_type": "client_credentials"}

        headers = {"Content-Type": "application/x-www-form-urlencoded",
                   "Authorization": "Basic " + encode_creds.decode('utf-8')}

        iam_respones = requests.post(kc_server_url, headers=headers, data=params)

        kc_token = iam_respones.json()['access_token']
        print(kc_token)

        return kc_token

