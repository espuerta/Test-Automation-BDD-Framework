Feature: User Login Functionality

  Scenario: Successful login with valid credentials
    Given the user navigates to the login page
    When the user enters credentials using data key "test_user"
    Then the user should see a success message containing "You logged into a secure area!"
