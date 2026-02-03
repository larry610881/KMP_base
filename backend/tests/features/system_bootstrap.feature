# -*- coding: utf-8 -*-
Feature: 系統引導與 RBAC (權限管理)
  為了確保系統安全性與靈活性
  作為系統管理員
  我希望系統能自動初始化並允許動態管理角色與權限

  Scenario: 系統初始化
    Given 資料庫是空的
    When 應用程式啟動時
    Then 應該存在一個預設擁有完整權限的超級管理員帳號

  Scenario: 動態權限指派
    Given 我以超級管理員身份登入
    When 我建立一個新角色 "Editor" 並賦予 "doc:create" 權限
    Then 擁有 "Editor" 角色的使用者應該被允許上傳文件
