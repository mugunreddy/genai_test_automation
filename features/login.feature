Feature: Login flow

  Scenario: Successful admin login
    Given the login page is available
    When I submit valid credentials
    Then I should receive a successful login response

  Scenario: Invalid login attempt
    Given the login page is available
    When I submit invalid credentials
    Then I should receive an invalid credentials response
