from behave import given, when, then
from features.pages.login_page import LoginPage
import configparser
import yaml
import os

# Load URL Configurations
config = configparser.ConfigParser()
config.read('config/config.ini')
BASE_URL = config['DEFAULT']['base_url']

# Reusable Helper to Load the YAML Data File Safely
def load_test_data(data_key):
    file_path = os.path.join(os.getcwd(), 'data', 'test_data.yml')
    
    with open(file_path, 'r') as file:
        all_data = yaml.safe_load(file)
        
    # Safety Check: If the file is blank or has structural issues
    if all_data is None:
        raise ValueError("Your 'data/test_data.yml' file is empty or formatted incorrectly. Please populate it.")
        
    return all_data.get(data_key)

@given('the user navigates to the login page')
def step_impl(context):
    context.login_page = LoginPage(context.driver)
    context.login_page.open_url(BASE_URL)

# FIXED: Added curly braces {data_key} so Behave parses the string dynamically
@when('the user enters credentials using data key "{data_key}"')
def step_impl(context, data_key):
    # Retrieve the user object mapping from the yml file
    user_credentials = load_test_data(data_key)
    
    if not user_credentials:
        raise KeyError(f"Data key '{data_key}' was not found inside data/test_data.yml")
        
    username = user_credentials['username']
    password = user_credentials['password']
    
    # Pass the pulled yaml data directly into your working Page Object method
    context.login_page.login_to_application(username, password)

@then('the user should see a success message containing "{expected_text}"')
def step_impl(context, expected_text):
    actual_message = context.login_page.get_message_text()
    assert expected_text in actual_message, f"Expected text '{expected_text}' not found in '{actual_message}'"
