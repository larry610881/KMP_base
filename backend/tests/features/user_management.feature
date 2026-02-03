# -*- coding: utf-8 -*-
Feature: 使用者管理
  為了有效管理系統使用者
  作為系統管理員
  我希望能新增、列表和刪除使用者

  Scenario: 管理員建立使用者
    Given 我以超級管理員身份登入
    When 我嘗試建立一個新使用者 "new_user"
    Then 使用者 "new_user" 應該被成功建立
    And 我應該能在使用者列表中看到 "new_user"

  Scenario: 管理員刪除使用者
    Given 我以超級管理員身份登入
    And 系統中存在一個使用者 "user_to_delete"
    When 我刪除使用者 "user_to_delete"
    Then 使用者 "user_to_delete" 應該不再存在於列表中

  Scenario: 一般使用者無法管理使用者
    Given 我以一般使用者 "normal_user" 身份登入
    When 我以一般使用者身分嘗試建立一個新使用者 "hacker"
    Then 我應該收到 403 權限不足錯誤
