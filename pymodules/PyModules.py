# This class contains the methods to import all the modules in this project
import configparser
import os
from pathlib import Path
import subprocess
import sys

class PyModule:

    def __init__(self):

        self.config = configparser.ConfigParser()
        modules_config_file = os.path.join(Path(__file__).parent, 'modules')

        # print(Path(__file__).parent)
        # print(modules_config_file)
        # if os.path.exists(modules_config_file):
        #     print('Yes I do exists')

        self.config.read(modules_config_file)

    def install_pip_module(self, module_name):
        """
        Installs a Python module using pip.

        Args:
            module_name: The name of the module to install (e.g., 'requests', 'pandas').
        """
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', module_name])
            print(f"Successfully installed {module_name}")
        except subprocess.CalledProcessError as e:
            print(f"Error installing {module_name}: {e}")
        except FileNotFoundError:
            print("pip not found. Please ensure pip is installed and in your PATH.")
        except Exception as generic_exception:
            print(f"An unexpected error occured: {generic_exception}")

    def install_pip_modules(self, module_list):
        """
        Installs a list of Python modules using pip.

        Args:
            module_list: A list of module names to install.
        """
        for module in module_list:
            self.install_pip_module(module)

    def import_module(self):
        module_names = self.config.get('MODULES','modules_names')
        module_list = module_names.split(',')
        self.install_pip_modules(module_list)



