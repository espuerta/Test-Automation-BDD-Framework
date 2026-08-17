import os
import sys
import traceback
from datetime import datetime
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

def before_scenario(context, scenario):
    print(f"Launching Chrome Browser for: {scenario.name}...")
    driver_path = ChromeDriverManager().install()
    service = Service(executable_path=driver_path)
    
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    
    context.driver = webdriver.Chrome(service=service, options=options)
    context.driver.implicitly_wait(10)

def after_step(context, step):
    pass

def after_scenario(context, scenario):
    """
    Fires at the end of the scenario. Captures a failure screenshot 
    and prints a clear, customized error map in the terminal console.
    """
    if hasattr(context, 'driver'):
        status_name = ""
        try:
            status_name = scenario.status.name.lower()
        except AttributeError:
            status_name = str(scenario.status).lower()

        # If the test did not pass, isolate the exact line of code that broke
        if status_name != 'passed':
            failed_step_details = "Unknown_Step"
            error_message = "No exception message recorded."
            file_origin = "Unknown File"
            line_number = "Unknown Line"

            # 1. Map out the Gherkin step that triggered the error
            for step in scenario.steps:
                if str(step.status).lower() in ['failed', 'untested', 'error'] or step.status.name.lower() in ['failed', 'untested', 'error']:
                    clean_step_text = "".join([c if c.isalnum() or c in (' ', '_', '-') else '_' for c in step.name])
                    failed_step_details = f"{step.step_type.capitalize()}_{clean_step_text.replace(' ', '_')}"
                    
                    # Extract the exception data if Behave recorded it inside the step object
                    if step.exception:
                        error_message = str(step.exception)
                        # Extract the traceback stack to find the exact line of your code that threw the error
                        tb = step.exc_traceback
                        if tb:
                            # Iterate to get the deepest part of the stack trace belonging to your framework code
                            stack = traceback.extract_tb(tb)
                            for frame in reversed(stack):
                                # Filter to look at your framework directories instead of python internal files
                                if "features" in frame.filename:
                                    file_origin = os.path.basename(frame.filename)
                                    line_number = frame.lineno
                                    break
                    break

            # 2. Print a highly visible diagnostic map directly in your terminal console panel
            print("\n" + "!" * 80)
            print("❌ AUTOMATION FRAMEWORK CRASH MAP DETECTED")
            print(f"  • SCENARIO     : {scenario.name}")
            print(f"  • CRASHED STEP : {failed_step_details.replace('_', ' ')}")
            print(f"  • ERROR FILE   : {file_origin}")
            print(f"  • LINE NUMBER  : Line {line_number}")
            print(f"  • EXCEPTION    : {error_message}")
            print("!" * 80 + "\n")

            # 3. Capture and save the screenshot file path
            failed_dir = os.path.join(os.getcwd(), 'Test Evidence', 'FAILED')
            os.makedirs(failed_dir, exist_ok=True)
            
            clean_scenario_name = "".join([c if c.isalnum() or c in (' ', '_', '-') else '_' for c in scenario.name])
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"FAILED_{clean_scenario_name.replace(' ', '_')}_AT_{failed_step_details}_{timestamp}.png"
            screenshot_path = os.path.join(failed_dir, filename)
            
            context.driver.save_screenshot(screenshot_path)
            print(f"[FAIL CAPTURED] Evidence file saved to disk: {screenshot_path}\n")
            
        context.driver.quit()
        print("Browser closed successfully.")
