# -*- coding: utf-8 -*-
Feature: 使用者認證
  為了保護系統資源
  作為使用者
  我希望能透過帳號密碼登入取得 Token

  Scenario: 成功登入
    Given 系統已初始化且有一個 admin 帳號
    When 我使用正確的帳號密碼登入
    Then 我應該收到一個有效的 JWT Token

  Scenario: 登入失敗 - 密碼錯誤
    Given 系統已初始化且有一個 admin 帳號
    When 我使用錯誤的密碼登入
    Then 我應該收到 401 錯誤

  Scenario: 受保護端點 - 無 Token
    Given 系統已初始化
    When 我在沒有 Token 的情況下上傳文件
    Then 我應該收到 401 錯誤
