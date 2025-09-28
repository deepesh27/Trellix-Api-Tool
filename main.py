# This is a sample Python script.

from apitoken.KCToken import KCToken
from pymodules.PyModules import PyModule
from callapi.CallAPI import CallAPI


# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.


def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.

def call_api():
    print('Hello API')
    print('Getting token')

    # import all the modules/packages
    pymodule = PyModule()
    pymodule.import_module()

    # get the token to make api call
    token = KCToken()
    token.get_token()

    #Call api here

    callapi = CallAPI()
    callapi.invoke_api()


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    print_hi('Welcome to Mvision ePO API using Python')

    # install the required python packages/modules


    call_api()

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
