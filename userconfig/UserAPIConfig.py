# This class is used to get all the user configuration data which is
# required to call the apis
import configparser
from pathlib import Path


class UserAPIConfig:

    def __init__(self):
        print('APIConfig')
        self.user_config = configparser.ConfigParser()
        user_config_file = Path(__file__).parent.absolute()
        self.user_config.read(user_config_file/'userconfig.ini')
        print(self.user_config.sections())


    def get_config_data(self):
        return self.user_config