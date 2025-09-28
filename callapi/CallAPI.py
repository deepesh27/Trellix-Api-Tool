# This class is used to call the apis request by the end user
from pathlib import Path
from userconfig.UserAPIConfig import UserAPIConfig
from apitoken.KCToken import KCToken

import requests
import json
import pandas as pd
import traceback


class CallAPI:

    def __init__(self):
        print('Calling init method of CAllAPI')

        self.headers = {
            "Content-Type": "application/vnd.api+json"
        }


    # api_resource_name : used this name to save the output in json and csv format
    def call_get_api(self, endpoint_url, headers, api_resource_name, api_resource_count):

        try:
            print('CallAPI get')

            # Below data will be in String format
            response_data = requests.get(endpoint_url, headers=headers)

            status_code = response_data.status_code

            # TODO : below items are not required
            # api_result = [] # Empty list
            # json_data = {}  # Empty dict

            json_data = response_data.json()

            if 200 == status_code:
                # it does returns python dict object
                # api_result.append(json_data)
                print(f'Request call was successful. Status Code : {status_code}')
            elif 404 == status_code:
                return f'Resource not found {status_code}'
            else:
                 # TODO : log the error
                print(f'Error Occurred. Status Code : {status_code}')
                return json.dumps(json_data, indent=2)
            #
            # print('**************** START')
            # print(data_list)
            # print('**************** END')
            # extend the list here

            if api_resource_count == 1:

                #TODO : make the default out, if all is selected then execute the below logic
                next_link = json_data.get('links').get('next')
                # last_link = json_data.get('links').get('last')

                #using both approach we can read the api response in dict python object type
                #but in second approach if ['last'] is not available then it will throw an exception
                # whereas in case of first approach it will be a null value which we can compare

                # fetch_next = False
                #
                # if next_link is not None:
                #     fetch_next = next_link.lower() != last_link.lower()     #Converting it into lower case


                while True and next_link is not None:
                    print('next links -> ' + next_link)
                    response_data = requests.get(next_link, headers=headers)
                    json_data_next = response_data.json()
                    data_list = json_data_next.get("data", [])
                    json_data.get('data').extend(data_list)  # extend the data list

                    next_link = json_data_next.get('links').get('next')

                    if next_link is None:
                        break

                    # last_link = json_data_next['links']['last']  # using both approach we can read the api response in dict python object type

                    # fetch_next = next_link.lower() != last_link.lower()
                    data_list.clear()  # clear the data list for next iteration

                # print(api_result)
                json_data.pop('links', None)  # remove the links section from the json data


            pretty_json = json.dumps(json_data, indent=4)  # here we need json data only in dumps method
            # print(pretty_json)

            self.write_json_data(pretty_json, api_resource_name)
            self.export_to_csv(json_data, api_resource_name)

            return pretty_json
        except requests.RequestException as req_err:
            print(f'Request error : {req_err}')
            traceback.print_exc()
            return json.dumps({'error': str(req_err)}, indent=2)
        except ValueError as val_err:
            print(f'JSON decode error: {val_err}')
            traceback.print_exc()
            return json.dumps({'error': 'Invalid JSON response'}, indent=2)
        except Exception as ex:
            print(f'Unexpected error: {ex}')
            traceback.print_exc()
            return json.dumps({'error': str(ex)}, indent=2)

    def call_post_api(self):
        print('CallAPI post')
        return

    def call_patch_api(self):
        print('CallAPI patch')
        return

    def call_delete_api(self):
        print('CallAPI delete')
        return

    def write_json_data(self, json_data, api_resource):
        output_dir = Path(__file__).absolute().parent.parent / 'output'

        # create the output_json folder if it does not exist
        # check if output_json folder exists
        if not output_dir.exists():
            output_dir.mkdir(exist_ok=True)

        file_name = output_dir/f"{api_resource}.json"
        with open(file_name, 'w') as file:
            file.write(json_data)

    def export_to_csv(self, json_data, api_resource):
        print('Export to csv')
        all_attributes = []

        data_list = json_data.get('data')

        # if( isinstance(data, list)):
        #     for item in data:
        #         item_id = item.get('id')
        #         attributes = item.get('attributes', {})
        #         attributes= {'id': item_id, ** attributes}
        #         all_attributes.append(attributes)
        # else:
        if isinstance(data_list, dict):

            resource_id = data_list.get("id")
            attributes = data_list.get('attributes', {})
            attributes = {'id': resource_id, **attributes}
            all_attributes.append(attributes)
        else:
            for data in data_list:
                resource_id = data.get("id")
                attributes = data.get('attributes', {})
                attributes= {'id': resource_id, ** attributes}
                all_attributes.append(attributes)

            # print(all_attributes)
        df = pd.DataFrame(all_attributes)

        # id_col = df.pop('id')
        # df.insert(0, 'id', id_col)
        # print("Columns in DataFrame:", df.columns)

        output_dir = Path(__file__).absolute().parent.parent / 'output'

        # create the output_json folder if it does not exist
        # check if output_json folder exists
        if not output_dir.exists():
            output_dir.mkdir(exist_ok=True)

        df.to_excel(output_dir/f'{api_resource}.xlsx', index=False)

    # This method will evaluate what to call based on the users configuration in config file
    def invoke_api(self):

        token = KCToken()
        api_token = token.get_token()

        user_api_config_obj = UserAPIConfig()
        user_api_config = user_api_config_obj.get_config_data()
        api_http_method = user_api_config.get('API_CONFIG', 'api_http_method')
        api_resource = user_api_config.get('API_CONFIG', 'api_resource')
        api_resource_id = user_api_config.get('API_CONFIG', 'api_resource_id')
        api_query_string = user_api_config.get('API_CONFIG', 'api_query_string')

        #Set the headers
        self.headers['x-api-key'] = user_api_config.get('API_CONFIG', 'api_key')
        self.headers['Authorization'] = 'Bearer ' +  api_token

        #Construct the api url
        api_url = (user_api_config.get('API_CONFIG', 'api_base_url') +
                   user_api_config.get('API_CONFIG', 'api_version') +
                   api_resource +
                    '/'+ api_resource_id +
                    api_query_string)

        print('Invoke API' + api_url)

        if api_http_method == 'GET':
            self.call_get_api(api_url, self.headers, api_resource,0)
        elif api_http_method == 'POST':
            self.call_post_api()
        elif api_http_method == 'PATCH':
            self.call_patch_api()
        else :
            self.call_delete_api()

    # This method will be called from the ui invocation
    def invoke_api_ui(self, client_id, client_secret, scopes, api_key, http_method, api_resource, resource_id,
                      api_query_string, api_resource_count):

        token = KCToken()
        api_token = token.get_token_ui(client_id, client_secret, scopes)

        user_api_config_obj = UserAPIConfig()
        user_api_config = user_api_config_obj.get_config_data()

        api_http_method = http_method
        api_resource = api_resource
        api_resource_id = resource_id
        api_query_string = api_query_string

        #Set the headers
        self.headers['x-api-key'] = api_key
        self.headers['Authorization'] = 'Bearer ' +  api_token

        #Construct the api url
        #TODO : I can use here join() method as well
        api_url = (user_api_config.get('API_CONFIG', 'api_base_url') +
                   user_api_config.get('API_CONFIG', 'api_version') +
                   api_resource )

        if api_resource_count == 1:
            api_url = f'{api_url}?page[limit]=1000&page[offset]=0'     # page limit is set to max if all the resources are selected
        else:
            # Here elif logic will not work as I am not clearing the id and query string fields
            # only disabling them, not sure at this point of time what to do
            if api_resource_id != '':
                api_url = f'{api_url}/{api_resource_id}'
            if api_query_string != '':
                api_url = f'{api_url}?{api_query_string}'

        print('Invoke API' + api_url)

        if api_http_method == 'GET':
            return self.call_get_api(api_url, self.headers, api_resource, api_resource_count)
        elif api_http_method == 'POST':
            return self.call_post_api()
        elif api_http_method == 'PATCH':
            return self.call_patch_api()
        else :
            return self.call_delete_api()

